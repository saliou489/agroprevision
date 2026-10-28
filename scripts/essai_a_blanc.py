"""US21 : essai à blanc de la chaîne complète, 2022-2023 → 2024 (JAMAIS 2025). Ce n'est PAS une évaluation.

Usage (depuis la racine, dans Docker), après
    python scripts/entrainer_final.py --modele gru --configuration tout --jusqu-a-annee 2024 :
    python scripts/essai_a_blanc.py [artefacts/gru-tout-jusqua2024-<commit>]
Vérifie de bout en bout : rechargement du paquet (empreinte), entrées construites depuis les fichiers
nettoyés de 2024 (schéma, troncature d7), quantiles calibrés ordonnés et ≥ 0, additivité des
explications, absence de variable interdite, mêmes prédictions que le jeu d'entraînement, agrégat par
coopérative, temps (médiane et 90e centile sur 100 appels). Écrit docs/resultats/US21_essai_a_blanc.json
et US21_essai_a_blanc_cooperatives.csv. Tout RMSE ou couverture est étiqueté « essai à blanc ».
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.explain import INTERDITES  # noqa: E402
from agroprevision.final import charger, charger_jeu_sans_2025  # noqa: E402
from agroprevision.models.evaluation import rmse  # noqa: E402
from agroprevision.models.lightgbm_quantile import couverture  # noqa: E402
from agroprevision.models.ridge import preparer_X  # noqa: E402
from agroprevision.partitions import ANNEE_TEST_FINAL  # noqa: E402
from agroprevision.prevision import (  # noqa: E402
    agreger_cooperatives,
    construire_entree,
    entrees_depuis_fichiers,
    mesurer,
    prevoir,
    quantiles_calibres,
)

ANNEE_ESSAI = 2024
ETIQUETTE = "essai à blanc, 2022-2023 → 2024, pas une évaluation"


def main() -> None:
    dossier = Path(sys.argv[1]) if len(sys.argv) > 1 else sorted((RACINE / "artefacts").glob("gru-tout-jusqua2024-*"))[-1]
    paquet = charger(dossier)                                      # empreinte vérifiée
    meta = paquet.metadonnees
    if meta["jusqu_a_annee"] != ANNEE_ESSAI or max(meta["annees_apprentissage"]) >= ANNEE_ESSAI:
        raise ValueError("l'essai à blanc exige un paquet entraîné sur 2022-2023 seulement")

    parcelles = pd.read_csv(RACINE / "data" / "clean" / "parcelles_clean.csv")
    ndvi = pd.read_csv(RACINE / "data" / "clean" / "ndvi_clean.csv")
    parcelles, ndvi = parcelles[parcelles["annee"] == ANNEE_ESSAI], ndvi[ndvi["annee"] == ANNEE_ESSAI]
    assert not (parcelles["annee"] == ANNEE_TEST_FINAL).any() and not (ndvi["annee"] == ANNEE_TEST_FINAL).any()
    entrees, refus = entrees_depuis_fichiers(parcelles, ndvi)
    print(f"{dossier.name} : {len(entrees)} parcelles de {ANNEE_ESSAI} acceptées, {len(refus)} refusées", flush=True)

    sorties = prevoir(paquet, entrees)
    s = pd.DataFrame(sorties).set_index(parcelles.set_index(["parcelle_id", "annee"]).loc[
        [(e.parcelle_id, e.annee) for e in entrees], "id_obs"].to_numpy())
    X = preparer_X(pd.concat([construire_entree(e) for e in entrees], ignore_index=True), paquet.variables)

    # invariants
    ordonnes = bool(((s["q10"] >= 0) & (s["q10"] <= s["q50"]) & (s["q50"] <= s["q90"])).all())
    q50_brut = np.array([x["explication"]["q50_brut"] for x in sorties])
    ecart_additivite = float(np.max(np.abs(q50_brut - paquet.sortie_brute(X)[:, 1])))
    facteurs = {f["facteur"] for x in sorties for f in x["explication"]["facteurs"]}
    interdites = sorted((facteurs | set(paquet.variables)) & set(INTERDITES))
    jeu = charger_jeu_sans_2025()
    communs = s.index.intersection(jeu.index)
    ecart_jeu = float(np.max(np.abs(quantiles_calibres(paquet, preparer_X(jeu.loc[communs], paquet.variables))["q50"].to_numpy()
                                    - s.loc[communs, "q50"].to_numpy())))
    recharge = charger(dossier)
    ecart_rechargement = float(np.max(np.abs(recharge.predict(X) - paquet.predict(X))))

    # temps : une parcelle, 100 appels
    une = [entrees[0]]
    t_prev = mesurer(lambda: prevoir(paquet, une, expliquer=False))
    t_expl = mesurer(lambda: prevoir(paquet, une, expliquer=True))

    coop = agreger_cooperatives(sorties)
    exploitables = jeu.loc[communs][jeu.loc[communs, "rendement_exploitable"]].index
    y = jeu.loc[exploitables, "rendement_t_ha"]
    r = {"etiquette": ETIQUETTE, "paquet": dossier.name, "Q": paquet.Q, "n_acceptees": len(entrees),
         "n_refusees": len(refus), "refus": refus,
         "invariants": {"quantiles_ordonnes_et_positifs": ordonnes, "ecart_additivite_max": ecart_additivite,
                        "variables_interdites": interdites, "ecart_max_q50_chaine_vs_jeu_d7": ecart_jeu,
                        "n_comparees_jeu_d7": len(communs), "ecart_max_rechargement": ecart_rechargement},
         "temps_prevision_seule": t_prev, "temps_prevision_et_explication": t_expl,
         "facteurs_les_plus_frequents_en_tete": pd.Series([x["explication"]["facteurs"][0]["nom"] for x in sorties])
         .value_counts().head(5).to_dict(),
         "indicatif_" + ETIQUETTE: {"n": len(exploitables), "rmse": rmse(y, s.loc[exploitables, "q50"]),
                                    "couverture_80_calibree": couverture(y, s.loc[exploitables, "q10"],
                                                                         s.loc[exploitables, "q90"])},
         "exemple": sorties[0]}
    SORTIES = RACINE / "docs" / "resultats"
    coop.round(3).to_csv(SORTIES / "US21_essai_a_blanc_cooperatives.csv", index=False, lineterminator="\n")
    (SORTIES / "US21_essai_a_blanc.json").write_text(json.dumps(r, indent=2, ensure_ascii=False, default=str) + "\n",
                                                     encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in r.items() if k not in ("refus", "exemple")}, indent=2, ensure_ascii=False,
                     default=str))
    print(coop.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
