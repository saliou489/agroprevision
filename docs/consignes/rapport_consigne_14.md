# Rapport d'exécution — consigne 14 (producteur, explication plus rapide, lot A, Scrum, ingestion RAG, fiche T)

> Exécuté le 29/10/2026 sur la branche locale `AGRO-33-US23-rag`, créée depuis `AGRO-35-US21-api` (96ae950).
> - Contrôle Docker complet vert avant **chaque** commit, et un seul contrôle rouge : mypy, au premier essai du commit afacc45. **Ce commit n'a pas eu lieu** ; il a été refait après correction.
> - Manifeste IDENTIQUE (`a01ff80a…2058`). **2025 ni lue ni servie.** `evaluer_T_unique.py` **jamais lancé**.
> - **Aucun push, aucune PR.**
> - Docker Desktop était arrêté au début : je l'ai relancé, il était prêt en 20 s.

## Écarts à la consigne (signalés)

1. **Clé Jira et branche.** `docs/jira_correspondance.md` donne bien AGRO-36 = US22, mais **US22 est le tableau de bord**. L'ingestion et l'index du RAG relèvent de **US23 = AGRO-33** (`docs/plan_de_developpement.md`, ligne 171). J'ai donc appliqué la clé du travail réel :
   - branche `AGRO-33-US23-rag` ;
   - commits du RAG en `AGRO-33 US23` ;
   - décisions en `AGRO-35 US21`, car elles portent surtout sur l'API ;
   - lot A, Scrum et matrice en `AGRO-43 US30`, comme demandé.
2. **Prémisse de l'étape B2.** La consigne supposait une passe par permutation. Le code évaluait déjà les 100 permutations d'une parcelle **en un seul appel** au modèle. Le coût venait d'ailleurs ; voir B2.
3. **S05** : la consigne le donnait `a_verifier`, mais D-61 (« gardé comme référence sur les variétés de maïs ») le fait **admettre**, avec son thème corrigé. Il est donc indexé.

## A — Décisions D-59 à D-63 (eb00e1b)

- **D-59** : producteur limité à ses parcelles ; le périmètre vient du compte, jamais de la requête.
- **D-60** : explication par défaut, accélérée sans changer la méthode.
- **D-61** : S05 et licences « non trouvées » ; question posée par écrit à l'enseignant.
- **D-62** : 2025 servie en rétrospective après l'état `termine` (non implémenté : T n'est pas évalué).
- **D-63** : Scrum adapté aux dates réelles ; SCR-01 à confirmer par écrit.

## B — API : producteur et vitesse de l'explication

**B1. Producteur (b816e1f).**
- `ROLES_PREVISION` et `Compte.voit_parcelle` : le producteur est autorisé sur `GET /previsions` pour ses seules parcelles.
- Une autre parcelle, même de sa coopérative, ou une parcelle inexistante donne le **même** 403, vérifié **avant** la recherche : aucun indice d'existence.
- Il reçoit toujours 403 sur la liste par coopérative.
- **Affectations fictives** : `PAR0223` et `PAR0239`, de COOP-KAO-02, dans `tests/graines/comptes_test.json` et dans `scripts/creer_comptes_demo.py`. Le script n'est **pas lancé**.
- **Tests** :
  - matrice rôle × point d'accès mise à jour ;
  - `test_producteur_limite_a_ses_parcelles` : autre parcelle et parcelle inexistante en 403 ; paramètre `parcelles=` en 422 ; jeton valide « gonflé » d'une liste de parcelles en 403 ; même jeton présenté à une API dont les comptes ne donnent aucune parcelle au producteur en 403, ce qui prouve que le périmètre est relu dans les comptes.

**B2. Explication du GRU (f9136fd).**
- **Mesure du coût réel** (paquet principal, 30 parcelles) :

  | Étape | Temps |
  |---|---|
  | Construction des 2 900 lignes hybrides | 46,9 ms |
  | Préparation sklearn | 40,6 ms |
  | Réseau GRU | 18,3 ms |
  | Imputation | 9,0 ms |
  | Découpage | 8,7 ms |

