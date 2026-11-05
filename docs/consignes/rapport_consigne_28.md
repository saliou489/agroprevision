# Rapport d'exécution — consigne 28 (démarrage de l'ensemble, plan de fusion, matériaux du rapport)

> Exécutée le 05/11/2026, de 15:50Z à 17:10Z environ, sur la branche locale `AGRO-38-US25-demarrage-et-materiaux`, partie de `AGRO-38-US25-retour-v1` (`d3310bc`).
> - **Aucun appel à Google** : le compteur de l'Assistant est resté à 0, et la sortie vers Google était bloquée pendant les essais.
> - **Aucun push, aucune PR. T non lancé.**
> - Manifeste identique. Valeurs de `.env` et clé jamais lues ni affichées.

## À lire d'abord

1. **L'ensemble démarre avec ta configuration réelle** : API saine, paquet GRU chargé, interface saine sur le port 8511, mauvais mot de passe refusé (401). Les manques du 05/11 matin sont comblés : `AGRO_JWT_CLE`, `AGRO_PAQUET` et `config/comptes_demo.json` sont présents, et le relais est vide. **Seule limite : je n'ai pas les vrais mots de passe.** La connexion avec les comptes réels est à vérifier par toi.
2. **Toutes les pages fonctionnent** : Parcelles, Courbe NDVI, Performance, et l'Assistant en mode de secours forcé (question documentaire et question de parcelle, **0 appel**). Testé avec des comptes d'essai temporaires hors du dépôt.
3. **Un défaut de démarrage est corrigé** : 105 traces `torchvision` dans le journal de l'interface et un chargement lent de l'Assistant. Correction : deux options Streamlit dans `docker-compose.yml`, plus un test.
4. **La fusion dans `main` est prête** : 203 commits, avance rapide sans conflit, aucun secret dans l'historique. Les commandes sont pour toi, dans `docs/scrum/fusion_dans_main.md`.
5. **La couverture P1 est sous le seuil de 70 % du cahier des charges, quelle que soit la lecture** (observation 1).

## Étape 0 — EVA-03 (commit 595e0b7)

`docs/matrice_conformite.csv`, modifié par toi (EVA-03 « conforme », 4 refus sur 5), commité **sans autre changement**. Le diff touche 1 ligne. Contrôle : `666 passed`, ruff et mypy OK, manifeste identique.

## Étape A — démarrage de l'ensemble (commit a49a9dd)

Détail et sorties réelles : `docs/demo/controle_demarrage_05-11.md`.

- **Avant le démarrage** :
  - variables présentes (présence seulement) : API `AGRO_JWT_CLE`, `AGRO_PAQUET`, `AGRO_COMPTES`, `AGRO_JWT_DUREE_MIN` ; interface `AGRO_GEMINI_CLE`, `AGRO_GEMINI_MODELE`, `AGRO_GEMINI_REFLEXION` ; `AGRO_GEMINI_MODELES_RELAIS` **vide** ;
  - ports 8010 et 8511 libres ;
  - test TCP de Docker vers `generativelanguage.googleapis.com:443` : `TCP ok 0.13 s` (15:55:23Z), sans requête HTTP.
- **Configuration réelle** :
  - `docker compose --profile api --profile interface up -d` → code 0 ;
  - `/sante` → `{"statut":"ok","paquet_charge":true,"version_modele":"gru-tout-2022-2024-8334c7d"}` ;
  - `/_stcore/health` → `ok` ;
  - mauvais mot de passe → 401 « identifiant ou mot de passe incorrect ».
- **Pages connectées** :
  - comptes d'essai **hors du dépôt**, avec les mêmes identifiants et les mêmes affectations fictives que `scripts/creer_comptes_demo.py`, chargés par une surcharge Compose dans le dossier temporaire puis supprimés ;
  - API : périmètre 200, hors périmètre **403**, 2025 **422** (« campagne 2025 scellée ») ;
  - interface (navigateur) : connexion, Parcelles (3 parcelles de COOP-KAO-02), Courbe NDVI (décades 1 à 7, moyenne sur 49 parcelles), Performance (S, D, R, ST, source et empreinte).
