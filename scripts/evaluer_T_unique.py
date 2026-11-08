"""ÉVALUATION FINALE UNIQUE sur T (2022-2024 → 2025). À NE LANCER QU'UNE FOIS, SUR ORDRE DE SALIOU.

    python scripts/evaluer_T_unique.py --evaluation-unique-confirmee-par-saliou \\
        --principal artefacts/gru-tout-2022-2024-<commit> --secondaire artefacts/gru-sans_parcelle-2022-2024-<commit>

Garde-fous (avant toute lecture de 2025) :
  * refus sans le drapeau --evaluation-unique-confirmee-par-saliou ;
  * refus si docs/protocoles/T_deja_evalue.txt existe, quel que soit son état : « commence » (écrit AVANT
    toute lecture de 2025) ou « termine » (écrit à la fin). Après un échec, aucune relance sans une
    décision écrite de Saliou ;
  * les deux paquets doivent être désignés EXPLICITEMENT (aucun choix automatique) ;
  * manifeste IDENTIQUE au préenregistrement ;
  * paquets entraînés sur 2022-2024 seulement, variables conformes à leur déclaration, empreintes des
    données d'entrée identiques à celles de l'entraînement.
Produit, dans la même exécution, ce que déclare docs/protocoles/preenregistrement_variante_sans_parcelle.md :
principal = GRU « tout », secondaire = GRU « sans parcelle », et les deux références (culture ; département
× culture). AUCUN choix n'est fait ici. Résultats : docs/resultats/T_evaluation_unique.json et .csv.
"""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import mlflow
import numpy as np
import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))
sys.path.insert(0, str(RACINE / "scripts"))

from run_gru import commit_git  # noqa: E402

from agroprevision.features import sequences_ndvi_d7  # noqa: E402
from agroprevision.final import PaquetModele, charger, variables_du_modele  # noqa: E402
from agroprevision.models.comparaison import gain_relatif_bootstrap, metriques  # noqa: E402
from agroprevision.models.lightgbm_quantile import couverture  # noqa: E402
from agroprevision.models.references import ReferenceCulture, ReferenceDepartementCulture  # noqa: E402
from agroprevision.models.ridge import preparer_X  # noqa: E402
from agroprevision.partitions import empreinte, ensembles  # noqa: E402
from agroprevision.prevision import quantiles_calibres  # noqa: E402

DRAPEAU = "--evaluation-unique-confirmee-par-saliou"
MARQUEUR = RACINE / "docs" / "protocoles" / "T_deja_evalue.txt"
MANIFESTE = RACINE / "docs" / "protocoles" / "partitions.csv"
SHA_MANIFESTE = "a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058"
DECLARATION = RACINE / "docs" / "protocoles" / "preenregistrement_variante_sans_parcelle.md"
SHA_DECLARATION = "8addda1d577b139a21f4a776b434708eeee009765d3999fcd93313669b73092b"
CIBLE = "rendement_t_ha"


RELANCE = ("Ce fichier interdit toute nouvelle exécution. Une relance (par exemple après un échec survenu après "
           "l'état « commence ») exige une décision écrite de Saliou, consignée dans "
           "docs/decisions_et_ambiguities.md, AVANT de supprimer ce fichier.")


def verifier_autorisation(confirme: bool, marqueur: Path | None = None) -> None:
    """Refus sans confirmation explicite, et refus d'une seconde exécution (marqueur « commence » ou « termine »)."""
    marqueur = marqueur or MARQUEUR
    if not confirme:
        raise SystemExit(f"REFUS : évaluation unique sur 2025 non confirmée (drapeau {DRAPEAU} absent)")
    if marqueur.exists():
        premiere = marqueur.read_text(encoding="utf-8").splitlines()[:1] or ["état inconnu"]
        raise SystemExit(f"REFUS : T a déjà été évalué ou son évaluation a commencé ({marqueur.name} : "
                         f"{premiere[0]}) ; aucune seconde exécution sans décision écrite de Saliou")


def ecrire_marqueur(etat: str, details: dict, marqueur: Path | None = None) -> None:
    """« commence » : création exclusive (échoue si le fichier existe) ; « termine » : remplace « commence »."""
    marqueur = marqueur or MARQUEUR
    texte = f"etat: {etat}\n" + "".join(f"{k}: {v}\n" for k, v in details.items()) + RELANCE + "\n"
    with open(marqueur, "x" if etat == "commence" else "w", encoding="utf-8", newline="\n") as f:
        f.write(texte)


def verifier_paquet(paquet: PaquetModele, configuration: str) -> None:
    meta = paquet.metadonnees
    if (paquet.nom_modele, paquet.configuration) != ("gru", configuration):
        raise SystemExit(f"REFUS : paquet {meta.get('version')} n'est pas le GRU « {configuration} » déclaré")
    if meta["jusqu_a_annee"] is not None or meta["annees_apprentissage"] != [2022, 2023, 2024]:
        raise SystemExit(f"REFUS : paquet {meta.get('version')} non entraîné sur 2022-2024")
    if paquet.variables != variables_du_modele("gru", configuration):
        raise SystemExit(f"REFUS : variables du paquet {meta.get('version')} différentes de la déclaration")
    for chemin, sha in meta["empreintes_entrees"].items():
        if empreinte(RACINE / chemin) != sha:
            raise SystemExit(f"REFUS : {chemin} a changé depuis l'entraînement de {meta.get('version')}")


