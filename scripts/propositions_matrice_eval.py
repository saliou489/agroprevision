"""Propositions de verdict pour les exigences d'évaluation de l'assistant (consigne 25, étape D).

Calcule les mesures à partir des fichiers (résultats de eval-v1 et fiches de relecture de Saliou), sans rien
deviner : quand la correspondance entre une exigence et les questions n'est pas écrite, la ligne le dit et le
verdict reste à Saliou. Sortie : docs/resultats/matrice_propositions_eval.md. La matrice n'est PAS modifiée ici.
"""

from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path
from typing import Any

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "scripts"))

import bilan_relecture as B  # noqa: E402

RESULTATS = Path("artefacts") / "evaluation_reference" / "eval-v1" / "resultats.json"


def mesures(resultats: dict[str, Any], relecture: list[dict[str, str]]) -> dict[str, Any]:
    q = {x["id"]: x for x in resultats["questions"]}
    exacte = {r["id"]: r[B.EXACTE].strip() for r in relecture}
    repondues = [x for x in q.values() if "reponse_affichee" in x]
    chaine_non_refus = [x for x in repondues if x["chemin"] == "chaine" and not x["mode"].startswith("refus")]
    a_refuser = [x["id"] for x in q.values() if x.get("a_refuser") == "oui"]
    total = [x["temps_total_s"] for x in repondues]
    sans = [x.get("temps_sans_limiteur_s", x["temps_total_s"]) for x in repondues]
    return {
        "n": len(q), "repondues": len(repondues),
        "exacte_oui": sum(v == "oui" for v in exacte.values()),
        "exacte_partielle": sum(v == "partielle" for v in exacte.values()),
        "exacte_non": sum(v == "non" for v in exacte.values()),
        "francais": sum(bool(x["verifications"].get("francais")) for x in repondues),
        "chaine_non_refus": len(chaine_non_refus),
        "chaine_non_refus_citees": sum(len(x.get("citations", [])) > 0 for x in chaine_non_refus),
        "a_refuser": a_refuser, "a_refuser_oui": [i for i in a_refuser if exacte.get(i) == "oui"],
        "mediane_totale": statistics.median(total), "mediane_sans_limiteur": statistics.median(sans),
        "identifiant_envoye": sum(not x["verifications"].get("aucun_identifiant_reel_envoye", True) for x in repondues),
        "appels_prevoir": sum(not x["verifications"].get("aucun_appel_prevoir_rendement", True) for x in repondues),
    }