- **Assistant en mode de secours forcé (point 4)** :
  - interface lancée avec la clé **présente**, comme en démonstration, mais `generativelanguage.googleapis.com` redirigé vers 127.0.0.1 dans le conteneur. Contrôle : `sortie impossible: ConnectionRefusedError` ;
  - deux questions posées : documentaire (bandeau de secours, « rien n'a été envoyé à Google », 3 passages sourcés) et de parcelle (gabarit avec le chiffre du modèle de prévision, 0,97 t/ha, de 0,81 à 1,16) ;
  - affichage « **Appels réels à Google cette session : 0** », puis de nouveau 0 après la correction ;
  - `artefacts/cache_reponses/` absent après les essais.
- **Défaut corrigé** : 105 `ModuleNotFoundError: No module named 'torchvision'` sur 2 425 lignes de journal. L'observateur de fichiers de Streamlit parcourait `transformers`.
  - Ajouts dans `docker-compose.yml` : `--server.fileWatcherType none` et `--client.toolbarMode minimal` (le bouton « Deploy » était visible sur chaque page).
  - Test : `tests/test_compose.py::test_interface_sans_observateur_de_fichiers_ni_bouton_deploy`.
  - Après correction : journal de 9 lignes, 0 trace ; Assistant affiché 20 s après le clic.
- **Arrêt** : `docker compose … down` → plus aucun conteneur `agroprevision`.
- **Écarts de méthode** :
  - les essais connectés n'ont **pas** utilisé tes vrais comptes ;
  - pendant ces essais, la sortie vers Google était bloquée par une surcharge, pas seulement par le bouton « forcer ».

## Étape B — plan de fusion (commit bf1e4df)

`docs/scrum/fusion_dans_main.md` :
- **Comptes** :
  - `main..AGRO-38-US25-retour-v1` = **203** commits ; `AGRO-38-US25-retour-v1..main` = 0 ;
  - `git merge-tree` sans conflit, aucun commit merge ;
  - toutes les branches de travail sont contenues (21 branches vérifiées une par une).
- **Exception sans perte** : `AGRO-12-nettoyage-unites` a 1 commit absent (`53e84ca`, rapport de la consigne 05), mais son contenu est identique à celui de `6ef9029` (diff vide).
- **Commandes pour toi** : test Docker sur arbre propre, `git push`, `gh pr create --base main …`, `gh pr merge --merge` (**sans squash**, pour garder les clés Jira), puis `git pull --ff-only`.
- **Risques** :
  - aucun conflit ;
  - 51,0 Mo de nouveaux fichiers, le plus gros `S12.pdf` (17,1 Mo, sous la limite de GitHub) ;
  - **aucun secret dans l'historique**, toutes branches confondues : 0 clé Google, 0 `AGRO_GEMINI_CLE=` avec valeur, 0 clé privée, 0 hachage bcrypt, jamais de `.env` ni de `comptes_demo.json`. Les 3 `AGRO_JWT_CLE=` trouvés sont un exemple « a_remplacer_par_… », un faux de test et un exemple de documentation ;
  - 2025 est présent dans les données versionnées depuis la PR #1 (observation 5).
- **Liste des 203 commits par clé** : AGRO-38 56, AGRO-35 46, AGRO-37 16, AGRO-33 14, AGRO-36 7, AGRO-39 1, etc.

## Étape C — matériaux du rapport (commit 4423781)

`docs/livrables/rapport_materiaux.md` : 11 parties (contexte et données, nettoyage, prévision S/D/R/ST, calibration, RAG, essai v2, agent et droits, interface, conformité, limites, Scrum). Chaque partie donne des faits, des chiffres avec chemin et ligne, et ce qui manque.
- **Le CdC ne donne pas de plan détaillé** (p. 21 et 23 du PDF : contenu de L4 et L6, « priorisation », « limites, biais et coûts »). Le plan est donc à valider par toi.
- Chiffres de la consigne, tous retrouvés :
  - index v1 de 132 passages (`US23_ingestion.json`) ;
  - seuil 0,80 (D-83) ;
  - 13 / 2 / 5 (`relecture_eval-v1_bilan.md:6`) ;
  - **43 P1 conformes sur 144**, recompté par script ;
  - 65 % contre 85 % (`matrice_propositions_eval.md:7`).
- J'ai **relu chaque référence de ligne** après rédaction et corrigé 11 décalages avant le commit.
- **Message de commit** : la consigne demandait `AGRO-43 rapport: matériaux sourcés`. J'ai écrit `AGRO-43 US30: rapport, matériaux sourcés` pour respecter le format `AGRO-<n> US<xx>:` de `CLAUDE.md` (règle 7), qui prime.

## Commits (chacun après un contrôle Docker vert sur son seul contenu)

| Commit | Message |
|---|---|
| 595e0b7 | AGRO-35 US21: EVA-03 conforme (4 refus sur 5) |
| a49a9dd | AGRO-36 US22: contrôle de démarrage de l'ensemble |
| bf1e4df | AGRO-35 US21: plan de fusion dans main |
| 4423781 | AGRO-43 US30: rapport, matériaux sourcés |
| (suivant) | AGRO-38 US25: consigne 28 et rapport d'exécution |

## Contrôle final et couverture

```
docker compose --profile dev run --rm --no-deps dev sh -c 'python -m pytest -q -p no:cacheprovider --cov=agroprevision --cov-report=term && ruff check . && mypy src && python scripts/preenregistrer_partitions.py --verifier'
TOTAL                                            2595     20    99%
667 passed in 437.48s (0:07:17)
All checks passed!
Success: no issues found in 37 source files
Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
```

## Observations et questions

1. **La couverture des exigences P1 est sous 70 %, seuil sous lequel « on ne peut pas obtenir la moyenne »** (CdC p. 23, §13.3).
   - Matrice : **43 conformes sur 144** (30 %) ; 91 sur 144 (63 %) en comptant les 48 partielles.
   - Pourquoi c'est grave : c'est un plancher de note, pas un critère pondéré.
   - Option recommandée, avant le gel : décider la lecture de « couvre » (conforme seulement, ou conforme et partielle). Puis viser les P1 peu coûteuses et sans risque : le test TST-03 « le modèle final bat la référence », l'export du burndown (SCR-08, depuis Jira), la mise à jour des statuts déjà prouvés. Plusieurs des 48 « à réaliser » sont des livrables (L4, L6, L10) qui ne changeront qu'au dépôt.
2. **Trois défauts visibles en démonstration** (`docs/demo/controle_demarrage_05-11.md`, § 5) :
   - (a) **tes vrais mots de passe n'ont pas été essayés** ;
   - (b) en mode de secours, pour « Quelle dose d'engrais NPK pour le mil ? », le passage [2] est **la bibliographie de S10** (« Early millet use in northern China… ») ;
   - (c) en mode forcé, le bandeau dit « momentanément indisponible ».
   - Option recommandée : te connecter ce soir avec `demo.technicien` ; retirer cette question de la démonstration ; expliquer (c) à l'oral. Aucun changement de code (gel).
3. **Deux chiffres que le jury verra sans source cohérente** :
   - (a) la page Performance lit `docs/resultats/US16_comparaison.csv`, où le GRU sur ST est encore « non évalué » (ligne 115) et donc **absent de la page**. Pourtant son RMSE ST existe en US17 (0,3514, `US17_calibration.md:60`) et le GRU est le modèle servi ;
   - (b) **le notebook L3 et REP-04 ne sont pas faits**, alors que le jury rejoue le notebook pour retrouver les chiffres de L4 (CdC p. 22, §12.3, point 2).
   - Option recommandée : (a) corriger le rapport sans toucher au fichier (gel), ou m'autoriser une ligne de CSV avec son test ; (b) décider ce que tu livres pour L3.
4. **Le corpus a 12 documents, pour 30 exigés** (`docs/rag/registre_sources.csv` ; COR-01 et L5).
   - Pourquoi c'est un problème : c'est une P1 et un livrable qui ne seront pas tenus au gel ; le rapport doit le dire.
   - Option recommandée : l'écrire comme une limite chiffrée dans la fiche L6, avec les raisons (disponibilité des documents publics, S12 en partie illisible).
5. **Historique git** : aucun secret.
   - **Les données de 2025 sont versionnées depuis la PR #1** : 383 lignes de 2025 dans le fichier brut, 377 dans `parcelles_clean.csv` et `jeu_d7.csv`. Ce sont les données fournies ; le scellement est assuré par le code (422, verrou T), pas par leur absence. J'ai compté les lignes sans lire aucun rendement.
   - Autre point : **une PR depuis `AGRO-38-US25-retour-v1` ne contiendra pas les commits de cette consigne.**
   - Option recommandée : écrire la phrase sur 2025 dans le rapport (§ limites) ; ouvrir la PR depuis `AGRO-38-US25-demarrage-et-materiaux` après l'avoir poussée.

**Reste avant le gel du 06/11** : contrôle de l'agent avec la v1 sur Q15 et Q19 (prévu demain, appels à autoriser) ; ta connexion avec les vrais comptes ; ta décision sur la lecture des 70 % ; l'ordre écrit de T (puis la fiche des paquets sur arbre propre) ; la PR et la fusion dans `main` (DoD).

**Questions pour Saliou** :
1. Pour le seuil des 70 % de P1, retiens-tu « conforme » seulement (30 %) ou « conforme et partielle » (63 %) ?
2. PR depuis `AGRO-38-US25-demarrage-et-materiaux` (une seule, recommandée) ou depuis `AGRO-38-US25-retour-v1` puis une seconde ?
3. Autorises-tu la correction de la ligne GRU-ST de `US16_comparaison.csv` (une valeur déjà calculée, avec un test) malgré le gel, ou faut-il seulement l'écrire dans le rapport ?
4. Le plan du rapport de `docs/livrables/rapport_materiaux.md` (11 parties) te convient-il, sachant que L4 tient en 10 pages au plus et que l'assistant va dans L6 ?
5. Confirmes-tu le format `AGRO-43 US30:` pour les commits du rapport ?
