# Corpus RAG et questions de référence (US20, AGRO-23)

> Créé le 27/10/2026 (consigne 10, étape D) comme squelette. Corpus ajouté le 28/10/2026 (consigne 13, étape C) : téléchargement autorisé par Saliou pour **12 URL précises seulement**. Aucune autre source et aucun miroir n'ont été cherchés. **Aucune question de référence n'est encore écrite** : elles seront rédigées à partir de passages réellement lus, avec Saliou.

## État du corpus au 30/10/2026

Le dépôt est **privé** : les documents sont commités dans `docs/rag/corpus/` pour que l'installation fonctionne sans réseau. Empreintes : `docs/rag/corpus/SHA256SUMS`.

**12 documents prévus** (registre `registre_sources.csv`) sur **environ 30 visés** (COR-01). **11 sont présents et admis** : 7 téléchargés le 28/10, puis 4 déposés à la main par Saliou et vérifiés le 30/10 (consigne 15). **S02 manque toujours.** La colonne `culture` du registre (D-65) est la source de la métadonnée « culture » des passages.

| id | Fichier | Taille | Pages | Statut | Vérification du contenu |
|---|---|---|---|---|---|
| S05 | `S05.pdf` | 1 053 497 o | 46 | admis (D-61, 29/10) | Ne contient que les répertoires du **maïs et du riz** : aucune occurrence de *Sorghum*, *Pennisetum*, *Vigna* ou *Arachis*. Gardé comme référence sur les **variétés de maïs** ; thème corrigé dans le registre |
| S06 | `S06.pdf` | 4 377 791 o | 17 | admis | « Rapport sur le sorgho au Sénégal » en français et en anglais, dans *Sols africains* vol. XII n° 2-3 (avril-décembre 1967, OUA/CSTR). Conforme au thème ; l'éditeur imprimé est ce bulletin, l'IRAT n'y est cité qu'une fois |
| S08 | `S08.pdf` | 1 117 775 o | 8 | admis | Fiche « Itinéraire technique de l'arachide » ; peu de texte extractible (10 114 caractères) |
| S09 | `S09.pdf` | 1 666 143 o | 8 | admis | Fiche « Comment produire de la semence certifiée d'arachide » |
| S10 | `S10.pdf` | 241 750 o | 3 | admis | Fiche technique « Variété de mil ISMI 9507 » |
| S11 | `S11.pdf` | 1 823 337 o | 5 | admis | Bulletin agrométéorologique, décade du 1er au 10 juin 2020 (GTP, ANACIM) |
| S12 | `S12.pdf` | 17 981 743 o | 28 | admis | *La Lettre de l'ISRA* n° 19, octobre 2022 |
| S01 | `S01.pdf` | 4 215 218 o | 9 | admis (30/10) | **Version ANGLAISE** du rapport PNUD/FAO SCALA (« Scaling up agroecological techniques in the millet-groundnut and market gardening value chains ») ; licence CC BY-NC-SA 3.0 IGO lue dans le document ; © UNDP and FAO, 2025. **adresse non retrouvée (fichier fourni par Saliou)** : le fichier n'indique pas sa propre URL. Conséquence pour COR-02 : ce document n'a pas d'URL vérifiable, donc COR-02 (« URL vérifiables pour 100 % des documents ») reste partiel tant qu'elle manque ; la citation de S01 affiche « adresse non retrouvée » |
| S03 | `S03.pdf` | 253 206 o | 15 | admis (30/10) | Ganyo et al., *J. Appl. Biosci.* 131 (2018), NPK et urée pour le sorgho ; aucune licence trouvée dans le texte |
| S04 | `S04.pdf` | 1 597 867 o | 14 | admis (30/10) | Diallo et Toure, *European Scientific Journal* 12(27), septembre 2016, dose de 15-15-15 sur cinq variétés de maïs doux ; aucune licence trouvée dans le texte |
| S07 | `S07.pdf` | 3 327 922 o | 19 | admis (30/10) | Faye et al., *Sustainability* 15, 4093 (publié le 23/02/2023), densité de semis et engrais du mil ; licence **CC BY 4.0** lue dans le document (la consigne indiquait 3.0) |

Les 4 documents du 30/10 ont été déposés par Saliou (fichiers non téléchargés par Claude) ; `date_acces` = date de vérification dans le dépôt, car la date du téléchargement de Saliou n'est pas connue.

| id | Échec du téléchargement (28/10/2026), sans autre tentative ni autre source | Statut au 30/10 |
|---|---|---|
| S01 | HTTP 404 : page « introuvable » du PNUD | déposé par Saliou, admis |
| S02 | délai dépassé (120 s, aucun octet), puis HTTP 503 à une seconde tentative | **manquant** (page introuvable), a_verifier |
| S03 | HTTP 403 : page de protection anti-robot (« Just a moment… »), non contournée | déposé par Saliou, admis |
| S04 | HTTP 403 : même protection anti-robot, non contournée | déposé par Saliou, admis |
| S07 | HTTP 403 sur la page de l'article : PDF non récupéré, aucune protection contournée | déposé par Saliou, admis |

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

Fichier de Saliou, importé le 02/11/2026 (consigne 21) : 20 lignes, 7 colonnes, UTF-8, fins de ligne LF. Il remplace le squelette de 6 colonnes du 27/10 (la colonne `culture` est ajoutée ; les valeurs de `type` et d'`a_refuser` ont changé). Mode d'emploi et règle d'or : `questions_reference_lisez_moi.md`.

| Colonne | Contenu |
|---|---|
| `id` | Q01 à Q20 |
| `question` | Formulation en français, telle qu'écrite par Saliou (jamais reformulée) |
| `type` | `corpus`, `hors_corpus_proche`, `hors_corpus_culture_absente`, `hors_corpus_partiel`, `agent_sans_parcelle`, `agent_droits`, `corpus_partiel_piege_geographique` |
| `culture` | `arachide`, `mil`, `maïs`, `sorgho`, `niébé`, `transversal` ou `sans objet` |
| `document_attendu` | Document et emplacement attendus, en texte libre (par exemple « S08 p.3 ») ; commence par « aucun » quand aucun passage ne doit fonder la réponse |
| `reponse_attendue_resume` | Résumé vérifié dans le document, avec les pièges à éviter |
| `a_refuser` | `oui` (5 questions), `non` (14) ou `partiel` (Q20) |

## Confidentialité (ENF-08, USG-01)

**Aucune donnée nominative ne doit être envoyée à un LLM externe** (Gemini, décision D-02 du 27/10) : ni nom de producteur, ni identifiant nominatif. Les questions de parcelle passent par des identifiants pseudonymes (`parcelle_id`). Le corpus ne contient que des documents publics. Les clés d'API restent dans `.env`, ignoré par Git (ENF-07).
