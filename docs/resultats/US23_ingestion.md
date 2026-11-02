# US23 — Ingestion du corpus RAG et index local (consigne 14, étape E)

> Produit le 29/10/2026 par `python scripts/indexer_corpus.py` (Docker, hors ligne : `HF_HUB_OFFLINE=1`). Sorties brutes : `US23_ingestion.json`. **Aucun appel à un LLM, aucune clé, aucun envoi de donnée à l'extérieur.**

## Modèle d'embedding (D-51)

Le téléchargement a été autorisé par Saliou le 29/10 pour ce modèle seul, et lui seul a été téléchargé :

| | |
|---|---|
| Modèle | `intfloat/multilingual-e5-small` |
| Révision | `614241f622f53c4eeff9890bdc4f31cfecc418b3` (figée dans `rag/index.py`) |
| Taille | 493 292 828 octets |
| Dimension | 384 |
| Emplacement | volume Docker `modeles_hf`, hors du dépôt |

Fichiers téléchargés : `config.json`, `model.safetensors`, `modules.json`, `sentence_bert_config.json`, `1_Pooling/config.json`, `README.md`, les fichiers du *tokenizer* (`sentencepiece.bpe.model`, `tokenizer.json`, `tokenizer_config.json`, `special_tokens_map.json`).

Chroma reçoit les vecteurs calculés par ce modèle : il ne télécharge pas son modèle ONNX par défaut, et sa télémétrie est coupée (`anonymized_telemetry=False`).

## Résultat de l'ingestion

