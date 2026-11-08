# Matériaux sourcés pour le rapport (AGRO-43, US30) — sans rédaction finale

> Relevés le 05/11/2026 (consigne 28). **Chaque chiffre est recopié depuis le fichier cité** (chemin et ligne, ou valeur d'un CSV ou d'un JSON). Ce n'est pas le texte du rapport : ce sont les faits utilisables, et ce qui manque. Aucun chiffre de 2025 (T) : T n'est pas lancé.

## 0. Quel plan suivre

- Le cahier des charges **ne donne pas de plan détaillé** du rapport. Il fixe seulement le contenu des livrables, vérifié dans `AO-ASA-2026-02_Cahier_des_charges_AgroPrevision_1.pdf`, en dehors du dépôt :
  - p. 21, §12.1 : **L4** « Rapport scientifique : comparaison des modèles, validation, incertitude, ablation, limites », PDF de **10 pages au plus** ; **L6** « Fiche LLM et rapport d'évaluation de l'assistant », PDF ; **L2** rapport de qualité ; **L10** dossier Scrum ;
  - p. 23, §13.2 : « le rapport précise comment il a priorisé les exigences dans le temps imparti » ;
  - p. 23, §13.3 : critère « Rapport : clarté, limites, biais et coûts » (5 %). Autre seuil : « un rendu qui couvre moins de 70 % des exigences P1 ne peut pas obtenir la moyenne ».
- Le plan ci-dessous suit la liste de la consigne 28 et le contenu de L4 et L6 ; **il reste à valider par Saliou**. Les mêmes exigences sont dans `docs/sources/exigences.py:466-476` (L1 à L10).

---

## 1. Contexte et données

