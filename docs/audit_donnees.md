# Audit des données agricoles — AgroPrévision

> Audit initial du 24 octobre 2026 (phase 3), réalisé sur les fichiers réels.
> Le profilage a été fait **indépendamment du code existant**, avec les données lues comme du texte pour ne rien convertir en silence. Il a ensuite été comparé aux sorties du pipeline existant.
> Les scripts de profilage de l'audit sont temporaires. Leur logique sera intégrée au projet dans US03 (`scripts/profiler_bruts.py`), pour que ces chiffres soient reproductibles par une commande.
> Aucune donnée n'a été modifiée, créée ou imputée pendant cet audit.

## 1. Fichiers présents et absents

| Fichier attendu (CdC §6) | Fichier réel | Présent | Lignes × colonnes réelles | Annoncé | Encodage |
|---|---|---|---|---|---|
| `parcelles_rendements_agrosahel_brut.csv` | identique | oui (2 copies identiques, MD5 `feeb0e31…`) | 1 530 × 24 | 1 530 × 24 ✔ | UTF-8 |
| `series_ndvi_agrosahel.csv` | `series_ndvi_agrosahel_1.csv` | oui (2 copies identiques, MD5 `9182e89d…`) | 18 000 × 7 | 18 000 × 7 ✔ | ASCII |
| Dictionnaire de données | — | **non** | — | annoncé au §6 | — |

Conséquence de l'absence du dictionnaire (D-07) : les unités officielles sont **déduites** des noms de colonnes (`_t_ha`, `_mm`, `_ha`, `_c`, `_pct`, `_kg_ha`, `_j`), et les domaines des distributions observées et de la littérature agronomique. Ces choix sont des hypothèses documentées.

## 2. Schéma réel

### 2.1 Parcelles × campagnes (24 colonnes)