def main(argv: list[str] | None = None) -> None:
    a = argparse.ArgumentParser()
    a.add_argument(DRAPEAU, dest="confirme", action="store_true")
    a.add_argument("--principal", type=Path, default=None)
    a.add_argument("--secondaire", type=Path, default=None)
    args = a.parse_args(argv)
    verifier_autorisation(args.confirme)
    if empreinte(MANIFESTE) != SHA_MANIFESTE or empreinte(DECLARATION) != SHA_DECLARATION:
        raise SystemExit("REFUS : manifeste ou déclaration modifiés depuis le préenregistrement")
    if args.principal is None or args.secondaire is None:
        raise SystemExit("REFUS : --principal et --secondaire doivent désigner explicitement les deux paquets")
    paquets = {"principal_gru_tout": charger(args.principal), "secondaire_gru_sans_parcelle": charger(args.secondaire)}
    verifier_paquet(paquets["principal_gru_tout"], "tout")
    verifier_paquet(paquets["secondaire_gru_sans_parcelle"], "sans_parcelle")
    commit = commit_git()
    debut = {"date_debut_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "commit": commit,
             "principal": args.principal.name, "secondaire": args.secondaire.name}
    ecrire_marqueur("commence", debut)                             # AVANT toute lecture de 2025

    # ---- à partir d'ici seulement, 2025 est lue ----
    manifeste = pd.read_csv(MANIFESTE)
    app, test = ensembles(manifeste, "T")
    ndvi = pd.read_csv(RACINE / "data" / "clean" / "ndvi_clean.csv")
    jeu = pd.read_csv(RACINE / "data" / "features" / "jeu_d7.csv").merge(
        sequences_ndvi_d7(ndvi), on=["parcelle_id", "annee"], how="left", validate="one_to_one").set_index("id_obs")
    departement = manifeste.set_index("id_obs")["departement"]
    parcelle = manifeste.set_index("id_obs")["parcelle_id"]
    y = jeu.loc[test, CIBLE]

    predictions, resultats = {}, {}
    for nom, paquet in paquets.items():
        q = quantiles_calibres(paquet, preparer_X(jeu.loc[test], paquet.variables))
        predictions[nom] = pd.DataFrame({"y": y, "prediction": q["q50"], "q10": q["q10"], "q90": q["q90"],
                                         "culture": jeu.loc[test, "culture"]}, index=test)
        resultats[nom] = metriques(predictions[nom]) | {
            "couverture_80_brute": couverture(y, q["q10_brut"], q["q90_brut"]), "Q": paquet.Q,
            "version": paquet.metadonnees["version"]}
    for nom, fabrique in (("reference_culture", ReferenceCulture), ("reference_departement_culture",
                                                                     ReferenceDepartementCulture)):
        ref = fabrique().fit(jeu.loc[app].assign(departement=departement.loc[app]), jeu.loc[app, CIBLE])
        p = ref.predict(jeu.loc[test].assign(departement=departement.loc[test])).to_numpy()
        predictions[nom] = pd.DataFrame({"y": y, "prediction": np.clip(p, 0, None),
                                         "culture": jeu.loc[test, "culture"]}, index=test)
        resultats[nom] = metriques(predictions[nom])
    for nom in paquets:
        for ref in ("reference_culture", "reference_departement_culture"):
            resultats[nom][f"gain_sur_{ref}"] = gain_relatif_bootstrap(predictions[nom], predictions[ref], parcelle)
    par_culture = pd.DataFrame([{"modele": nom, "culture": c} | metriques(g.drop(columns="culture"))
                                for nom, p in predictions.items() for c, g in p.groupby("culture")])

    sortie = {"date_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "commit": commit,
              "sha_manifeste": SHA_MANIFESTE, "declaration": DECLARATION.name, "n_test": len(test),
              "regle": "principal = GRU « tout » ; aucun choix sur T", "resultats": resultats}
    dossier = RACINE / "docs" / "resultats"
    (dossier / "T_evaluation_unique.json").write_text(json.dumps(sortie, indent=2, ensure_ascii=False, default=float)
                                                      + "\n", encoding="utf-8", newline="\n")
    par_culture.round(4).to_csv(dossier / "T_evaluation_unique_par_culture.csv", index=False, lineterminator="\n")
    mlflow.set_tracking_uri(f"sqlite:///{RACINE / 'mlruns' / 'mlflow.db'}")
    mlflow.set_experiment("agroprevision")
    with mlflow.start_run(run_name="evaluation-unique-T"):
        mlflow.set_tags({"story": "T", "commit_git": commit, "sha_manifeste": SHA_MANIFESTE})
        mlflow.log_dict(sortie, "T_evaluation_unique.json")
    ecrire_marqueur("termine", debut | {"date_fin_utc": sortie["date_utc"]})
    print(json.dumps(sortie, indent=2, ensure_ascii=False, default=float))


if __name__ == "__main__":
    main()