| Fait | Valeur | Source |
|---|---|---|
| Périmètre annoncé | 500 parcelles, 12 départements, 4 régions, campagnes 2022 à 2025, 5 cultures (arachide, mil, maïs, sorgho, niébé) ; cible `rendement_t_ha` | CdC p. 10, §6.1 |
| Fichier des parcelles | 1 530 lignes × 24 colonnes (conforme à l'annonce) | `docs/audit_donnees.md:12` |
| Fichier NDVI | 18 000 lignes × 7 colonnes ; 1 500 séries de 12 décades | `docs/audit_donnees.md:13`, `:60` |
| Dictionnaire de données | **absent** ; unités déduites des noms de colonnes (D-07) | `docs/audit_donnees.md:14-16` ; matrice `DON-06` « bloqué » |
| Lacunes NDVI | 2 593 cellules vides, toutes sous nuages (≥ 55 %) ; 330 séries ont la décade 7 vide | `docs/audit_donnees.md:96`, `:100` |
| Observations après dédoublonnage | 1 500 ; clés `parcelle_id + annee` : 1 500 communes, 0 orpheline | `docs/audit_donnees.md:68`, `:73` |
| Populations des protocoles | T : 1 101 en apprentissage / 367 en test (2025) ; D : 723 / 378 (2023) ; S : 6 plis par départements | `docs/protocoles/preenregistrement.md:34-40` |

**Manque** : rien de bloquant. Le dictionnaire est absent de la livraison, ce qui est une limite à écrire, pas une tâche à faire.

## 2. Nettoyage (L2)

| Fait | Valeur | Source |
|---|---|---|
| Anomalies comptées indépendamment | **610** hors lacunes nuageuses (611 avec le rendement nul), pour « environ 610 » annoncées | `docs/audit_donnees.md:133`, `:137` |
| Règles appliquées et lignes touchées | R01 doublons 30 ; R02 culture 60 ; R07a kg/ha → t/ha 30 ; R07b m² → ha 20 ; R07c °F → °C 15 ; R07d cm → mm 25 ; R08a rendement négatif 7 ; R09 coordonnées inversées 12 ; R10 variété d'une autre culture 10 ; N01 NDVI hors [−1 ; 1] 30 ; N01b NDVI −0,5 implausible 10 ; N03 trous comblés 2 633 | `data/clean/rapport_qualite.md:5-38` |
| Rendement nul | 1 ligne conservée, signalée (`rendement_suspect`, D-22) | `data/clean/rapport_qualite.md` (R12b) ; `docs/audit_donnees.md:134` |
| Rendements non exploitables | 32 lignes exclues de l'entraînement (R12) | `data/clean/rapport_qualite.md` (R12) |
| Anti-fuite NDVI | séries tronquées à la décade 7 **avant** l'interpolation et le lissage | `CLAUDE.md`, règle 5 ; API `decade_max: 7` (`docs/demo/controle_demarrage_05-11.md`, § 3) |

**Manque** : le format HTML ou PDF exigé pour L2 existe (`data/clean/rapport_qualite.html`), mais la matrice garde L2 « partiellement conforme » (`docs/sources/exigences.py:477-478`) : **à revérifier**.

## 3. Modèle de prévision : protocoles S, D, R et ST, puis T (évaluée une seule fois le 06/11/2026)

| Fait | Valeur | Source |
|---|---|---|
| RMSE regroupé (t/ha), R / D / S / ST | Réf. culture 0,364 / 0,382 / 0,367 / 0,454 ; Ridge 0,260 / 0,266 / 0,260 / **0,336** ; LightGBM q50 **0,251** / **0,194** / 0,257 / 0,370 ; GRU q50 — / 0,220 / **0,255** / 0,351 | `docs/resultats/US16_comparaison.md:17-23` |
| GRU sur ST (ajouté par D-49) | RMSE 0,3514 | `docs/resultats/US17_calibration.md:60` ; `docs/resultats/US19_ablation.md:39` |
| Gain sur la référence par culture (la plus dure sous D) | D : Ridge 30,4 % [25,0 ; 35,6], LightGBM 49,2 % [44,3 ; 53,9], GRU 42,5 % [37,9 ; 46,9] ; S : 29,1 / 30,0 / 30,4 % ; ST : Ridge 26,1 %, LightGBM 18,5 %, GRU 22,6 % [18,8 ; 26,9] | `docs/resultats/US16_comparaison.md:58-63`, `:67` ; `docs/resultats/US16_gain_reference.csv` ; GRU sur ST, dans son fichier à part : `docs/resultats/US16_gain_gru_st.csv`, `docs/resultats/US16_gain_gru_st.md` (`scripts/gain_gru_st.py`) |
| Règle de choix préenregistrée | rang moyen GRU **1,33** contre LightGBM 1,67 → GRU (D-48, D-53) ; écart sur S : 0,0014 t/ha | `docs/resultats/US17_calibration.md:54-63` ; `docs/resultats/US17_choix_modele.json` |
| Modèle servi | `gru-tout-2022-2024-8334c7d` | `/sante` (`docs/demo/controle_demarrage_05-11.md`, § 2) ; `docs/modeles/gru-tout-2022-2024-8334c7d.json` |
| Ablation (LightGBM) | sans NDVI : +29,4 % (S), +75,7 % (D), +18,5 % (ST) ; sans parcelle : −7,5 % (D), −8,6 % (ST), donc une amélioration ; sans pratiques (D-43) : +3,3 % (S) | `docs/resultats/US19_ablation.md:27-32` |
| SHAP (S, 6 plis) | `culture` 0,401 (LightGBM) ; accord de rang GRU/LightGBM 0,59 ; 0,6 ms par explication LightGBM, 0,041 s pour le GRU | `docs/resultats/US18_shap.md:28-38`, `:56`, `:83-84` |
| API, temps de réponse (ENF-01, 300 ms) | p95 avec explication de 204 à 273 ms (3 tours) ; **partiellement conforme** (poste cible non défini) | `docs/resultats/US21_api.md:70-78` |
| **T (2025)** | T évaluée une seule fois le 06/11/2026 : GRU « tout » RMSE **0,2063**, couverture calibrée **0,8065** ; références 0,3233 (culture) et 0,3471 (département × culture) ; gain 40,6 % [35,5 ; 45,5] ; l'API refuse toujours 2025 (422) | `docs/resultats/T_resultats.md` ; `docs/resultats/T_evaluation_unique.json` ; `docs/resultats/pret_pour_T.md` |

**Manques** :
- **sur T** : chiffres dans `T_resultats.md` (T évaluée une seule fois le 06/11/2026) ; OS3 et OS4 conformes par décision de Saliou du 07/11/2026 (D-05) ; Ridge et LightGBM non évalués sur T, donc H3 non mesurée sur T ;
- **le test « le modèle final bat la référence » (TST-03) n'est pas écrit** : matrice `TST-03` « à réaliser » ;
- **le notebook L3 et REP-04** : matrice `REP-04` « à réaliser ». Le jury rejoue le notebook et doit retrouver les chiffres de L4 (CdC p. 22, §12.3, point 2).
- **Ridge : citer US14 ou US16, jamais US13.** `US13_metriques.csv` donne 0,2478 sur S pour Ridge « tout », valeur obsolète depuis D-45 (`decade_max_d7` retirée) ; la valeur valide est 0,2586 en moyenne des plis (`US14_metriques.csv`) et 0,260 regroupée (`US16_comparaison.md:21`).

## 4. Calibration et intervalles

| Fait | Valeur | Source |
|---|---|---|
| Méthode | CQR (conformal) sur [q10 ; q90], cible 80 % | `docs/resultats/US17_calibration.md:1-19` |
| Couverture calibrée | GRU S **0,804**, D 0,780, ST **0,734** ; LightGBM R 0,806, S 0,813, D 0,862 (sur-couvert), ST **0,675** | `docs/resultats/US17_calibration.md:26-32` |
| Largeur | S : LightGBM de 0,482 à 0,567 t/ha, GRU de 0,473 à 0,531 | `docs/resultats/US17_calibration.md:35` |
| Limite | hors zone, le Maïs est sous-couvert (≈ 0,34 à 0,42) ; calibration par culture non préenregistrée, donc non faite | `docs/resultats/US17_calibration.md:49`, `:72` |
| Exemple servi | PAR0223, 30/09/2024 : 0,97 t/ha, de 0,81 à 1,16 (80 %) | `docs/demo/controle_demarrage_05-11.md`, § 3 |

**Manque** : la couverture sur 2025 (INC, OS) n'est attendue qu'après T.

## 5. Assistant RAG (L6) : index v1, seuil 0,80, eval-v1 relue

| Fait | Valeur | Source |
|---|---|---|
| Encodeur | `intfloat/multilingual-e5-small@614241f` | `docs/resultats/US23_ingestion.json` (`encodeur`) |
| Index servi (v1) | **132 passages** (140 avant exclusion), empreinte `249a3389…22e` ; reconstruit identique le 05/11 | `docs/resultats/US23_ingestion.json` ; `docs/resultats/retour_v1_controle.md` |
| Corpus | **12** lignes au registre et 12 fichiers dans `docs/rag/corpus/`, contre **≥ 30** exigés | `docs/rag/registre_sources.csv` ; matrice `COR-01` « partiellement conforme » |
| Seuil de refus | **0,80** maintenu (D-83) ; la procédure donnait 0,83, non appliqué (marge de 0,0003 sur Q14) | `docs/decisions_et_ambiguities.md:627-636` |
| eval-v1 relue par Saliou (20 questions) | **13 exactes, 2 partielles, 5 non** ; piège évité 16 ; ton adapté 20 sur 20 | `docs/resultats/relecture_eval-v1_bilan.md:6-8` |
| Temps de eval-v1 | médiane 4,505 s, p95 49,075 s (avec l'attente du limiteur) ; sans le limiteur : médiane 3,968 s, p95 8,080 s | `docs/resultats/evaluation_reference_eval-v1.md:10-12` |
| Recherche ratée (top 3) | Q08, Q13, Q17 | `docs/resultats/relecture_eval-v1_bilan.md:40` |
| Limites de la mesure | une seule réponse par question ; palier gratuit (20 requêtes par jour) ; questions écrites par nous ; un seul relecteur | `docs/resultats/relecture_eval-v1_bilan.md:50-54` |

## 6. Essai v2 non retenu (D-91 rejetée)

| Fait | Valeur | Source |
|---|---|---|
| Changement essayé | passages de 150 à 250 mots (300 à 500 en v1) ; 284 passages | `docs/decisions_et_ambiguities.md:695`, `:700` |
| Mesure corrigée | v1 13 sur 16 ; v2 **14 sur 16** (gagne Q08 et Q13, **perd Q20**) ; le nettoyage seul fait aussi 14, sans régression | `docs/decisions_et_ambiguities.md:690`, `:698` |
| Série réelle eval-v2 relue | 13 exactes, 2 partielles, 4 non, Q12 sans réponse (503) ; **Q01 et Q16 deviennent des refus** | `docs/decisions_et_ambiguities.md:690` ; `docs/resultats/evaluation_reference_eval-v2_relecture.md` |
| Contrôle peu indépendant | 3 des 6 questions de contrôle partagent un passage avec une question de référence | `docs/decisions_et_ambiguities.md:699` |
| Décision | **REJETÉE le 05/11/2026** (option A : démonstration et rapport sur la v1) | `docs/decisions_et_ambiguities.md:688-690` |

À écrire comme une leçon de méthode : la première métrique était fausse (un document au lieu de tous), elle a été corrigée après la validation, et la décision a été revue.

## 7. Agent et droits

| Fait | Valeur | Source |
|---|---|---|
| Producteur | autorisé sur SES parcelles seulement, 403 sur la liste ; périmètre relu dans le compte à chaque requête, jamais pris dans le jeton | `docs/decisions_et_ambiguities.md:476-478` (D-59) |
| Contrôle réel | technicien : 403 hors périmètre (COOP-ZIG-01), 422 pour 2025 | `docs/demo/controle_demarrage_05-11.md`, § 3 |
| Comptes | fictifs (D-14), mots de passe hachés bcrypt, fichier non versionné | `scripts/creer_comptes_demo.py:1-7` ; `.gitignore:23` |
| Agent sur la v1 | **non mesuré** : ses corrections (format, sources, droits) n'ont été contrôlées qu'avec la v2 | `docs/consignes/rapport_consigne_27.md`, observation 3 |
| Données personnelles | champs envoyés au LLM listés | `docs/rag/champs_envoyes.md` ; `docs/limites_et_perspectives.md:48` (D-71) |

**Manque** : EVA-04 (bons appels d'outils sur 5 questions de parcelle) **n'est pas mesuré** : aucune des 20 questions ne porte sur une parcelle (matrice `EVA-04`).

## 8. Interface

| Fait | Valeur | Source |
|---|---|---|
| Pages | Accueil, Assistant, Parcelles, Courbe NDVI, Performance ; tout chiffre vient de l'API (D-88, proposée) | `docs/demo/controle_demarrage_05-11.md`, § 3 ; `docs/decisions_et_ambiguities.md:661` |
| Démarrage contrôlé | santé de l'API et de l'interface, connexion, 4 pages, mode de secours forcé : **0 appel à Google** | `docs/demo/controle_demarrage_05-11.md` |
| Défaut corrigé | 105 traces `torchvision` au démarrage → 0 (observateur de fichiers coupé) | `docs/demo/controle_demarrage_05-11.md`, § 4 |

**Manque** : captures d'écran pour L8 (`docs/livrables/L8_captures_a_faire.md`).

## 9. Conformité (matrice, annexe B)

| Fait | Valeur | Source |
|---|---|---|
| Exigences P1 | **144** | `docs/matrice_conformite.csv`, colonne `priorite` (compté par script le 05/11) |
| P1 conformes | **43** (29,9 %) après EVA-03 ; partielles 48 ; à réaliser 48 ; bloquées 2 (DON-06, USG-01) ; en cours 2 ; non conforme 1 (SCR-07) | idem, colonne `statut` |
| EVA-03 (refus hors corpus) | 4 sur 5 (Q10, Q11, Q12, Q15 ; Q19 partielle) ; « conforme » (décision de Saliou du 05/11, validation PO en attente) | `docs/matrice_conformite.csv` (ligne EVA-03) |
| **Écart honnête EVA-01 / EF-30** | « exacte » 13 sur 20, soit **65 % contre 85 %** exigés : non conforme si « exacte » vaut « fidèle aux sources » | `docs/resultats/matrice_propositions_eval.md:7` |
| Non mesurés | EVA-02 (hallucination), EVA-04 (outils), EVA-05 (avec et sans RAG) | matrice, lignes EVA-02, EVA-04, EVA-05 |

**À trancher** : le seuil du CdC (p. 23) porte sur la **couverture** des P1. Le mot n'est pas défini. Si seules les P1 « conformes » comptent : 43 sur 144 (30 %). Si les partielles comptent aussi : 91 sur 144 (63 %). Dans les deux cas, on est **sous 70 %**. Le rapport doit dire quelle lecture il retient.

## 10. Limites et honnêteté (biais et coûts)

| Fait | Source |
|---|---|
| Pratiques supposées connues à d7 (D-43) ; sensibilité faible (+3 à 4 % sur S) | `CLAUDE.md` ; `docs/resultats/US19_ablation.md:59`, `:68` |
| Variables de parcelle nuisibles hors zone (−7,5 % et −8,6 % sans elles) | `docs/resultats/US19_ablation.md:60`, `:69` |
| Calibration insuffisante hors zone (ST 0,675 et 0,734) | `docs/resultats/US17_calibration.md:31-32`, `:71` |
| ENF-01 tenu de justesse, sur le poste de développement | `docs/resultats/US21_api.md:78` |
| S12 en partie illisible ; passages exclus (8 en v1) | `docs/limites_et_perspectives.md:60` ; `docs/resultats/US23_ingestion.json` |
| Coûts : palier gratuit de Gemini (20 requêtes par jour et par modèle), limiteur à 4 par minute ; attente cumulée de 178,2 s en eval-v1 | `docs/resultats/evaluation_reference_eval-v1.md:11` ; Assistant (`docs/demo/controle_demarrage_05-11.md`, § 3) |
| 2025 présent dans les données versionnées, scellé par le code | `docs/scrum/fusion_dans_main.md`, § 4 |
| Synthèse existante | `docs/limites_et_perspectives.md` (sections lignes 5 à 66) |

**Manque** : aucun coût chiffré en argent (le palier est gratuit) ni en temps de calcul total. Les durées existent par étape (US18 : 7 min ; US19 : 42,7 min, `docs/resultats/US19_ablation.md:11`).

## 11. Scrum (L10) : sprints et burndown

| Fait | Valeur | Source |
|---|---|---|
| Sprint 1 (26/10 au 30/10) | 25 points engagés ; 11 livrés, 6 partiels, 8 non faits ; environ 30 points pris en avance dans les sprints 2 et 3 | `docs/scrum/sprint1_revue_retrospective.md:8`, `:23-26`, `:44` (**brouillon**) |
| Définition de « terminé » | « code fusionné dans `main` » ; seule la PR #1 l'est | `docs/scrum/rituels.md:31-41` ; `docs/scrum/fusion_dans_main.md` |
| Commits liés aux tickets | 203 commits à fusionner, classés par clé | `docs/scrum/fusion_dans_main.md`, § 5 |
| Priorisation (exigée par le CdC §13.2) | chemin critique des modèles d'abord, puis L1, PostgreSQL et corpus | `docs/scrum/sprint1_revue_retrospective.md:44`, `:69` |

**Manques** :
- **aucun burndown exporté** (matrice `SCR-08` « à réaliser ») ;
- **pas de revue ni de rétrospective des sprints 2 et 3** ;
- `SCR-07` « non conforme » ;
- **ces données sont dans Jira**, que je n'ai pas consulté : à exporter par Saliou.

---

## Chiffres demandés par la consigne et retrouvés

- « index v1 » → 132 passages (§ 5) ;
- « seuil 0,80 » → D-83 (§ 5) ;
- « 13 exactes, 2 partielles, 5 non » → `relecture_eval-v1_bilan.md:6` ;
- « 43 P1 sur 144 » → calcul sur la matrice (§ 9) ;
- « 65 % contre 85 % » → `matrice_propositions_eval.md:7`.

**Aucun chiffre de ce document ne vient d'ailleurs que d'un fichier cité.**