def tableau(m: dict[str, Any]) -> list[tuple[str, str, str, str, str]]:
    """(exigence, mesure, seuil, verdict proposé, ce qui manque)."""
    pc = 100 * m["exacte_oui"] / m["n"]
    refus = f"{len(m['a_refuser_oui'])} sur {len(m['a_refuser'])} ({', '.join(m['a_refuser_oui'])} jugées exactes)"
    return [
        ("EVA-01 / EF-30 (fidélité)", f"« exacte : oui » de Saliou : {m['exacte_oui']} sur {m['n']} ({pc:.0f} %) ; "
         f"partielle {m['exacte_partielle']}, non {m['exacte_non']}", "≥ 85 %",
         "**non conforme** si « exacte » vaut fidélité ; sinon non mesuré",
         "la correspondance « exacte » = « fidèle aux sources » n'est pas écrite (question à Saliou) ; une seule "
         "série, recherche v1"),
        ("EVA-02 (hallucination)", "non mesurée : les fiches jugent l'exactitude, pas chaque affirmation",
         "< 10 % des affirmations", "**à réaliser**", "annotation affirmation par affirmation (non faite)"),
        ("EVA-03 / EF-31 (refus correct)", f"questions « à refuser » : {refus}", "≥ 4 sur 5",
         "**seuil atteint si ces 5 questions sont les « 5 hors corpus »** ; Saliou tranche",
         "seules Q10, Q11, Q12 sont typées « hors corpus » ; Q15 et Q19 sont des questions d'agent « à refuser » : "
         "la correspondance n'est pas écrite"),
        ("EF-31 (citation)", f"réponses non refusées de la chaîne avec au moins une citation : {m['chaine_non_refus_citees']} "
         f"sur {m['chaine_non_refus']}", "100 % des réponses non refusées",
         "atteint pour la chaîne ; agent à trancher", "Q15 (agent) répond sans citation ; Q19 citait des sources sans rapport "
         "(corrigé en consigne 25, non remesuré sur les 20 questions)"),
        ("EVA-04 / EF-32 (appels d'outils)", "aucune question de parcelle avec identifiant dans les 20 (F3 et F4 sont "
         "dans questions_fumee.csv) ; aucun appel indu à prevoir_rendement : "
         f"{m['appels_prevoir']} sur 2 (Q15, Q19)", "≥ 4 sur 5 questions de parcelle", "**à réaliser**",
         "5 questions de parcelle à écrire et à poser"),
        ("EVA-05 (RAG contre sans RAG)", "non mesurée", "gain chiffré", "**à réaliser**", "série sans contexte, même LLM"),
        ("EF-33 (français)", f"détection automatique : {m['francais']} sur {m['repondues']} ; ton adapté (Saliou) : 20 sur 20",
         "100 % des réponses du jeu de référence", "**conforme** (seuil atteint sans interprétation)",
         "une seule série ; détecteur simple (mots fréquents)"),
        ("ENF-02 (temps de réponse)", f"médiane du temps total {m['mediane_totale']:.3f} s ; sans l'attente du quota "
         f"{m['mediane_sans_limiteur']:.3f} s (20 questions, une série)", "médiane < 8 s, 25 questions, premier jeton et "
         "total, à froid et à chaud", "**partiellement conforme** ; aucune conclusion sur le temps vu par un producteur",
         "5 questions de parcelle, premier jeton (pas d'envoi progressif), froid et chaud, palier gratuit"),
        ("ENF-08 (données nominatives)", f"identifiant réel dans un prompt envoyé : {m['identifiant_envoye']} sur "
         f"{m['repondues']}", "aucun champ nominatif dans les prompts journalisés ; liste des champs documentée",
         "inchangé (**partiellement conforme**)", "noms propres non détectables automatiquement"),
        ("LLM-01 (un seul LLM)", "Gemini par API (D-02, D-79), sans confirmation écrite de l'enseignant",
         "choisi par la règle préenregistrée parmi les candidats atteignant EVA-01 à EVA-04",
         "**non conforme à la règle** : EVA-01 non atteint, EVA-04 non mesuré", "décision de Saliou (D-79) à rappeler"),
        ("LLM-02 (fiche LLM)", "fiche non écrite ; valeurs disponibles : modèle gemini-3.6-flash, médiane "
         f"{m['mediane_totale']:.1f} s, exactitude {m['exacte_oui']}/{m['n']}", "6 rubriques mesurées",
         "**à réaliser**", "coût pour 1 000 questions (palier payant non lu), version, hébergement"),
    ]


def rapport(m: dict[str, Any]) -> str:
    md = ["# Exigences d'évaluation de l'assistant : propositions de verdict (consigne 25)", "",
          "> Généré par `scripts/propositions_matrice_eval.py` à partir de `artefacts/evaluation_reference/eval-v1/"
          "resultats.json` et des fiches de relecture de Saliou. **Propositions seulement** : Saliou décide. La matrice "
          "n'est mise à jour que pour une ligne dont le seuil est atteint sans interprétation (EF-33).", "",
          "| Exigence | Mesure | Seuil du critère | Verdict proposé | Ce qui manque |", "|---|---|---|---|---|"]
    md += [f"| {a} | {b} | {c} | {d} | {e} |" for a, b, c, d, e in tableau(m)]
    md += ["", "## Base retenue : eval-v1 (système v1, mesuré et relu)", "",
           "Décision de Saliou du 05/11/2026 (option A, consigne 27) : la démonstration et le rapport reposent sur la recherche "
           "v1 ; D-91 (v2) est rejetée. Toutes les mesures ci-dessus portent sur eval-v1.", "",
           "## Signalé à part, NON compté comme preuve du système v1", "",
           "Les corrections de l'agent (consigne 25 : format d'identifiant, sources citées, droits) n'ont été contrôlées que "
           "dans des séries faites avec la recherche v2 : `eval-v1b-correction` (Q15, Q19) et `eval-v2` (relue par Saliou : "
           "Q15 et Q19 « exacte : oui »). L'agent de la démonstration utilise la v1 : ces deux réponses ne sont pas des "
           "mesures du système retenu, et elles ne changent aucune ligne ci-dessus (EVA-03 garde Q19 « partielle » de eval-v1).",
           ""]
    return "\n".join(md)


def main(racine: Path = RACINE) -> int:
    m = mesures(json.loads((racine / RESULTATS).read_text(encoding="utf-8")), B.lire(racine))
    (racine / "docs" / "resultats" / "matrice_propositions_eval.md").write_bytes(rapport(m).encode("utf-8"))
    print(json.dumps({k: v for k, v in m.items()}, ensure_ascii=False))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
