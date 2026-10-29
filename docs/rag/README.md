# Corpus RAG et questions de référence (US20, AGRO-23)

> Créé le 27/10/2026 (consigne 10, étape D) comme squelette. Corpus ajouté le 28/10/2026 (consigne 13, étape C) : téléchargement autorisé par Saliou pour **12 URL précises seulement**. Aucune autre source et aucun miroir n'ont été cherchés. **Aucune question de référence n'est encore écrite** : elles seront rédigées à partir de passages réellement lus, avec Saliou.

## État du corpus au 28/10/2026

Le dépôt est **privé** : les documents sont commités dans `docs/rag/corpus/` pour que l'installation fonctionne sans réseau. Empreintes : `docs/rag/corpus/SHA256SUMS`.

**12 documents prévus** (registre `registre_sources.csv`) sur **environ 30 visés** (COR-01). **7 ont été obtenus**, 5 téléchargements ont échoué :

| id | Fichier | Taille | Pages | Statut | Vérification du contenu |
|---|---|---|---|---|---|
| S05 | `S05.pdf` | 1 053 497 o | 46 | admis (D-61, 29/10) | Ne contient que les répertoires du **maïs et du riz** : aucune occurrence de *Sorghum*, *Pennisetum*, *Vigna* ou *Arachis*. Gardé comme référence sur les **variétés de maïs** ; thème corrigé dans le registre |
| S06 | `S06.pdf` | 4 377 791 o | 17 | admis | « Rapport sur le sorgho au Sénégal » en français et en anglais, dans *Sols africains* vol. XII n° 2-3 (avril-décembre 1967, OUA/CSTR). Conforme au thème ; l'éditeur imprimé est ce bulletin, l'IRAT n'y est cité qu'une fois |
| S08 | `S08.pdf` | 1 117 775 o | 8 | admis | Fiche « Itinéraire technique de l'arachide » ; peu de texte extractible (10 114 caractères) |
| S09 | `S09.pdf` | 1 666 143 o | 8 | admis | Fiche « Comment produire de la semence certifiée d'arachide » |
| S10 | `S10.pdf` | 241 750 o | 3 | admis | Fiche technique « Variété de mil ISMI 9507 » |
| S11 | `S11.pdf` | 1 823 337 o | 5 | admis | Bulletin agrométéorologique, décade du 1er au 10 juin 2020 (GTP, ANACIM) |
| S12 | `S12.pdf` | 17 981 743 o | 28 | admis | *La Lettre de l'ISRA* n° 19, octobre 2022 |

| id | Échec du téléchargement (28/10/2026), sans autre tentative ni autre source | Statut |
|---|---|---|
| S01 | HTTP 404 : page « introuvable » du PNUD | a_verifier |
| S02 | délai dépassé (120 s, aucun octet), puis HTTP 503 à une seconde tentative | a_verifier |
| S03 | HTTP 403 : page de protection anti-robot (« Just a moment… »), non contournée | a_verifier |
| S04 | HTTP 403 : même protection anti-robot, non contournée | a_verifier |
| S07 | HTTP 403 sur la page de l'article : PDF non récupéré, aucune protection contournée | a_verifier |

**Manques connus** : un document local sur le maïs en zone arachidière, le niébé local et des bulletins ANACIM récents (2022-2025). Trois bulletins ANACIM de 2023 sont repérés mais **non ouverts** (`bulletin_dec2_juin_2023.pdf`, `bulletin_dec3_juillet_2023.pdf`, `rapport_annuel_gtp_2023.pdf`, sur anacim.sn) : ils ne sont pas téléchargés dans cette consigne.

**Critère 2 modifié le 29/10/2026** (décision D-61 de Saliou) : voir ci-dessous.

## Objectif (CdC §6.4, exigences COR-01 à COR-03)

- **Environ 30 documents publics** (COR-01) : fiches techniques, bulletins agro-climatiques, guides, fiches variétales, en rapport avec les cultures du projet (arachide, mil, maïs, niébé, sorgho) et le contexte du bassin arachidier.
- **20 questions de référence** (COR-03), dont **5 hors corpus** qui doivent être refusées. Chacune a une réponse attendue et le document source attendu.
- **5 questions sur des parcelles**, qui appellent l'outil de prévision. Leur appartenance aux 20 questions de référence reste ouverte (D-33).

## Critères d'admission d'un document

Un document n'entre dans `registre_sources.csv` (statut `admis`) que si **toutes** ces conditions sont remplies :

1. **Public** : accessible sans compte ni abonnement.
2. **Licence ou conditions de réutilisation notées** (`licence_ou_conditions`). Si aucune n'est trouvée, on écrit « non trouvée » et le document **peut être admis** (D-61) : le dépôt est privé, l'usage pédagogique, et l'éditeur, la date, l'URL et la mention « licence non trouvée » sont notés. **La question est posée par écrit à l'enseignant ; réponse en attente.** À contenu égal, on préfère un document à licence ouverte.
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
