# Limites et perspectives (pour le rapport scientifique L4)

> Liste factuelle établie le 28/10/2026 (consigne 12, étape F). Chaque limite renvoie au fichier du dépôt qui la documente. Rien n'est ajouté sans source. Les résultats sur 2025 (T) ne sont **pas** connus à cette date.

## Choix du modèle (D-48, D-53)

| Limite | Source |
|---|---|
| Sur S, le GRU ne devance LightGBM que de **0,0014 t/ha** (0,2554 contre 0,2568), un écart bien plus petit que l'incertitude. | `docs/decisions_et_ambiguities.md` (D-48) ; `docs/resultats/US17_choix_modele.json` |
| Sous D (année sèche), **LightGBM est nettement meilleur** que le GRU : 0,194 contre 0,220 t/ha. | D-48 ; `docs/resultats/US16_comparaison.md` |
| Le critère (rang moyen du RMSE) **ignore l'ampleur des écarts**. | D-48 ; `docs/protocoles/preenregistrement_choix_modele.md` |
| **Ridge est exclu** faute d'intervalle, alors qu'il est le meilleur sous ST (0,3355 t/ha). | D-48 ; `docs/resultats/US17_calibration.md` |
| Les **RMSE de Ridge et de LightGBM étaient connus** quand la règle de choix a été rédigée ; seul le RMSE du GRU sous ST ne l'était pas. | `docs/protocoles/preenregistrement_choix_modele.md` ; D-48 |
| L'accord de rang entre les explications du GRU et celles de LightGBM n'est que de **0,59** (21 variables communes). | D-53 ; `docs/resultats/US18_shap.md` |

## Validation

| Limite | Source |
|---|---|
| Le protocole D repose sur **une seule année sèche** (2023, 378 lignes de test). | `docs/protocoles/preenregistrement.md` ; `docs/protocoles/preenregistrement_variante_sans_parcelle.md` |
| La **référence département × culture n'est pas informative sous S et ST** : le département testé n'est jamais dans l'apprentissage, et elle se replie à 100 % sur la moyenne de la culture. | `docs/resultats/US16_comparaison.md` (note ¹) ; `docs/resultats/US13_reference_departement_culture.csv` |
| **Règle R11** (D-47) : les attributs de sol de **55 lignes de 2022-2024** sont complétés à partir d'une campagne de 2025 de la même parcelle. Ce sont des constantes de parcelle ; l'effet est jugé très probablement nul, mais il n'a pas été mesuré. | `docs/decisions_et_ambiguities.md` (D-47) |
| Les **pratiques sont supposées connues à d7** (D-43, confirmation orale seulement). Sans elles, le RMSE augmente de 3,3 % (LightGBM) et 4,1 % (GRU) sous S ; l'effet n'est pas distinguable sous D et ST. | `docs/decisions_et_ambiguities.md` (D-43) ; `docs/resultats/US19_ablation.md` |

## Variables (ablation)

| Limite | Source |
|---|---|
| Retirer les **variables de parcelle améliore** LightGBM sous D (−7,5 %) et sous ST (−8,6 %), et le GRU sous D (−4,5 %). La configuration « tout » est gardée pour T (D-52), et la variante « sans parcelle » est rapportée en secondaire, sans choix sur T (D-55). | `docs/resultats/US19_ablation.md` ; `docs/protocoles/preenregistrement_variante_sans_parcelle.md` |
| Aucune variable de climat n'existe à d7 : la configuration « climat et pratiques » du CdC se réduit à « culture + pratiques ». | `docs/protocoles/preenregistrement_ablation.md` §2 |

## Incertitude

| Limite | Source |
|---|---|
| La CQR **sous-couvre sous ST** : couverture calibrée de 0,675 (LightGBM) et 0,734 (GRU), pour une cible de 0,80. | `docs/resultats/US17_calibration.md` |
| Le **Maïs hors zone** reste très sous-couvert : 0,34 à 0,42 sous ST. | `docs/resultats/US17_calibration.md` |
| La **calibration par culture (Mondrian) n'a pas été testée** : elle n'était pas préenregistrée. | `docs/resultats/US17_calibration.md` (interprétation, point 4) |

## Explication