- **Changement** : `QuantilesGRU.sortie_brute_hybrides` évalue les **mêmes** lignes hybrides **sans les construire**.
  - La préparation agit colonne par colonne. On prépare donc la parcelle et ses variantes de culture en **un** appel, puis on rassemble les colonnes déjà préparées.
  - Seule l'imputation de l'engrais par culture couple deux colonnes : elle est traitée par des variantes croisées.
  - Le fond préparé est mis en cache par contenu ; ce cache est exclu de la sauvegarde (`__getstate__`).
  - `shapley_permutations` reçoit l'option `predire_hybrides` : **mêmes tirages, même `N_PERMUTATIONS` (100), même méthode.**
- **Égalité à graine égale** contre l'ancienne implémentation, sur les vrais paquets :

  ```
  gru-tout-2022-2024-8334c7d : 200 parcelles (5 sans engrais) ; écart max contributions 0.00e+00 ; écart max base 0.00e+00 ; additivité 1.19e-07 ; temps 83.9 -> 62.1 ms par parcelle
  gru-sans_parcelle-2022-2024-8334c7d : 200 parcelles (5 sans engrais) ; écart max contributions 0.00e+00 ; écart max base 0.00e+00 ; additivité 5.72e-08 ; temps 68.8 -> 52.9 ms par parcelle
  ```

  Le test `test_explication_rapide_identique_a_l_ancienne` couvre 115 parcelles, avec et sans imputation croisée (écart ≤ 10⁻⁶ exigé). Les tests d'additivité et de regroupement passent toujours.
