# AgroPrévision — règles permanentes (à relire à chaque session et après chaque compaction)

Projet individuel de Saliou (BEM TECH, AO-ASA-2026-02). Rendu le mardi 10/11/2026 (date changée le 04/11, consigne 24) ; gel du code samedi 07/11 au soir (D-93) ; rédaction dimanche 08/11 ; PowerPoint lundi matin ; répétition lundi après-midi. Langue de travail : français.

## Règles qui ne changent jamais
1. **Contrôle avant tout commit**, chaîné avec `&&`, SANS pipe (un `| tail` masque le code de sortie) :
   `docker compose --profile dev run --rm --no-deps dev sh -c 'python -m pytest -q -p no:cacheprovider && ruff check . && mypy src && python scripts/preenregistrer_partitions.py --verifier'`
   Commit seulement si tout est vert. Jamais de `--force`, jamais de `--no-verify`, jamais de commit amendé.
2. **Aucun push sans ordre explicite de Saliou** dans la consigne en cours. Aucune pull request : c'est Saliou qui les ouvre.
3. **Manifeste préenregistré** `docs/protocoles/partitions.csv` : SHA-256 `a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058`, doit rester IDENTIQUE. Ne jamais le régénérer.
4. **2025 (protocole T) est scellé** : ni pour régler, ni pour choisir, ni pour regarder un score avant l'évaluation finale. Le code le refuse.
5. **Pas de fuite** : séries NDVI tronquées à la décade 7 AVANT interpolation et lissage ; pas de climat de saison à d7 (suffixe `_retro`) ; `departement`, `region`, `cooperative` jamais des variables ; imputation, standardisation et réglage appris sur l'apprentissage du pli seul (`ensembles_de_reglage`).
6. **Rien d'inventé.** Un point ambigu va dans « Questions pour Saliou » du rapport, avec l'option la plus prudente appliquée en attendant. Tu proposes, Saliou décide.
7. **Commits** : préfixe `AGRO-<n> US<xx>: ...` (clés dans `docs/jira_correspondance.md`), une seule clé par commit ; l'historique antérieur n'est pas réécrit. Fins de ligne LF (`.gitattributes`).
8. **Chaque consigne se termine par un rapport** `docs/consignes/rapport_consigne_<nn>.md` : sorties réelles, commits, couverture, section « Observations et questions » (5 points au plus, les plus graves d'abord : constat avec fichier ou ligne, pourquoi c'est un problème, option recommandée). Puis tu t'arrêtes.

## Décisions de Saliou à ne pas rouvrir
D-44 (réglage interne), D-45 (`decade_max_d7` retirée pour tous les modèles), D-46 (GRU et ablation non sacrifiables), D-47 (R11 documentée). Engrais manquant : médiane par culture. Sorties bornées à 0, quantiles non croisés. Pratiques supposées connues à d7 (D-43, confirmé oralement par l'enseignant le 27/10 ; analyse de sensibilité sans ces variables maintenue). LLM (décision de Saliou du 27/10, D-02) : API (Gemini) comme modèle principal, petit modèle local facultatif et désactivé par défaut (ENF-04) ; confirmation écrite de l'enseignant en attente.
Décisions du 27/10 : D-48 (GRU retenu par la règle, confirmé sous condition que SHAP soit faisable sur le GRU ; limites écrites), D-49 (GRU sur S, D et ST), D-50 (`date_publication` du registre RAG validée), D-51 (conception du RAG dans `docs/rag/conception.md`, chaque point à valider par mesure).
Décisions du 28/10 : D-52 (« tout » pour T), D-53 (GRU confirmé définitivement ; accord de rang 0,59 avec LightGBM), D-54 (explication servie : « culture et variété » et « NDVI de fin de période » regroupés, somme des contributions), D-55 (variante GRU « sans parcelle » déclarée, rapportée en secondaire sur T, aucun choix sur T).

## Où chercher
`docs/plan_de_developpement.md`, `docs/plan_calendrier_09-11.md`, `docs/decisions_et_ambiguities.md`, `docs/matrice_conformite.csv`, `docs/protocoles/`, `docs/technique.md`, `docs/consignes/`.