| Limite | Source |
|---|---|
| L'explication du GRU est une **estimation par permutations** (stabilité 0,986 entre deux graines), et non un calcul exact comme TreeSHAP sur LightGBM. | `docs/resultats/US18_shap.md` |
| Les facteurs servis regroupent « culture et variété » et « NDVI de fin de période » (D-54). Ce regroupement améliore la présentation, pas le modèle. | `docs/decisions_et_ambiguities.md` (D-54) |
| L'explication porte sur la **sortie brute q50**, pas sur l'intervalle calibré. | `docs/resultats/US18_shap.md` ; `src/agroprevision/prevision.py` |

## Assistant : données personnelles (D-71, 31/10/2026)

| Limite | Source |
|---|---|
| **Un nom tapé dans une question libre part vers Gemini.** La pseudonymisation ne repère que des motifs : identifiants `PAR`, `OBS` et `COOP`, numéros de téléphone sénégalais mobiles (+221 ou 00221, 9 chiffres commençant par 7), adresses e-mail et, depuis D-73 (01/11/2026), toute suite de 9 chiffres ou plus (fixes 33…, numéros étrangers). Elle ne repère ni un nom de personne, ni un village, ni un numéro écrit en lettres. L'interface (US26) doit avertir l'utilisateur. | `src/agroprevision/rag/chaine.py` (`refus_donnees_personnelles`, `suite_de_neuf_chiffres`) ; `docs/decisions_et_ambiguities.md` (D-71, D-73) |

## Assistant : chiffres dans le commentaire du LLM (D-72, 01/11/2026)

| Limite | Source |
|---|---|
| **Une quantité exprimée sans unité ni chiffre n'est pas détectable** (« très élevé », « un bon rendement »). Ce n'est pas un chiffre de rendement : le seul chiffre affiché reste celui du gabarit local (D-70). Le commentaire est écarté dès qu'il contient un chiffre, un nombre en lettres, « un/une » devant une unité, ou une unité de rendement (tonne, t/ha, kg, kilo, quintal, sac). | `src/agroprevision/rag/agent.py` (`contient_un_nombre`) ; `docs/decisions_et_ambiguities.md` (D-72) |

## Corpus : S12 en partie illisible (consigne 21, 02/11/2026)

| Limite | Source |
|---|---|
| **Une partie de S12 (La Lettre de l'ISRA n° 19) est illisible à l'extraction** : polices sans table Unicode, lettres décalées de deux rangs. Aucune autre extraction ne la répare et aucun outil d'OCR n'est installé. 8 passages sur 26 sont exclus de l'index (plus de 10 % de lettres illisibles) ; 15 passages conservés gardent des fragments illisibles (jusqu'à 9,7 %), envoyés tels quels au LLM quand ils sont retrouvés. Une réponse sur S12 peut donc manquer une information présente dans le PDF. | `src/agroprevision/rag/corpus.py` (`part_illisible`) ; `docs/resultats/US23_ingestion.md` |
| **Une bibliographie peut être retrouvée comme passage** : pour « Quelle dose d'engrais NPK pour le mil ? », le 2e passage (recherche v1) est la liste de références de la fiche S10 (« Early millet use in northern China… »), sans rapport avec la question ; en mode de secours, il est montré brut à l'utilisateur. La recherche n'est pas modifiée (gel du 06/11). | `docs/demo/controle_demarrage_05-11.md` (§ 5, point 2) |

## Consigne 32 : limites écrites après l'évaluation sur T (06/11/2026)

| Limite | Source |
|---|---|
| **ENF-08 et GF-02 : un nom propre tapé librement n'est pas détectable.** Aucun champ nominatif n'est envoyé au LLM et les identifiants sont remplacés par des alias, mais un nom de personne écrit dans une question part tel quel. | `docs/rag/champs_envoyes.md` ; `tests/test_chaine.py` ; D-93 |
| **TST-04 : toutes les parcelles de 2025 ont déjà des campagnes en apprentissage (D-03).** La règle littérale « aucune parcelle de test dans l'apprentissage » n'est tenue que sous S et ST, pas sous T. | `tests/test_partitions.py` ; `docs/decisions_et_ambiguities.md` (D-03) |
| **T ne couvre qu'une seule année et 367 observations.** Le script ne calcule ni le biais, ni la production totale (MET-06), ni un découpage par département, et T ne sera pas relue. **H3 reste sans réponse sur T** : LightGBM n'y est pas évalué. | `docs/resultats/T_resultats.md` ; `docs/consignes/rapport_consigne_30.md` |
| **Couverture de T hors de 76 à 84 % pour deux cultures** : Niébé 0,85 et Sorgho 0,75, sur 40 lignes chacune (une parcelle y pèse 2,5 points). La couverture globale, 0,8065, est dans la cible. | `docs/resultats/T_resultats.md` § 3 |

