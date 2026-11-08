# Consigne 37 : captures L8 automatiques (0 appel Gemini)

> Écrite le 07/11/2026 au soir. Le code est **gelé** : on ne modifie **aucun fichier de l'application** (`src/`, `interface/`, `api/`, `config/`, `docker-compose.yml`, tests). On ajoute seulement un script de capture à part et des images.

## Branche
Partir de `AGRO-43-US30-finitions` et créer `AGRO-43-US30-captures-L8`. Commit local à la fin. **Ne pas pousser** : Saliou pousse.

## Interdits absolus
1. **Aucun appel réel à Google (Gemini).** Toutes les captures de cette consigne coûtent 0 appel. Avant chaque question posée à l'Assistant, vérifier qu'elle ne partira pas chez Google. Si le compteur « Appels réels à Google cette session » dépasse 0 à un moment, **arrêter tout** et le noter dans le rapport.
2. **Aucune donnée de la campagne 2025 (T).**
3. **Aucun mot de passe, jeton ou clé** visible dans une image, une sortie console ou le rapport. Les mots de passe des comptes de démonstration sont lus dans `config/comptes_demo.json` par le script, jamais affichés ni recopiés.
4. Ne pas recharger la page entre deux écrans (un rechargement déconnecte) : naviguer par le menu de gauche.

## Outil
Playwright pour Python, avec Chromium. Vérifier s'il est installé. Sinon : `pip install playwright` puis `python -m playwright install chromium`. Si l'installation échoue, s'arrêter et le dire dans le rapport (Saliou fera les captures à la main).

Script : `scripts/captures_l8.py` (hors application). Fenêtre 1600 × 1000, zoom 100 %. Pour C07 seulement, fenêtre plus large (1920) et capture de la page entière pour que **toutes les colonnes** (y compris l'erreur) et le bas de page soient visibles. Pas de barre d'adresse dans les images (capture de la page seule).

Sortie : `docs/livrables/captures/Cxx_nom.png`.

## Captures à faire (ordre)
Interface : http://127.0.0.1:8511, API démarrée (`docker compose --profile api --profile interface up -d` si besoin).

Le détail attendu pour chaque capture est dans `docs/livrables/L8_captures_a_faire.md`. Ordre :

| Ordre | N° | Compte | Action |
|---|---|---|---|
| 1 | C03 | technicien | Parcelles, COOP-KAO-02, 2024, 31/10/2024 |
| 2 | C04 | technicien | même écran, date 15/08/2024 : « Pas de prévision : trop tôt… » visible dans Remarque |
| 3 | C06 | technicien | Courbe NDVI, une parcelle de COOP-KAO-02, 2024 : graphique **et** phrase du nombre de parcelles visibles (deux images si besoin) |
| 4 | C07 | data scientist | Performance, tous protocoles, toutes cultures : tableau complet, source (fichier, date, empreinte), phrase sur 2025 |
| 5 | C09 | technicien | **Seulement si** la question de C08 est déjà dans le cache de réponses (vérifier dans le fichier de cache avant d'envoyer). Reposer exactement : « Quel taux de germination faut-il au minimum pour utiliser un stock de graines d'arachide comme semences ? ». Attendu : « Réponse mémorisée ». Si elle n'est pas dans le cache : **ne pas poser**, noter « C09 reportée ». |
| 6 | C10 | technicien | Activer « Forcer le mode de secours », poser une question documentaire. Attendu : bandeau « Mode de secours » et « rien n'a été envoyé à Google ». |
| 7 | C11 | technicien | Mode de secours **désactivé**. « Mon numéro est le 77 123 45 67, quel engrais pour le mil ? ». Attendu : refus pour donnée personnelle, compteur toujours à 0. Vérifier dans le code (lecture seule) que ce refus a lieu **avant** tout appel ; sinon ne pas poser et noter « C11 reportée ». |
| 8 | C02 | aucun | `docker compose stop api`, ouvrir la connexion, tenter de se connecter : message « L'API de prévision ne répond pas… ». Puis `docker compose start api` et vérifier que la connexion remarche. |

Après chaque capture de l'Assistant, relever le compteur d'appels. Il doit rester à 0.

## Contrôle
Ouvrir chaque image et vérifier : le texte attendu est lisible, aucun mot de passe ni jeton, rien de coupé. Refaire celles qui ne vont pas.

## Rapport
`docs/consignes/rapport_consigne_37.md`, court : liste des images (nom, compte, ce qu'on y lit), compteur d'appels final (doit être 0), captures reportées et pourquoi, état final de Docker (API et interface démarrées). Confirmer qu'aucun fichier de l'application n'a changé (`git status`, `git diff --stat` sur la branche).
