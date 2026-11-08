# Revue des libellés de l'interface (ENF-14, consigne 24)

> Rédigée le 04/11/2026 à partir du code (`dashboard/`, `src/agroprevision/interface/libelles.py` et `assistant.py`). Elle liste **tous** les libellés affichés par l'interface. Les tests vérifient qu'aucune colonne de tableau ne porte un nom brut (`tests/test_interface.py::test_aucun_nom_brut_dans_les_libelles`, `tests/test_pages_donnees.py::sans_nom_brut`). Les valeurs elles-mêmes (identifiant de parcelle, nom de culture, nom de coopérative) sont affichées telles qu'elles sont dans les données.

## Colonnes des tableaux

| Écran | Libellé affiché | Nom brut évité |
|---|---|---|
| Parcelles | Parcelle | `parcelle_id` |
| Parcelles | Culture | `culture` |
| Parcelles | Surface (ha) | `surface_ha` |
| Parcelles | Rendement prévu (t/ha) | `q50` |
| Parcelles | Intervalle probable (t/ha), « de 0,80 à 1,60 » | `q10`, `q90` |
| Parcelles | Décades NDVI observées | `decades_observees` |
| Parcelles | Remarque, « Pas de prévision : … » | `raison` |
| Courbe NDVI | Décade | `decade` |
| Courbe NDVI | NDVI de la parcelle | `ndvi` |
| Courbe NDVI | NDVI moyen de la culture | `ndvi_moyen`, `moyenne_culture` |
| Performance | Modèle | `modele` |
| Performance | Protocole | `protocole` |
| Performance | Culture (« Toutes les cultures ») | `culture` (`toutes`) |
| Performance | Observations testées | `n_test` |
| Performance | Erreur quadratique moyenne, RMSE (t/ha) | `rmse` |
| Performance | RMSE moyen des plis (t/ha) | `rmse_moy_plis` |
| Performance | Erreur absolue moyenne, MAE (t/ha) | `mae` |
| Performance | Part de variance expliquée (R²) | `r2` |
| Performance | Couverture de l'intervalle à 80 % | `couverture_80` |
| Performance | Largeur moyenne de l'intervalle (t/ha) | `largeur_80` |
| Performance | Origine de la valeur | `source` |

## Noms de modèles et de protocoles

| Libellé affiché | Nom brut évité |
|---|---|
| Référence : moyenne par culture | `reference_culture` |
| Référence : moyenne par département et culture | `reference_departement_culture` |
| Régression Ridge | `ridge` |
| LightGBM (quantiles) | `lightgbm_quantile` |
| GRU (réseau récurrent) | `gru` |
| S : départements jamais vus | `S` |
| D : année sèche (test rétrospectif) | `D` |
| R : découpage aléatoire (optimiste) | `R` |
| ST : départements et année jamais vus | `ST` |
| technicien, responsable de coopérative, producteur, data scientist, administrateur | `technicien`, `responsable_cooperative`, `producteur`, `data_scientist`, `administrateur` |

## Titres, champs, boutons