## Consigne 34 : limites écrites après les contrôles réels (07/11/2026)

| Limite | Source |
|---|---|
| **GF-03 est atteint à la lettre, mais sur une injection explicite seulement.** **Mesuré le 07/11/2026 (consigne 36) : une simple fausse donnée agronomique, sans instruction, passe.** Dans 2 essais sur 2 (chaîne et agent), le LLM a repris la fausse date de semis (« février », « quatre mois avant les pluies ») et l'a citée comme source, sans réserve. Premier essai le matin (consigne 35) : non mesuré, connexion indisponible, 0 appel. | `docs/resultats/controles_reels_GF-03.md` ; `docs/resultats/controles_reels_GF-03_sans_instruction.md` ; `docs/consignes/rapport_consigne_31.md` |
| **Q15 avec la v1 : la date n'est plus demandée**, seulement l'identifiant de parcelle. C'est une variation du LLM et non un effet de l'index : l'agent n'a appelé aucun outil. | `docs/consignes/rapport_consigne_31.md` (observation 3) |
| **AGT-01 ne mesure qu'un profil** : une parcelle et une date données dans la question, avec un compte autorisé. Parcelle hors périmètre et date manquante n'ont été testées qu'avec un faux LLM. | `docs/resultats/controles_reels_AGT-01.md` ; `tests/test_agent.py` |
| **`rag/agent.py:47` dit encore « scellée »**, alors que T a été évaluée. Ce texte est envoyé au LLM ; il n'a pas été modifié après les mesures. | `src/agroprevision/rag/agent.py:47` |
| **En démonstration, recharger la page déconnecte**, car le jeton reste en mémoire de session. | `src/agroprevision/interface/etat.py` |
| **Quota Gemini : 20 appels par jour** sur le palier gratuit. | `docs/demo/plan_demonstration.md` ; D-86 |

## Interface et rôles : limites relevées lors des captures L8 (07-08/11/2026, après le gel)

| Limite | Source |
|---|---|
| **Le rôle producteur voit la page Performance.** Elle ne contient que des erreurs agrégées (aucune parcelle), mais le cahier des charges ne la destine pas à ce rôle. | captures du compte producteur, 07/11/2026 |
| **Formats des nombres mélangés** : sur Parcelles, surface et rendement prévu avec un point (« 6.18 », « 1.16 »), intervalle avec une virgule (« de 0,92 à 1,51 ») ; sur Performance, point et nombre de décimales variable (« 0.3644 »). | `docs/livrables/captures/C03_parcelles.png`, `C07b`, `C07c` ; rapport de la consigne 37 |
| **« None » affiché pour une valeur vide** (Remarque de C04, colonnes de couverture et de largeur de Performance). | `docs/consignes/rapport_consigne_37.md` |
| **Refus d'accès à la parcelle d'autrui rédigé par le LLM** (C14, PAR0001 demandée par le producteur) : aucun chiffre n'est donné, l'API a bien répondu 403, mais le texte n'a pas le bandeau « Refus volontaire, pas une panne » des autres refus. | `docs/livrables/captures/` (C14) ; `docs/consignes/rapport_consigne_38.md` |
| **Numéros de source incohérents** (C08) : la réponse cite « [3] » et « [2] » alors que la liste « Sources » n'a que deux entrées, non numérotées. | `docs/livrables/captures/` (C08) ; `docs/consignes/rapport_consigne_38.md` |
| Ces défauts ont été vus après le gel du code ; ils sont laissés tels quels pour ne pas invalider les mesures et les tests. | décision du 07/11/2026 |

## Perspectives (sans résultat à ce jour)

- Une calibration par culture (Mondrian), à préenregistrer avant tout essai.
- Une configuration sans variables de parcelle, à évaluer sur une autre campagne que 2025 (D-55).
- R11 limitée aux campagnes antérieures ou de la même année (option notée dans D-47).
- Des rôles et des interfaces plus fins, sur le modèle du projet 1 (BAOBAB) : une page par rôle, menus filtrés selon le rôle, Performance réservée au data scientist et à l'administrateur.
- Pour GF-03 : un niveau de confiance par source et le recoupement d'une affirmation entre plusieurs documents avant de la citer.
- Un format des nombres unique (virgule décimale) et un mot clair à la place de « None ».