| Colonne | Type attendu | Unité (déduite) | Domaine retenu | Vides (après dédoublonnage) | Anomalies observées dans le brut |
|---|---|---|---|---|---|
| id_obs | texte, unique | — | `OBSnnnnn` | 0 | 30 doublons exacts |
| parcelle_id | texte | — | `PARnnnn`, 500 valeurs | 0 | — |
| cooperative | texte | — | `COOP-XXX-nn`, 59 valeurs | 0 | — |
| region | catégorie | — | 4 régions | 0 | 15 libellés mal saisis, dont **10 désignant une mauvaise région** |
| departement | catégorie | — | 12 départements | 0 | aucune |
| latitude | réel | degrés | ~13,5 à 15,0 (zone d'étude) | 0 | 12 inversions lat/lon |
| longitude | réel | degrés | ~−16,7 à −14,6 | 0 | 12 inversions |
| annee | entier | — | 2022 à 2025 | 0 | 8 années impossibles (2032 × 5, 1925 × 3) |
| culture | catégorie | — | Arachide, Mil, Maïs, Sorgho, Niébé | 0 | 60 libellés non standard (14 variantes) |
| variete | catégorie | — | 13 variétés, chacune liée à une culture | 35 | 10 variétés incompatibles avec la culture |
| surface_ha | réel | ha | 0,1 à 20 | 0 | 20 valeurs en m² (9 100 à 43 700) |
| type_sol | catégorie | — | 4 types | 30 | — |
| pH_sol | réel | — | 3 à 9 | 40 | 14 hors domaine (−1 × 6, 0 × 3, 14,5 × 3, 65 × 2) |
| matiere_organique_pct | réel | % | 0 à 5 | 45 | — |
| date_semis | date | — | juin à août de l'année | 20 | 44 au format JJ/MM/AAAA |
| pluie_cumul_mm | réel | mm (saison) | > 0 et ≤ 2 000 | 0 | 25 valeurs en cm ; 10 hors domaine (−50 × 4, 0 × 3, 9 999 × 3) |
| nb_jours_pluie | entier | j (saison) | 0 à 120 | 0 | — (13 à 76) |
| pause_pluvio_max_j | entier | j (saison) | 0 à 100 | 0 | — (0 à 45) |
| temp_max_moy_c | réel | °C (saison) | 25 à 45 | 0 | 15 valeurs en °F (88,3 à 96,8) |
| engrais_kg_ha | réel | kg/ha | ≥ 0 | 50 | — (282 zéros, plausibles) |
| semence_certifiee | Oui/Non | — | Oui, Non | 0 | 25 variantes (oui, OUI, N, non, 0, 1) |
| irrigation | Oui/Non | — | Oui, Non | 0 | — |
| appui_technique | Oui/Non | — | Oui, Non | 0 | — |
| rendement_t_ha (**cible**) | réel | t/ha | 0 à 10 | 25 | 30 en kg/ha (514 à 3 150) ; 7 négatifs ; 1 égal à 0 |

Remarques :

- **Les 4 variables climatiques sont des agrégats de saison** (une valeur par campagne). C'est la cause de la décision bloquante D-01.
- Les vides sont des cellules réellement vides. Il n'existe pas de code « manquant » de type −999, sauf le NDVI −9 999.

### 2.2 Séries NDVI (7 colonnes)

| Colonne | Type | Domaine | Vides | Anomalies |
|---|---|---|---|---|
| parcelle_id | texte | 500 valeurs | 0 | — |
| annee | entier | 2022–2025 | 0 | — (aucune année aberrante) |
| decade | entier | 1 à 12 | 0 | — (exactement 1 500 par décade) |
| date | date ISO | — | 0 | — (pas de 10 jours exact dans 100 % des cas) |
| ndvi | réel | [−1 ; 1] | 2 593 | 30 hors domaine (1,8 × 11 ; 2,0 × 11 ; −9 999 × 8) ; **10 valeurs = −0,5** (D-21) |
| evi | réel | [−1 ; 1] | 2 593 (mêmes lignes que NDVI) | — |
| couverture_nuageuse_pct | entier | 0 à 100 | 0 | — |

## 3. Structure, clés et distributions

- **Doublons** : 30 lignes dupliquées à l'identique (60 lignes concernées, 30 `id_obs`). Après suppression : **1 500 observations** et 1 500 `id_obs` uniques ✔ (US05).
- **Parcelles** : 500 ; **exactement 3 campagnes par parcelle** sur 4 années possibles. Les combinaisons d'années sont équilibrées (113 à 128 parcelles par combinaison).
- **Attributs constants par parcelle** (vérifiés après correction) : département, coopérative, type de sol, pH, matière organique, coordonnées et surface ont **une seule valeur par parcelle** (0 conflit). La culture change : 471 parcelles ont 2 ou 3 cultures, 29 n'en ont qu'une (rotation).
- **Coopératives** : 59 (5 par département, sauf Kaolack qui en a 4 : COOP-KAO-04 absente) ; le CdC en annonce 48 (D-37). Chaque coopérative appartient à un seul département.
- **Départements** : 12, de 26 parcelles (Kaolack) à 56 (Guinguinéo, Nioro du Rip).
- **Clé `parcelle_id + annee`** : avant correction, 1 492 clés communes et 8 orphelines de chaque côté. Les 8 orphelines sont exactement les 8 années impossibles, et l'année de `date_semis` coïncide avec l'année NDVI correspondante dans les 8 cas. Après correction : **1 500 clés communes, 0 orpheline** ✔.
- **Relation date NDVI ↔ semis** : la date de la décade 1 vaut `date_semis + 1 jour` dans **100 %** des 1 480 cas où la date de semis est connue. Les décades suivantes sont espacées de 10 jours exactement. La décade 7 tombe donc à semis + 61 jours et la décade 12 à semis + 111 jours. Les 20 dates de semis manquantes sont **reconstructibles exactement** (D-24).

Répartition année × culture (après nettoyage existant) :

| Année | Arachide | Maïs | Mil | Niébé | Sorgho | Total | Cible exploitable |
|---|---|---|---|---|---|---|---|
| 2022 | 137 | 48 | 93 | 42 | 50 | 370 | 362 |
| 2023 | 158 | 49 | 92 | 41 | 46 | 386 | 378 |
| 2024 | 142 | 51 | 88 | 37 | 49 | 367 | 361 |
| 2025 | 145 | 54 | 96 | 42 | 40 | 377 | 367 |
| **Total** | 582 | 202 | 369 | 162 | 185 | 1 500 | 1 468 |

Rendement (t/ha) par culture, sur les valeurs exploitables : Arachide 1,10 (écart-type 0,31) ; Maïs 2,09 (0,66) ; Mil 0,89 (0,26) ; Niébé 0,68 (0,16) ; Sorgho 1,07 (0,29). Les écarts de niveau entre cultures justifient une **erreur relative** pour comparer les cultures (MET-02).

**La campagne 2023 est bien sèche dans les données** : pluie moyenne 547 mm (contre 603 à 680 mm les autres années), pause pluviométrique maximale moyenne 11,3 j (contre 5,0 à 5,5 j), rendement moyen 0,98 t/ha (contre 1,12 à 1,28 t/ha). Ce constat descriptif justifie le test séparé VAL-02 ; ce n'est pas un résultat de modèle.

Corrélations de Spearman avec le rendement (descriptives, non causales) : engrais +0,34 ; pause pluviométrique −0,19 ; pluie +0,18 ; nombre de jours de pluie +0,16 ; les autres sont inférieures à 0,06 en valeur absolue.

Recouvrement des parcelles entre années : les 377 parcelles de 2025 ont **toutes** au moins 2 campagnes en 2022–2024, et les 386 parcelles de 2023 apparaissent toutes en 2022 ou 2024. Conséquence directe sur le protocole de validation (D-03).

## 4. NDVI : lacunes nuageuses et implications

- **Les lacunes coïncident exactement avec les nuages** : NDVI vide ⇔ couverture nuageuse ≥ 55 %. Parmi les valeurs vides, la couverture va de 55 à 99 % ; parmi les valeurs présentes, de 0 à 29 %. Il n'y a donc **pas de valeur dégradée cachée** sous les nuages. Les « valeurs masquées » sont les 2 593 cellules vides, auxquelles s'ajoutent les 30 hors domaine invalidées et les 10 valeurs à −0,5 (D-21).
- Lacunes par série : 230 séries complètes ; 1 à 6 décades vides pour les autres. La plus longue lacune consécutive est de 1 décade (951 séries), 2 (254), 3 (53), 4 (8) ou 5 (4).
- Lacunes par décade : 109 à 144 en décades 1–3 et 9–12, mais **327 à 371 en décades 4–8**, au cœur de l'hivernage.
- **Bords de série** : 134 séries ont la décade 1 vide et 144 la décade 12 vide. L'interpolation doit donc extrapoler aux bords (choix à justifier dans US07).
- **Date partielle (d1–7)** : 400 séries sont complètes sur d1–7 ; **330 séries ont la décade 7 vide**. À la date de prévision, la dernière valeur observée manque alors et doit être extrapolée de façon causale (depuis la décade 6 au plus tard).
- **Pic** : sur les valeurs brutes valides, le maximum tombe en décade 7 pour 1 127 séries, en décade 8 pour 257, en décade 6 pour 91, en décade 9 pour 20 et en décade 5 pour 5. **À d7, le « pic » mesuré est donc souvent tronqué** (D-41).

## 5. Inventaire des anomalies (décompte indépendant)

Comptes établis après dédoublonnage. Ils sont rapprochés des « environ 610 anomalies » annoncées (§6).

| # | Famille (§6.3) | Anomalie | Nb | Règle existante | Traitement existant | Vérification de l'audit |
|---|---|---|---|---|---|---|
| 1 | Doublons | lignes identiques | 30 | R01 | suppression | ✔ 1 500 lignes |
| 2 | Formats | libellés de culture | 60 | R02 | table de correspondance | ✔ |
| 3 | Formats | libellés de région | 15 | R03 | table de correspondance | ✘ **10 régions restent fausses** (D-20) |
| 4 | Formats | variantes Oui/Non | 25 | R04 | table de correspondance | ✔ |
| 5 | Formats | dates JJ/MM/AAAA | 44 | R05 | conversion | ✔ |
| 6 | Manquants | date_semis vide | 20 | — | laissée vide | à traiter : reconstruction exacte depuis le NDVI (D-24) |
| 7 | Hors domaine | année impossible | 8 | R06 | année de date_semis | ✔ (confirmée par la clé NDVI) |
| 8 | Unités | rendement en kg/ha | 30 | R07a | ÷ 1 000 | ✔ (seuil 10 t/ha dans un trou de distribution : max plausible 4,97, min en kg 514) |
| 9 | Hors domaine | rendement négatif | 7 | R08a | → manquant | ✔ |
| 10 | Manquants | rendement vide | 25 | R12 (indicateur) | exclu de l'apprentissage | ✔ (aucune imputation de la cible) |
| 11 | Unités | surface en m² | 20 | R07b | ÷ 10 000 | ✔ (valeurs ensuite identiques aux autres campagnes de la parcelle) |
| 12 | Unités | température en °F | 15 | R07c | (F − 32) / 1,8 | ✔ |
| 13 | Unités | pluie en cm | 25 | R07d | × 10 | ✔ (32,5 à 91,8 cm → 325 à 918 mm) |
| 14 | Hors domaine | pluie −50, 0, 9 999 | 10 | R08b | → manquant | ✔ (10 manquants résiduels, non récupérables : la pluie varie selon la campagne) |
| 15 | Hors domaine | pH −1, 0, 14,5, 65 | 14 | R08c + R11 | → manquant puis récupéré | ✔ |
| 16 | Manquants | pH vide | 40 | R11 | autre campagne | ✔ 0 résiduel |
| 17 | Manquants | matière organique vide | 45 | R11 | autre campagne | ✔ 0 résiduel |
| 18 | Manquants | type de sol vide | 30 | R11 | autre campagne | ✔ 0 résiduel |
| 19 | Incohérences | lat/lon inversées | 12 | R09 | échange | ✔ (coordonnées ensuite identiques aux autres campagnes) |
| 20 | Incohérences | variété d'une autre culture | 10 | R10 | → manquant | ✔ (7 « Souna 3 » sur arachide, 3 sur niébé) |
| 21 | Manquants | variété vide | 35 | — | laissée vide | à documenter (catégorie « Inconnue », D-24) |
| 22 | Manquants | engrais vide | 50 | — | laissé vide | à documenter (imputation dans le pipeline, D-24) |
| 23 | Hors domaine | NDVI 1,8 / 2,0 / −9 999 | 30 | N01 | → manquant puis comblé | ✔ |
| 24 | Hors domaine (plausibilité) | NDVI = −0,5 | 10 | — | **non traité** | ✘ à traiter (D-21) |
| | | **Sous-total (hors lacunes nuageuses)** | **610** | | | |
| 25 | Point à vérifier | rendement = 0 | 1 | — | conservé | à signaler (D-22) ; 611 avec cette ligne |
| 26 | Manquants | NDVI masqué par les nuages | 2 593 | N02/N03 | interpolation + Savitzky-Golay | ✔ séries complètes ; comparaison de méthodes manquante (US07) |

**Conclusion** : le décompte indépendant donne **610 anomalies** hors lacunes nuageuses, conformément aux « environ 610 » annoncées. La correspondance exacte suggère que les 10 NDVI à −0,5 sont des anomalies volontaires et que le rendement nul pourrait être une valeur réelle. C'est un indice, pas une preuve.

## 6. Revue du pipeline existant (`src/agroprevision/cleaning.py`)

État vérifié : 26 tests `pytest` verts ; couverture de 92 % sur `cleaning.py` et de **0 % sur `schemas.py`** ; une relance du nettoyage reproduit **à l'octet près** les fichiers de `data/clean/`.

| Constat | Exigence touchée | Gravité | Correction proposée (US) |
|---|---|---|---|
| Région conservée même si elle contredit le département (10 lignes) | EF-02, OS1 | important | Région déduite du département avec une table de référence et un test (US05) |
| NDVI = −0,5 non invalidés ; ils tirent la série lissée jusqu'à −0,27 | EF-04 | important | Règle de plausibilité + test (US07) |
| date_semis vide (20) non reconstruite | EF-02, US06 | moyen | Date NDVI d1 − 1 jour, avec contrôle d'égalité sur les dates connues (US06) |
| Aucune comparaison de deux méthodes de comblement | US07 | moyen | Masquage de valeurs connues, puis erreur de reconstruction : interpolation linéaire, PCHIP et Savitzky-Golay (US07) |
| R11 prend la première valeur non vide sans vérifier les conflits | EF-03 | faible (0 conflit dans les données) | Lever une alerte en cas de valeurs divergentes + test (US06) |
| Schéma brut sans contrôle de domaine ; schéma propre jamais exécuté par les tests | EF-01, TST-01 | moyen | Tests des schémas Pandera (US08) |
| Rapport en CSV/MD avec 1 exemple avant/après ; pas de HTML ; pas de statistiques avant/après | EF-05, L2 | moyen | Rapport HTML : comptes, exemples et distributions avant/après par règle (US08) |
| EVI vide (2 593) non comblé | — (non exigé) | faible | Comblé de la même façon si l'EVI est utilisé comme variable ; sinon documenté |
| Nom du fichier NDVI codé en dur (`_1`) | D-08 | faible | Nom configurable, les deux noms acceptés |
| Extrapolation aux bords par la valeur la plus proche (constante) | EF-04 | à justifier | Comparée dans US07 |
| Imputation d'engrais et de variété volontairement repoussée au pipeline de modèle | US06 | choix correct contre la fuite | À documenter explicitement dans L2 (critère US06) |
| `sys.path.insert` dans les scripts et les tests | ENF-12 | faible | Paquet installable (`pyproject.toml`, `pip install -e .`) |
| `requirements.txt` en `>=` | REP-02 | moyen | Versions épinglées (D-18) |

## 7. Fusion des deux jeux

- Clé : `parcelle_id + annee`, **après** la correction des années (R06). Relation 1:12 (une observation pour 12 décades).
- Contrôles à automatiser : 1 500 clés communes ; 0 orpheline ; 12 décades par clé ; date d1 = date_semis + 1 jour.
- La fusion se fait sur des **variables NDVI dérivées** (pic, date du pic, aire sous la courbe, pente, NDVI d7…) calculées séparément pour la version d1–7 (sur la série tronquée **avant** comblement) et pour la version complète. Le code existant prévoit déjà ce cas (`ajouter_series_reconstruites(..., jusqu_a_decade=7)`, avec un test d'absence de fuite).

## 8. Contrôles et tests à ajouter (sprint 1)

1. Région = f(département) : test sur les 10 cas réels et sur un cas synthétique.
2. NDVI implausible (< 0 avec EVI > 0 et nuage < 55 %) → manquant : test.
3. date_semis reconstruite depuis le NDVI : test, y compris le refus si la règle « d1 = semis + 1 » est contredite.
4. Détection de conflit sur les attributs constants : test.
5. Schémas Pandera brut et propre exécutés dans les tests ; un test qui casse volontairement chaque domaine.
6. Test d'intégration sur les vrais fichiers : comptes attendus par règle (tableau du §5).
7. Comparaison des méthodes de comblement NDVI sur trous simulés (graine fixée) : test de forme du résultat.
8. Rapport HTML : test de présence d'une section par règle.

## 9. Données synthétiques

Les tests unitaires existants construisent de petites tables **synthétiques** (`ligne()`, `serie()` dans `tests/test_cleaning.py`). Elles ne sont utilisées que pour tester le logiciel. Elles ne sont jamais écrites dans `data/` et ne sont jamais présentées comme des observations. Cette règle sera conservée et rappelée dans le README. Toutes les données « réelles » du projet sont elles-mêmes **fictives** au sens du CdC (§6, fiche d'identification).

## 10. Suivi des corrections (25 octobre 2026)

Constats du §6 traités dans `src/agroprevision/cleaning.py`. Preuves : `tests/test_cleaning.py` (un test par règle) et `tests/test_integration_nettoyage.py` (comptes par règle sur les vrais fichiers = tableau du §5). Les 63 tests passent dans l'image Python 3.12 de référence.

| Constat initial (§6) | Règle | Résultat vérifié sur les fichiers réels |
|---|---|---|
| 10 régions contredisent le département | R03b (D-20) | 10 lignes corrigées ; 0 parcelle avec 2 régions ; contrôle Pandera `region_coherente_avec_departement` |
| 10 NDVI = −0,5 | N01b (D-21) | 10 valeurs invalidées puis comblées ; 0 NDVI négatif ; minimum du lissage −0,27 → 0,046 |
| 20 dates de semis vides | R05b (D-24) | 20 dates reconstruites ; relation vérifiée au préalable sur les 1 480 dates connues (sinon refus) ; indicateur `date_semis_reconstruite` |
| R11 sans détection de conflit | R11c | 0 conflit dans les données ; test sur cas synthétique |
| Rendement = 0 non signalé | R12b (D-22) | 1 ligne, conservée, indicateur `rendement_suspect` |
| Engrais et variété manquants non documentés | R13 (D-24) | indicateurs `engrais_kg_ha_manquant` (50) et `variete_manquant` (45) ; imputation renvoyée au pipeline de modèle |
| Schéma propre jamais testé | — | `schemas.py` couvert à 100 % ; tests d'échec volontaire par anomalie |
| Rapport sans HTML ni avant/après | — | `data/clean/rapport_qualite.html` (règles, manquants et plages avant/après, choix d'imputation) |
| Nom du fichier NDVI codé en dur | D-08 | les deux noms acceptés, erreur explicite si aucun ou les deux sont présents |
| Sorties dépendantes de la plateforme | — | séries reconstruites arrondies à 6 décimales et fins de ligne fixées : sorties **identiques à l'octet près** entre Windows (Py 3.14) et le conteneur (Py 3.12) |

**Encore à faire** : comparer au moins deux méthodes de comblement NDVI (US07, critère « deux méthodes comparées et choix justifié ») ; EVI non comblé (non exigé). La table de référence département → région repose sur le découpage administratif du Sénégal ; sans dictionnaire de données (D-07), c'est une connaissance externe documentée.

Le manifeste des partitions préenregistré (D-03) reste **identique** après ces corrections, car les colonnes qu'il utilise ne changent pas. L'empreinte des données propres consignée le 24/10 a changé ; c'est attendu, et le manifeste est la preuve qui fait foi.
