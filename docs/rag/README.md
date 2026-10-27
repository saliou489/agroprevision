# Corpus RAG et questions de référence (US20, AGRO-23) — squelette

> Créé le 27/10/2026 (consigne 10, étape D). **Squelette seulement** : aucun document, aucune source et aucune question n'ont été ajoutés. Rien n'est cité de mémoire et aucune recherche web n'a été faite. Les fichiers CSV ne contiennent que leur en-tête.

## Objectif (CdC §6.4, exigences COR-01 à COR-03)

- **Environ 30 documents publics** (COR-01) : fiches techniques, bulletins agro-climatiques, guides, fiches variétales, en rapport avec les cultures du projet (arachide, mil, maïs, niébé, sorgho) et le contexte du bassin arachidier.
- **20 questions de référence** (COR-03), dont **5 hors corpus** qui doivent être refusées. Chacune a une réponse attendue et le document source attendu.
- **5 questions sur des parcelles**, qui appellent l'outil de prévision. Leur appartenance aux 20 questions de référence reste ouverte (D-33).

## Critères d'admission d'un document

Un document n'entre dans `registre_sources.csv` (statut `admis`) que si **toutes** ces conditions sont remplies :

1. **Public** : accessible sans compte ni abonnement.
2. **Licence ou conditions de réutilisation notées** (`licence_ou_conditions`). Si aucune n'est trouvée, on écrit « non trouvée » et le document reste `a_verifier`.
3. **Date d'accès** notée (`date_acces`, AAAA-MM-JJ). La **date de publication** est notée aussi si elle existe (`date_publication`) : COR-02 demande « titre, éditeur, date, URL ».
4. **Langue** notée (`langue` : fr, en, wo…).
5. **Pertinence agricole** pour les cultures et la zone du projet (`theme`).
6. URL vérifiée au moment de l'ajout. Aucun document n'est ajouté de mémoire.

Valeurs de `statut` : `a_verifier`, `admis`, `rejete` (avec la raison dans le rapport de sprint).

## Questions de référence (`questions_reference.csv`)

| Colonne | Contenu |
|---|---|
| `id` | Q01 à Q20 (puis P01 à P05 pour les questions de parcelle, si D-33 les sépare) |
| `question` | Formulation en français |
| `type` | `agronomie`, `donnees` ou `hors_champ` |
| `document_attendu` | `id` du registre (vide pour `hors_champ`) |
| `reponse_attendue_resume` | Résumé vérifié dans le document |
| `a_refuser` | `oui` pour les 5 questions hors corpus, `non` sinon |

## Confidentialité (ENF-08, USG-01)

**Aucune donnée nominative ne doit être envoyée à un LLM externe** (Gemini, décision D-02 du 27/10) : ni nom de producteur, ni identifiant nominatif. Les questions de parcelle passent par des identifiants pseudonymes (`parcelle_id`). Le corpus ne contient que des documents publics. Les clés d'API restent dans `.env`, ignoré par Git (ENF-07).
