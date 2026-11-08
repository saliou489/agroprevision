# Recherche « v2 » (consigne 25, 05/11/2026 ; D-91 validée par Saliou le 05/11, puis mesure CORRIGÉE en consigne 26)

> **ESSAI NON RETENU — voir D-91.** Rejetée par Saliou le 05/11/2026 (consigne 27) : la démonstration et le rapport reposent sur la recherche v1 (`AGRO_RECHERCHE_VERSION=v1`, défaut ; index de 132 passages, empreinte `249a3389…22e`). Ce document reste la trace de l'essai.
> **Correction du 05/11/2026 (consigne 26)** : la mesure de la consigne 25 comptait une question comme réussie dès qu'**un** des documents attendus était dans les 3 premiers passages ; eval-v1 exige **tous** les documents attendus. Seule Q20 (S08 **et** S11) est touchée : en v2, S11 sort des 3 premiers. Les chiffres ci-dessous sont recalculés avec la règle de eval-v1 ; les anciens chiffres (15 sur 16, « aucune régression ») étaient faux. La série réelle eval-v2 confirme : Q20 sans S11.

> **Mesure optimiste : les trois questions ont servi à régler.** Q08, Q13 et Q17 ont guidé le choix des changements ; leur réussite en v2 ne mesure pas la qualité de la recherche sur des questions nouvelles. Les 6 questions de contrôle (`docs/rag/questions_controle_v2.csv`, **à valider par Saliou**) n'ont servi à rien choisir. Aucun appel au LLM : tout est mesuré hors ligne (e5-small, index Chroma local). `eval-v1` reste la mesure de la v1 (D-80).

## Ce qui a changé

- **Découpage** : passages de 150 à 250 mots (300 à 500 en v1), recouvrement de 50 mots inchangé (`MOTS_MIN`, `MOTS_MAX` dans `src/agroprevision/rag/corpus.py`).
- Rien d'autre : les 20 questions et leurs phrases, le seuil (0,80, D-83), le modèle d'embedding, k = 3, le filtre de culture et l'exclusion des passages illisibles (D-81) sont inchangés.
- Deux autres changements ont été essayés puis laissés désactivés (code gardé, testé) : (a) retirer les mots illisibles avant le découpage (`sans_mots_illisibles`) ; (c) placer le titre du document en tête du texte encodé (`construire_index(..., titre_en_tete=True)`).

## Résultats (document attendu dans les 3 premiers passages)

| Variante | Passages | Référence (16 questions) | Contrôle (6 questions) |
|---|---|---|---|
| v1 (300-500 mots) | 132 | 13 | 4 |
| (a) nettoyage seul | 141 | 14 | 4 |
| **(b) passages courts seuls : retenue (D-91)** | 284 | **14** | **5** |
| (c) titre en tête seul | 132 | 13 | 5 |
| a + b + c | 308 | 14 | 5 |

- **Q08** : réussie avec (a), (b) et a+b+c ; **Q13** : réussie avec (b), (c) et a+b+c ; **Q17** : **manquée dans toutes les variantes** (ligne de tableau « EARLY THAI » sans les mots « cycle » ni « rendement »).
- **Régression : Q20** (réussie en v1) est manquée avec (b), (c) et a+b+c : S11 (repère de début de saison) sort des 3 premiers passages. **(a) seul atteint aussi 14 sur 16, sans régression** (il gagne Q08, pas Q13).
- Contrôle : C04 (rendement du sorgho dans le Centre) passe de non à oui ; C01 (rendement de la variété JEKA, autre ligne du même tableau que Q17) reste manquée : même cause que Q17.
- Détail par question et par variante, pages citées : `docs/resultats/recherche_v2_mesures.md` (généré par `scripts/mesurer_recherche_v2.py`).

## Pages citées

Avec des passages plus courts, les pages citées sont plus étroites (par exemple Q01 : « S08 p. 1-4 » en v1, « S08 p. 4 » puis « p. 1-3 » en v2, ce qui répond en partie à la remarque de Saliou « citation p. 1-4 imprécise »). Elles restent celles du document attendu pour les 15 questions réussies. Q08 cite S12 p. 22 puis p. 21-22 (la réponse est en p. 22 du PDF, numérotée 21 dans la revue) ; Q13 cite S06 p. 3-4 (la réponse est en p. 4 du PDF). Q14 cite S09 p. 4-5 au lieu de S09 p. 8 en v1. **Non vérifié** : que le passage cité contienne la phrase de la réponse pour chacune des 15 questions ; seul le document et la plage de pages sont contrôlés.

## Index servi

- Reconstruit hors ligne (`scripts/indexer_corpus.py`) : 284 passages (132 en v1), 306 avant exclusion, 22 exclus comme illisibles (8 en v1) ; tous les passages sont redécoupés, donc tous les identifiants changent.
- Empreinte de l'index : **v1 `249a338906096e34bf8199f057cd6c320f96dbbd7b255e40445c009de1fef22e`** → **v2 `c0a9a30ed6ef377f131dabecaa1a08888a205709438af82a224a2a4f4d2b979a`** (`docs/resultats/US23_ingestion.json`). Le cache (D-84) ne répond donc plus aux questions déjà posées : voulu.
- Passages plus courts, donc prompts plus courts pour le LLM ; effet sur les réponses **non mesuré** (aucun appel réel sur la v2).
