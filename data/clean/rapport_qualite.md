# Rapport de qualité des données

| regle | colonne | description | lignes_touchees | exemple_avant | exemple_apres |
|---|---|---|---|---|---|
| R01 | (ligne) | Suppression des lignes dupliquées à l'identique | 30 | OBS01232 | OBS01232 |
| R02 | culture | Libellés de culture ramenés à 5 valeurs | 60 | ARACHIDE | Arachide |
| R03 | region | Libellés de région ramenés à 4 valeurs | 15 | kaolack | Kaolack |
| R04 | semence_certifiee | Variantes Oui/Non ramenées à Oui ou Non | 25 | non | Non |
| R04 | irrigation | Variantes Oui/Non ramenées à Oui ou Non | 0 |  |  |
| R04 | appui_technique | Variantes Oui/Non ramenées à Oui ou Non | 0 |  |  |
| R05 | date_semis | Dates JJ/MM/AAAA converties en vraies dates | 44 | 29/06/2022 | 2022-06-29 |
| R06 | annee | Année aberrante remplacée par l'année de date_semis | 8 | 2032 | 2022 |
| R07a | rendement_t_ha | kg/ha -> t/ha (÷1000) | 30 | 1458.0 | 1.458 |
| R07b | surface_ha | m² -> ha (÷10000) | 20 | 18400.0 | 1.84 |
| R07c | temp_max_moy_c | °F -> °C ((F-32)/1,8) | 15 | 91.0 | 32.8 |
| R07d | pluie_cumul_mm | cm -> mm (×10) | 25 | 60.2 | 602.0 |
| R08a | rendement_t_ha | Rendement négatif -> manquant | 7 | -0.5 | nan |
| R08b | pluie_cumul_mm | Pluie nulle, négative ou > 2000 mm -> manquant | 10 | -50.0 | nan |
| R08c | pH_sol | pH hors [3 ; 9] -> manquant | 14 | 14.5 | nan |
| R09 | latitude/longitude | Coordonnées inversées échangées | 12 | -15.97551 | 14.36677 |
| R10 | variete | Variété d'une autre culture -> manquant (la culture est conservée) | 10 | Souna 3 | nan |
| R11 | type_sol | Manquant récupéré depuis une autre campagne de la parcelle | 30 | nan | Dior (sableux) |
| R11 | pH_sol | Manquant récupéré depuis une autre campagne de la parcelle | 54 | nan | 6.7 |
| R11 | matiere_organique_pct | Manquant récupéré depuis une autre campagne de la parcelle | 45 | nan | 0.47 |
| R12 | rendement_exploitable | Indicateur : False si le rendement est manquant (exclue de l'entraînement) | 32 | nan | False |
| N01 | ndvi | ndvi hors [-1 ; 1] (dont -9999) -> manquant | 30 | -9999.0 | nan |
| N01 | evi | evi hors [-1 ; 1] (dont -9999) -> manquant | 0 |  |  |
| N02 | ndvi_masque | Indicateur : valeur absente ou invalide avant comblement | 2623 | nan | True |
| N03 | ndvi_interp | Trous comblés par interpolation linéaire, lissage Savitzky-Golay (fenêtre 5, ordre 2) | 2623 | nan | 0.32 |