| | |
|---|---|
| Documents `admis` présents | S05, S06, S08, S09, S10, S11, S12 (7) |
| Documents entièrement sans texte (écartés, pas d'OCR) | aucun |
| Pages sans texte (signalées) | S06 p. 11 (carte des isohyètes) ; S08 p. 2 |
| Passages indexés | **81** (S05 : 26, S06 : 9, S08 : 4, S09 : 6, S10 : 3, S11 : 7, S12 : 26) |
| Mots par passage | 91 à 500, moyenne 480,6 |
| Index | `artefacts/index_rag/` (ignoré par Git), reconstruit à partir de zéro à chaque lancement |

**Découpage** (D-51, « à valider par mesure ») : passages de 300 à 500 mots, avec 50 mots de recouvrement et une coupe au titre de section quand le passage a déjà 300 mots. Sur ces PDF, l'extraction donne peu de lignes de titre isolées : la plupart des passages sont donc coupés à 500 mots (moyenne 480,6). C'est à revoir quand les 20 questions de référence permettront de mesurer.

## Essai de fonctionnement (pas un réglage)

Deux questions, k = 3, seuil désactivé (0) pour lire les scores :

| Question | Scores (document, pages) |
|---|---|
| « Quelles variétés de maïs sont inscrites au catalogue pour le Sénégal ? » | 0,846 (S06 p. 6-7) ; 0,844 (S05 p. 1-2) ; 0,841 (S11 p. 2-3) |
| « Quel est le prix du billet d'avion Dakar-Paris ? » (hors sujet) | 0,801 (S11 p. 5) ; 0,796 (S12 p. 15-16) ; 0,793 (S12 p. 8-9) |

**Lecture** :
- Les scores d'E5 sont **resserrés** : 0,85 pour une question pertinente, 0,80 pour une question hors sujet.
- Le **seuil provisoire de 0,80** (`SEUIL_PROVISOIRE`) **laisserait passer** cette question hors sujet. Un refus par le seul seuil de similarité séparera mal ; D-51 prévoit aussi la consigne « réponds uniquement avec les passages ».
- Sur la question des variétés de maïs, S06 (sorgho) arrive devant S05 (catalogue du maïs). Les passages de 500 mots diluent le sens.
- **Rien n'est réglé ici** : le seuil et la taille des passages seront fixés sur les 20 questions de référence (COR-03), qui n'existent pas encore, et jamais sur les 5 questions de la recette.

## Réindexation du 30/10/2026 (consigne 15) : 11 documents, métadonnée culture

- Documents indexés : S01, S03, S04, S05, S06, S07, S08, S09, S10, S11, S12. S02 manque toujours.
- **140 passages** :

  | Culture | Passages |
  |---|---|
  | arachide | 10 |
  | maïs | 37 |
  | mil | 27 |
  | sorgho | 25 |
  | transversal | 41 |
  | **niébé** | **0** |

  Aucun document propre au niébé : un filtre « niébé » ne rend que des passages transversaux.
- La culture vient de la colonne `culture` du registre (D-65).
- **Reconstruction à l'identique** : deux passes hors ligne donnent la même empreinte du contenu de l'index (identifiants, textes, métadonnées, vecteurs arrondis à 10⁻⁶) : `bf46f6da205fe20af9f8c46cd35d1ff82f80eefc8aac37ae03b8a78047a3796a`.

## Réindexation du 31/10/2026 (consigne 16)

L'adresse de S01 dans le registre devient « adresse non retrouvée (fichier fourni par Saliou) ». C'est une métadonnée des passages : réindexation hors ligne, 140 passages inchangés, nouvelle empreinte du contenu `70366004420d66e6bab810b70a59d385bc4b481c592834e275ca888c5541a193`. Seule l'URL des 8 passages de S01 change.

## Consigne 19 (01/11/2026) : césures invisibles retirées à l'extraction

`rag/corpus.py` retire la césure invisible U+00AD laissée en fin de ligne par les PDF de S08 et S09 (et deux occurrences dans une page illisible de S12, p. 28), avec le saut de ligne qui la suit : « ger‧mination » redevient « germination ». Réindexation hors ligne (e5-small en cache) :
- 140 passages, mêmes identifiants, mêmes métadonnées, mêmes pages de début et de fin ; aucune césure restante (11 passages en contenaient avant) ;
- **11 passages modifiés** : S08-001 à S08-004, S09-001 à S09-006, S12-026. Seul S12-026 ne diffère que par ces caractères. Pour S08 et S09, recoller les mots réduit le nombre de mots, donc les **limites des passages se décalent** de quelques mots ; le dernier passage raccourcit (S08-004 : 240 → 217 mots ; S09-006 : 132 → 88 mots) ;
- mots par passage : 88 à 500, moyenne 480,1 (`US23_ingestion.json`) ;
- nouvelle empreinte du contenu : `17879df7cf19b2634ac3fd08175336e805969c0b27dfdf7682a06febab85383f`.
Le passage S08-001 contient toujours la phrase sur le taux de germination d'au moins 85 % (question F1). Cette correction n'explique pas le délai de Gemini de la consigne 18 et n'est pas présentée comme telle.

## Consigne 21 (02/11/2026) : passages abîmés de S12 exclus

**Constat** : dans S12 (La Lettre de l'ISRA n° 19), une partie du texte sort illisible, par exemple « VCVFGUEQPPCKUUCPEGU… » au lieu de « état des connaissances… ». Les polices en cause sont des polices Avenir « Identity-H » sans table Unicode : les lettres sortent décalées de deux rangs, en majuscules et souvent sans espaces. Le reste de chaque page est lisible.

**Autres extractions essayées** (même PDF, rien de téléchargé) :

| Méthode | Page 19 (« lot de semences en particulier lorsque ») | Page 22 (Q08 : « une variété à cycle extra-court ») | Page 3 (souveraineté alimentaire) |
|---|---|---|---|
| PyMuPDF `text` (méthode actuelle) | « UGOGPEGUGPRCTVKEWNKGTNQTUSWG » | « 7PG XCTKÅVÅ ¼ E[ENG GZVTCEQWTV » | « 5QWXGTCKPGVÅCNKOGPVCKTG » |
| PyMuPDF `blocks`, `rawdict` | identique | identique | identique |
| PyMuPDF `words` | « UGOGPEGU GP RCTVKEWNKGT NQTUSWG » (espaces rendus, lettres toujours décalées) | idem | idem |
| `pdftotext` 4.06 (hôte), défaut, `-layout`, `-raw` | « UGOGPEGUGPRCTVKEWNKGTNQTUSWG » | « 7PG XCTKÅVÅ ¼ E[ENG GZVTCEQWTV » | identique |
| OCR | **non essayé** : ni `tesseract` ni `ocrmypdf` dans l'image Docker, ni sur l'hôte | | |

Aucune méthode ne rend le texte lisible. Les passages abîmés sont donc exclus de l'index ; le PDF source n'est pas modifié.

**Règle** (`src/agroprevision/rag/corpus.py`, `mot_illisible`, `part_illisible`, testée dans `tests/test_rag.py`) :
- un mot d'au moins 6 lettres, en majuscules à 80 % au moins, est illisible si le décalage inverse de deux lettres le rend plus prononçable (moins de lettres dans des suites d'au moins 3 consonnes) ;
- un passage est exclu si **plus de 10 %** de ses caractères sont dans des mots illisibles (`PART_ILLISIBLE_MAX`).

**Mesure sur les 140 passages** :
- 23 passages de S12 sur 26 ont au moins un mot illisible ; ailleurs, seuls 6 sigles isolés sont pris à tort (DMRCSRV, CNRADA, SHWETASOKE, SARCLAGES, CLCPRO, 3-WASW-B-FKR-), chacun à 0,5 % ou moins de son passage ;
- **8 passages exclus** (part illisible) : S12-003 (25,7 %), S12-004 (15,1 %), S12-012 (14,2 %), S12-013 (13,0 %), S12-019 (26,6 %), S12-020 (18,8 %), S12-022 (11,3 %), S12-024 (14,2 %) ;
- **passages : 140 avant, 132 après** (S12 : 26 → 18 ; transversal : 41 → 33) ; nouvelle empreinte de l'index `249a3389…22e` ;
- le seuil de 10 % a été choisi **après** avoir vu les parts : avec 5 %, 17 passages seraient exclus, dont S12-021 (9,1 %), qui porte la réponse de Q08 (« 90 - 100 jours », zone Centre-sud, lisible). **S12-021 est conservé.**

**Limite** : 15 passages de S12 restent dans l'index avec des fragments illisibles (de 0,6 % à 9,7 % de leurs caractères). Ces fragments partent tels quels dans le prompt quand le passage est retrouvé.