- **Mesures** (7fc5b38, `docs/resultats/US21_api.md`) : 500 requêtes, même procédure. Elles sont **alternées** (ancien code puis nouveau, trois fois), car ce poste varie beaucoup : l'ancien code donnait un p95 de 432 ms hier.

  | Tour | Ancien : médiane / p95, avec explication | Nouveau : médiane / p95, avec explication |
  |---|---|---|
  | 1 | 182,8 / 286,6 ms | 146,1 / 203,6 ms |
  | 2 | 198,2 / 337,9 ms | 167,3 / 259,8 ms |
  | 3 | 173,0 / 299,4 ms | 164,6 / 272,5 ms |

  Sous 300 ms à chaque tour, mais avec une marge faible. **ENF-01 reste partiellement conforme** (voir l'observation 4). Options proposées, **non appliquées** :
  - cache des explications par (paquet, parcelle, date) ;
  - préparation sans pandas ;
  - mesure sur la machine de l'école.

## C — Lot A, preuves vérifiées (90e5d2d)

Les 15 P1 ont été relues contre leur critère complet.

| Statut | P1 | Preuve ou manque |
|---|---|---|
| **Conforme** | ENF-12 | couverture 99 %, ruff, mypy |
| **Conforme** | TST-02 | tests de non-négativité pour chaque modèle, l'intervalle calibré, la chaîne et l'API |
| **Conforme** | TST-04 | `test_spatial_sans_fuite_de_parcelle_ni_de_departement` sur S et ST, périmètre de D-03 (voir l'observation 3) |
| **Conforme** | STK-01 | Python 3.12.10 figé |
| **Conforme** | STK-12 | pytest-cov |
| **Conforme** | STK-13 | Docker, Compose, Git |
| Partielle | STK-02 | GeoPandas absent du code |
| Partielle | STK-04 | MAPIE seulement dans `verifier_imports.py` |
| Partielle | STK-05 | registre MLflow non utilisé |
| Partielle | DEC-D01 | le CSV VAL-05 n'est pas étiqueté « RÉTROSPECTIF » dans le fichier |
| Partielle | MOD-04 | pas de R, D-49 |
| Partielle | VAL-05 | GRU non évalué sur la série complète |
| Partielle | EF-01 | pas de test « colonne manquante » ni « type invalide » sur le schéma brut |
| Partielle | EF-04 | comparaison des méthodes absente |
| Partielle | ENF-07 | voir ci-dessous |

**ENF-07** : une recherche par motifs dans tout l'historique Git ne trouve rien (0 clé Google, clé privée, jeton GitHub, `sk-…` ou jeton Slack ; `.env` jamais commité). Ce n'est pas le scanner gitleaks ou detect-secrets exigé : l'exigence reste partielle.

Après le lot A : 35 P1 conformes sur 144.

## D — Scrum (567d219)

`docs/scrum/sprint1_revue_retrospective.md` est un brouillon tiré des faits du dépôt :
- **engagement** : 25 points d'après `backlog_jira_agroprevision.csv` ;
- **livrés** : 11 points (US01, US03 à US06) ;
- **partiels** : 6 points (US07, US08) ;
- **non faits ou en cours** : 8 points (US02, US09, US20) ;
- **pris en avance** : environ 30 points des sprints 2 et 3 ;
- **DoD** : seule la PR #1 est fusionnée dans `main`, donc au sens strict aucune autre story n'est « Terminé » ;
- **à compléter par Saliou** : la rétrospective et les retours de l'enseignant (aucune opinion n'est écrite à sa place).

`docs/scrum/rituels.md` (« à confirmer ») contient :
- les dates réelles des sprints ;
- les *dailies*, qui sont en pratique les rapports de consigne ;
- la DoR, la DoD et la lecture du *burndown* ;
- un tableau des **14 exigences SCR** avec, pour chacune, ce que les fichiers couvrent et le geste Jira qui revient à Saliou. Parmi ces gestes, la section « Usage de l'IA » du README (SCR-13) et l'ouverture des PR (SCR-10).

## E — Ingestion du corpus RAG (afacc45, 4f4439f, 52aad36)

**Modèle** : téléchargement autorisé par Saliou dans le message de lancement, pour ce modèle seul.

| | |
|---|---|
| Modèle | `intfloat/multilingual-e5-small` |
| Révision | `614241f622f53c4eeff9890bdc4f31cfecc418b3`, figée dans le code |
| Taille | **493 292 828 octets** |
| Dimension | 384 |
| Fichiers | ceux du modèle seulement (liste dans `US23_ingestion.md`) |
| Emplacement | volume Docker `modeles_hf`, hors du dépôt |

**Aucun autre téléchargement.** L'ingestion tourne avec `HF_HUB_OFFLINE=1`. Chroma : télémétrie coupée, vecteurs fournis (pas de modèle ONNX par défaut).

**Code** (`src/agroprevision/rag/`) :
- extraction page par page avec pymupdf ;
- pages et documents sans texte signalés, sans OCR ;
- passages de 300 à 500 mots, 50 mots de recouvrement, coupe aux titres de section ;
- métadonnées : document, titre, éditeur, date, URL, pages ;
- index Chroma local reconstruit à partir de zéro (`artefacts/index_rag/`, ignoré par Git) ;
- `rechercher(question, k=3, seuil)` avec refus sous un seuil **PROVISOIRE** (0,80) ;
- aucun appel à un LLM.

**Tests** : `tests/test_rag.py`, 9 tests, couverture du module 99-100 %, avec un faux encodeur déterministe :
- découpage : tailles, recouvrement exact, pages, aucun mot perdu, coupe au titre ;
- métadonnées complètes ;
- recherche déterministe et index reconstruit à l'identique ;
- seuil de refus et index vide ;
- document sans texte signalé ;
- aucune colonne de `jeu_d7`, ni identifiant `PAR…`, `OBS…` ou `COOP-…`, dans l'index.

**Sortie réelle** (`docs/resultats/US23_ingestion.json`) :
- 7 documents admis ;
- 0 sans texte ;
- pages sans texte : S06 p. 11, S08 p. 2 ;
- **81 passages** (S05 26, S06 9, S08 4, S09 6, S10 3, S11 7, S12 26) ;
- 91 à 500 mots par passage, 480,6 en moyenne.

**Aucune question de référence écrite.** Résultat de l'essai de fonctionnement : voir l'observation 1.

## F — Fiche de relecture des paquets pour T (f44608e, 4efadaa)

`scripts/verifier_paquets_T.py` travaille en lecture seule :
- il lit les métadonnées commitées et l'empreinte des **octets** de `paquet.joblib`, sans charger le modèle ;
- il vérifie la configuration, les variables, les années 2022-2024 et l'absence de 2025 ;
- il vérifie l'arbre propre, l'absence du marqueur et les empreintes des préenregistrements et du manifeste ;
- `preenregistrement.md` n'a pas d'empreinte consignée : le script le compare à sa version commitée (dernier commit c627504) ;
- il ne lit aucune donnée et ne lance pas `evaluer_T_unique.py`.

Tests (6) : paquet intact conforme ; **refus si le paquet est altéré** ; refus sur une mauvaise configuration ou sur 2025 dans les années ; refus si le marqueur existe ou si un préenregistrement est modifié ; paquet absent.

**Fiche produite au commit f44608e : « TOUT EST CONFORME »**, code de sortie 0 (`docs/resultats/fiche_relecture_paquets_T.md`).

## G — Matrice, calendrier, Jira (650c579)

- **Conforme** : RAG-02 (index e5 + Chroma reconstruit par script).
- **Partielles** : RAG-01 (la métadonnée « culture » manque), STK-07 (pas de cadre d'agent), SCR-12 (une semaine sur trois).
- **Commentaires** : ROL-03, ENF-01, EF-14, SCR-01, SCR-11.

```
182 {'partiellement conforme': 36, 'conforme': 38, 'à réaliser': 103, 'bloqué': 2, 'non conforme': 1, 'en cours': 2} P1: 144 {'partiellement conforme': 34, 'conforme': 36, 'à réaliser': 69, 'bloqué': 2, 'non conforme': 1, 'en cours': 2}
```

**36 P1 conformes / 144** (25,0 %), contre 29 au début de la consigne. Calendrier : ligne P1 ajoutée et sprints réels (D-63).

**Statuts Jira à changer par Saliou (proposition)** :
- **AGRO-33 (US23)** → « En revue » : ses critères sont tenus (« métadonnées sur 100 % des passages ; index reconstruit à l'identique »). Le filtre par culture relève de US24 et RAG-03.
- **AGRO-35 (US21)** → « En revue » (inchangé).
- **AGRO-23 (US20)** → « En cours » : 7 documents, aucune question.
- **AGRO-43 (US30)** → « En cours ».
- **Sprint 1** :
  - clôture le 30/10 ;
  - US02, US09 et US20 reportées au sprint 2 ;
  - stories prises en avance rattachées au sprint où elles ont été faites ;
  - US01, US03 à US06 « Terminé » seulement après fusion de leur PR (DoD).

## Commits

```
650c579 AGRO-43 US30: matrice et calendrier après la consigne 14
4efadaa AGRO-35 US21: fiche de relecture produite (tout conforme)
f44608e AGRO-35 US21: fiche de relecture des paquets pour l'évaluation unique
52aad36 AGRO-33 US23: ingestion réelle du corpus (81 passages, e5-small local)
4f4439f AGRO-33 US23: extraction, découpage, index Chroma et recherche
afacc45 AGRO-33 US23: registre corrigé (S05 maïs, licences non trouvées)
567d219 AGRO-43 US30: documents Scrum du sprint 1
90e5d2d AGRO-43 US30: lot A, preuves vérifiées
7fc5b38 AGRO-35 US21: mesures de l'explication en lot (ENF-01)
f9136fd AGRO-35 US21: explication du GRU en lot, résultats identiques
b816e1f AGRO-35 US21: rôle producteur limité à ses parcelles
eb00e1b AGRO-35 US21: décisions D-59 à D-63
```

Plus le commit de ce rapport.

## Contrôle final et couverture

```
src/agroprevision/api/app.py                      128      2    98%
src/agroprevision/api/securite.py                  67      0   100%
src/agroprevision/explain.py                       73      0   100%
src/agroprevision/models/gru.py                   154      1    99%
src/agroprevision/rag/corpus.py                    77      1    99%
src/agroprevision/rag/index.py                     55      0   100%
TOTAL                                            1647     18    99%
248 passed in 820.59s (0:13:40)
All checks passed!
Success: no issues found in 28 source files
Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
```

## Observations et questions

1. **Le refus du RAG par seuil de similarité séparera mal, et le classement est fragile.**
   - **Constat** (essai de fonctionnement, `docs/resultats/US23_ingestion.md`) : avec e5-small, une question pertinente obtient 0,846 et une question hors sujet (prix d'un billet d'avion) 0,801. Le `SEUIL_PROVISOIRE` de 0,80 (`src/agroprevision/rag/index.py`) **accepterait la question hors sujet**.
   - Sur « variétés de maïs », S06 (sorgho) passe devant S05 (catalogue du maïs) : les passages de 500 mots, qui sont presque tous coupés au maximum, diluent le sens.
   - **Pourquoi c'est un problème** : EF-31 et EVA-03 exigent au moins 4 refus corrects sur 5 et une citation juste.
   - **Option recommandée** :
     - régler le seuil **uniquement** sur les 20 questions de référence (COR-03), dès qu'elles existent ;
     - garder la double barrière de D-51 (seuil **et** consigne « réponds uniquement avec les passages ») ;
     - mesurer des passages plus courts (≈ 300 mots) ;
     - ajouter la métadonnée « culture » (RAG-01, RAG-03) à partir du thème du registre.

2. **Risque de fuite vers le futur appel au LLM.**
   - **Constat** : l'index ne contient que les documents publics (test). En revanche, la réponse de `GET /previsions` contient `parcelle_id`, `cooperative` et la surface, et l'agent (US25) passera cette réponse au LLM. Avec Gemini (D-02), elle partirait chez un tiers.
   - **Pourquoi c'est un problème** : ENF-08 et GF-02 interdisent les champs nominatifs dans les prompts ; même pseudonymes, coopérative et identifiant de parcelle ne sont pas nécessaires à la réponse.
   - **Option recommandée** : dans l'agent, une **liste blanche** des champs envoyés au LLM (prévision, intervalle, facteurs, culture), un test qui parcourt les prompts journalisés, et la liste des champs documentée.
   - **Ce qui bloque l'assistant aujourd'hui** :
     - la clé Gemini et ton accord pour l'appel (aucune API payante sans autorisation) ;
     - la confirmation écrite de D-02 par l'enseignant ;
     - les 20 questions de référence ;
     - environ 23 documents supplémentaires.

3. **TST-04 est passé « conforme » dans le périmètre de D-03 : un jury peut le contester.**
   - **Constat** : `tests/test_partitions.py::test_spatial_sans_fuite_de_parcelle_ni_de_departement` prouve l'absence de parcelle commune sur S et ST. Sous T et D, en revanche, toutes les parcelles testées ont des campagnes en apprentissage (D-03, décidée le 24/10, limite écrite).
   - **Pourquoi c'est un problème** : le §12.2 du CdC est écrit sans exception.
   - **Option** : garder « conforme » en citant D-03 et la limite dans L4 (appliqué), ou repasser en « partiellement conforme ». **Décision de Saliou.**

4. **ENF-01 n'est pas mesurable de façon robuste sur ce poste.**
   - **Constat** : le même ancien code donne un p95 de 432 ms le 28/10, puis de 287 à 338 ms le 29/10 (`docs/resultats/US21_api.md`). Le nouveau code tient 204 à 273 ms, sans marge sûre.
   - **Pourquoi c'est un problème** : la conformité dépendrait de l'heure de la mesure, et le « poste cible » du critère n'est pas défini.
   - **Option recommandée** : définir le poste cible (la machine de l'école, REC-01) et y mesurer pendant la répétition ; en secours, le cache des explications par (paquet, parcelle, date), qui garde des résultats identiques.

5. **Plan P1 : l'écart reste important.**
   - **Constat** : 36 P1 conformes sur 144. Il en manque **65** pour atteindre le seuil d'environ 101, avec 8 jours de code jusqu'au gel du 06/11.
   - Le lot A n'a rapporté que 6 P1 sur 15 : les preuves « déjà présentes » étaient souvent incomplètes. C'est le bas de la fourchette estimée (+5 à +8).
   - La projection centrale du plan (≈ 70) reste plausible **seulement si** :
     - l'évaluation sur T est faite le 30/10 : la fiche est conforme, il faut ton ordre écrit ;
     - Gemini est débloqué au plus tard le 31/10 ;
     - les 20 questions sont écrites avec toi d'ici le 31/10.
   - **Option recommandée** : faire ces trois gestes en priorité, puis le tableau de bord (5 P1) et les PR des branches (DoD, SCR-10).

### Questions pour Saliou

1. TST-04 : le gardes-tu « conforme » sous D-03, ou faut-il le repasser en partiel ?
2. M'autorises-tu à poser une métadonnée « culture » dérivée du thème du registre, nécessaire au filtre de RAG-03 ?
3. La fiche de relecture est conforme : donnes-tu l'ordre écrit de l'évaluation unique sur T, et à quelle date ?
4. Gemini : quand auras-tu la clé, ton accord pour l'appel et la confirmation écrite de l'enseignant ? Quand écrit-on ensemble les 20 questions de référence ?
5. Scrum : complèteras-tu la rétrospective du sprint 1, et ouvriras-tu les PR des branches AGRO-29 à AGRO-35 pour respecter la DoD ?