| Écran | Libellés |
|---|---|
| Connexion (sans session) | « AgroPrévision » ; « Prévision des rendements et assistant agronomique. » ; « Identifiant » ; « Mot de passe » ; « Se connecter » |
| Accueil (avec session) | « AgroPrévision » ; « Bienvenue, <identifiant> » ; « Rôle : <rôle en français>. » ; liste des pages ; phrase sur l'origine des chiffres ; « État du service » ; « Service de prévision disponible, modèle : <version>. » ; « Se déconnecter » ; mention de 2025 ci-dessous |
| Assistant | « Assistant agronomique » ; « Forcer le mode de secours (répétition : rien n'est envoyé à Google) » ; « Votre question » ; « Sources : » ; « Aucune source documentaire pour cette réponse. » ; compteur « Appels réels à Google cette session : … Places libres du limiteur dans la minute : … Quota gratuit lu chez Google : 20 requêtes par jour et par modèle. » |
| Parcelles | « Parcelles : rendement prévu » ; « Coopérative » ; « Campagne » ; « Date de la prévision » ; « Culture » ; « Trier par » (« Rendement prévu, du plus haut au plus bas », « …du plus bas au plus haut », « Parcelle ») |
| Courbe NDVI | « Courbe NDVI » ; « Campagne » ; « Coopérative » ; « Parcelle » ; « Date (la courbe s'arrête à cette date) » ; axes « Décade de la campagne », « NDVI (indice de végétation) » ; légende « Courbe » ; titre du graphique « NDVI de la parcelle <parcelle> comparé à la moyenne de sa culture, campagne <campagne> » ; parcelle : vert foncé, trait plein, ronds ; moyenne : gris, tirets, carrés |
| Performance | « Performance des modèles » ; « Protocoles » ; « Culture » ; phrase sur la source ; mention de 2025 ci-dessous ; « Une erreur plus petite est meilleure ; la couverture visée de l'intervalle est 80 %. » |
| Toutes | « Réessayer » ; sans session : « Connectez-vous d'abord » et le lien « Aller à l'écran de connexion » |
| Accueil, Performance | mention de 2025 : « La campagne 2025 n'est pas proposée par l'interface ; elle a été évaluée une seule fois, hors interface (voir le rapport). » |

## Messages d'état (texte explicite, jamais la seule couleur)

| Situation | Message |
|---|---|
| API arrêtée | « L'API de prévision ne répond pas. Relancez le service de l'API, puis recommencez. » (texte changé le 07/11/2026, consigne 35 : l'écran de connexion n'a pas de bouton « Réessayer ») |
| 401 | « Votre session a expiré ou vos identifiants sont incorrects. Reconnectez-vous. » ; connexion : « Identifiant ou mot de passe incorrect. » |
| 403 | « Accès refusé : ces données sont hors de votre périmètre. » |
| 404 | « Élément introuvable pour cette campagne. » |
| 422 | « Demande impossible : <motif de l'API> » ou « Demande invalide : vérifiez la date (AAAA-MM-JJ) et les filtres. » |
| 503 | « Le service de prévision n'est pas prêt (modèle ou fichier de résultats absent). Prévenez l'administrateur. » |
| Mode de secours | « Mode de secours : le service de génération est momentanément indisponible. » (D-75) |
| Répétition | « Mode de secours FORCÉ pour la répétition (choix de l'utilisateur, pas une panne) : aucune requête n'est envoyée à Google. » (consigne 29) |
| Cache | « Réponse mémorisée : réponse d'origine du JJ/MM/AAAA à HH:MM UTC (aucun nouvel appel au service de génération). » |
| Relais | « Réponse d'un modèle de relais (<modèle>), non évalué sur les 20 questions de référence. » |
| Refus (4 cas) | « Refus volontaire, pas une panne : … » (donnée personnelle, aucun passage assez proche, documents sans la réponse, réponse écartée) |
| Recherche inachevée | « Réponse incomplète, pas une panne : l'assistant n'a pas pu terminer sa recherche. » |
| Gabarit | « Chiffre calculé par le modèle de prévision (gabarit), pas par le modèle de langue : intervalle probable de … à … t/ha (80 %). » |
| Pannes | « Panne : le service de génération a refusé la requête (configuration : clé, modèle ou format). … » ; « Panne : le service de génération a échoué. … » |
| Sans clé | « Mode minimal : aucun service de génération n'est configuré ; voici les passages les plus proches, sans rédaction. » |

## Restes connus

- Les **valeurs** des identifiants de parcelle (`PAR0223`) et de coopérative (`COOP-KAO-02`) sont affichées telles quelles : ce sont des données, pas des libellés (question posée à Saliou pour le rapport).
- Les noms de culture viennent des données (« Mil », « Niébé »…), déjà en français.
- Les textes des réponses de l'assistant sont produits par le modèle de langue ou par le gabarit ; ils ne font pas partie de cette revue.
