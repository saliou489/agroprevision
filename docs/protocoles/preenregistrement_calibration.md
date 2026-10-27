# Préenregistrement de la calibration conforme (US17, AGRO-31)

> Rédigé le 27/10/2026 (consigne 08, étape D), **avant tout code de calibration**. Son empreinte SHA-256 est consignée dans `docs/protocoles/addendum_empreintes.md`. Ce protocole ne se rouvre pas après coup ; un point non tranché est listé à la fin, avec l'option prudente appliquée en attendant.
> 2025 (protocole T) n'est jamais utilisé ici. Le manifeste `partitions.csv` (`a01ff80a…2058`) n'est pas modifié.

## 1. Méthode : CQR (régression quantile conforme)

- Modèles concernés : ceux qui produisent q10 et q90, c'est-à-dire **LightGBM quantile** (US14) et le **GRU** (US15, protocoles S et D). Ridge et les références ne produisent pas de quantiles et ne sont pas calibrés.
- Pour chaque observation de calibration *i* : **score** sᵢ = max(q10ᵢ − yᵢ, yᵢ − q90ᵢ). Il est positif si yᵢ sort de l'intervalle, négatif s'il est à l'intérieur.
- Niveau 80 % : la correction **Q** est le quantile empirique d'ordre ⌈(n + 1) · 0,8⌉ / n des n scores, c'est-à-dire la ⌈(n + 1) · 0,8⌉-ième plus petite valeur. Si ⌈(n + 1) · 0,8⌉ > n, Q = +∞ (intervalle non borné, signalé). Ce cas n'arrive pas avec les effectifs prévus, qui comptent plusieurs centaines de lignes.
- **Intervalle final** = [q10 − Q ; q90 + Q], puis **bornage à 0** des deux bornes. Si Q < 0 au point que la borne basse dépasse la borne haute, l'intervalle est ramené à leur point milieu (non-croisement).
- La prévision centrale q50 n'est pas modifiée par la calibration.
- Une seule correction Q par pli évalué (calibration marginale), et non une par culture (voir la question 2).

## 2. Données de calibration

- Pour **chaque pli évalué** d'un protocole P (S, R, ST ou D), avec son apprentissage `app` et son test `test` :
  1. les plis internes sont ceux de `plis_de_reglage(manifeste, P, app)`, c'est-à-dire `ensembles_de_reglage` restreints à `app`, **sans 2023 si P = D**, comme pour le réglage (D-44) ;
  2. pour chaque pli interne *j* (apprentissage interne Aⱼ, validation interne Vⱼ), le modèle quantile est **réajusté sur Aⱼ seul**, avec les hyperparamètres retenus pour le pli évalué, puis il prédit q10 et q90 sur Vⱼ ;
  3. les Vⱼ sont disjoints (plis départementaux pour S, ST et D ; plis aléatoires pour R), et leur union forme l'**ensemble de calibration** : chaque ligne y a une seule prédiction hors pli interne ;
  4. Q est calculé sur ces scores, puis appliqué aux q10 et q90 du modèle ajusté sur tout `app` et appliqués à `test`.
- **Jamais** le test évalué, **jamais** 2025. Pour D, 2023 est exclue de la calibration comme du réglage.
- Graine, imputation de l'engrais par culture, préparation et bornage : identiques à US14 et US15, et appris sur la partie d'apprentissage concernée seulement.

## 3. Rapport attendu (US17)

- Pour chaque protocole (S, R, ST, D) et chaque modèle calibré : **couverture réalisée** de l'intervalle calibré et **largeur moyenne**, moyenne ± écart-type des plis, **par protocole et par culture**.
- En regard : la **couverture brute** d'US14 (et d'US15 pour le GRU) sur les mêmes lignes.
- La cible de 80 % (76 à 84 %) **ne se règle pas sur le test** : l'écart est rapporté tel quel, sans ajustement après coup.
- Journalisation MLflow : un run par (modèle, configuration, protocole), tag `story = US17`, avec Q par pli en artefact.

## 4. Points non tranchés (option prudente appliquée en attendant)

1. **Biais de sélection** : les hyperparamètres du pli évalué sont choisis sur les mêmes plis internes que ceux qui servent à la calibration. Les scores de calibration peuvent donc être légèrement optimistes, avec des intervalles un peu trop étroits. Option prudente appliquée : **aucune**, on le **signale dans le rapport US17** et on mesure l'effet sur la couverture réalisée. Une calibration réservée, sur un sous-ensemble jamais utilisé pour le réglage, coûterait des données et un découpage supplémentaire non préenregistré.
2. **Calibration marginale ou par culture** : une correction Q par culture (calibration « Mondrian ») viserait 80 % dans chaque culture, mais avec 100 à 300 scores seulement par culture. Option prudente appliquée : **marginale** (une seule Q), avec la couverture rapportée par culture pour montrer les écarts.
