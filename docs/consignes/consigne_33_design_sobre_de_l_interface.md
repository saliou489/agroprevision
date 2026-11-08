# Consigne 33 — design sobre de l'interface : connexion d'abord, thème cohérent (présentation seulement)

> Écrite par la session « vérification » le 06/11/2026, sur demande de Saliou (style **sobre et institutionnel** : vert foncé, blanc, gris). À lancer APRÈS la consigne 32, avant le gel (samedi 07/11 au soir). Lis `CLAUDE.md`, puis cette consigne en entier. Sorties réelles dans le rapport, rien d'inventé. Fins de ligne LF.

## 0. Règles
Celles de `CLAUDE.md` : commit seulement sur le code de sortie du contrôle Docker (couverture ≥ 98 %) ; manifeste identique ; T scellé (aucun écran n'affiche T) ; **AUCUN push, aucune PR** ; la clé n'est jamais lue ni affichée ; aucun mot de passe dans le dépôt, une capture ou un message. **Aucun appel réel à Gemini.**
Branche : `AGRO-39-US26-design-sobre` à partir de la branche de la consigne 32.
**Périmètre : PRÉSENTATION UNIQUEMENT.** Fichiers permis : `dashboard/`, `src/agroprevision/interface/` (libellés, mise en forme), `.streamlit/config.toml`, tests et documentation. **Interdit** : nouvelles pages, nouveaux points d'accès de l'API, changement de données, de chiffres affichés, de logique de modèle, de recherche ou d'agent. Aucun chiffre n'est calculé par l'interface (D-88).
Si une étape menace les tests des pages (`AppTest`) plus d'une heure : choisis la variante la plus simple, dis-le dans le rapport, ne laisse rien à moitié.

## 1. Étape A — connexion d'abord
1. Au démarrage, SANS session : un écran de connexion centré (colonne étroite) avec le nom « AgroPrévision », une ligne de présentation, le formulaire Identifiant / Mot de passe, et le message d'erreur en français sous le formulaire. Rien d'autre (pas la liste des pages).
2. Une fois connecté : une page d'accueil sobre (bienvenue, rôle en français, ce que chaque page permet, état du service) et le bouton « Se déconnecter ».
3. Les pages Assistant, Parcelles, Courbe NDVI, Performance : sans session, elles n'affichent que « Connectez-vous d'abord » avec un lien vers l'accueil (aucune donnée, aucun appel d'API). Si possible, masque-les du menu tant que la session n'existe pas (`st.navigation` ou équivalent) ; si cela casse les tests ou la structure, garde le menu et le message, et dis pourquoi.
4. Tests : au moins un par cas (sans session, avec session, mauvais mot de passe, déconnexion), sans aucun mot de passe réel.

## 2. Étape B — thème sobre
1. `.streamlit/config.toml` : thème CLAIR forcé (`base = "light"`), couleur principale vert foncé (ex. `#2F5D3A`), fond blanc, fond secondaire gris très clair (ex. `#F3F5F2`), texte gris très foncé (ex. `#1F2933`), police sans empattement. Vérifie que le fichier est bien copié dans l'image Docker de l'interface (sinon ajoute-le proprement au Dockerfile/compose) et dis comment tu l'as vérifié.
2. Cohérence : mêmes titres, mêmes espacements, un seul style pour les bandeaux d'honnêteté (secours, réponse mémorisée, relais, refus) : texte explicite d'abord (jamais la couleur seule), icône discrète, bordure à gauche. Les textes de D-75, D-85 et du bandeau « secours FORCÉ » ne changent pas.
3. Graphiques (Plotly) : une palette sobre à 3 ou 4 teintes (vert foncé pour la parcelle, gris pour la moyenne de la culture, une teinte d'alerte pour l'intervalle), légendes et axes en français, titres explicites, pas de couleur seule pour porter un sens.
4. Mentions à jour : la page d'accueil et la page Performance disent encore « la campagne 2025 reste scellée ». **T a été évaluée une fois le 06/11/2026, hors interface.** Remplace par une phrase vraie : « La campagne 2025 n'est pas proposée par l'interface ; elle a été évaluée une seule fois, hors interface (voir le rapport). » L'interface n'affiche toujours AUCUN résultat de T (D-90) et l'API refuse toujours 2025 (422) : ne change ni l'un ni l'autre.

## 3. Étape C — contrôle et captures
1. `docs/livrables/revue_libelles.md` : mets à jour les libellés modifiés (colonne « nom brut évité »).
2. Si Playwright est disponible dans le conteneur : prends des captures de chaque écran avec un compte d'essai TEMPORAIRE hors dépôt (supprimé ensuite), dans `docs/demo/captures_design/` ; aucun mot de passe visible. Sinon dis-le : Saliou les prendra.
3. Démarre l'ensemble (`docker compose --profile api --profile interface up -d`), vérifie que la page de connexion s'affiche, qu'une mauvaise connexion est refusée en français, que le journal est propre, puis arrête proprement. Écris les résultats dans `docs/demo/controle_design_06-11.md`.
Commits `AGRO-39 US26: écran de connexion en premier`, `AGRO-39 US26: thème sobre et bandeaux cohérents`, `AGRO-36 US22: graphiques sobres et mention de 2025`.

## 4. Esprit critique
« Observations et questions » : 5 points au plus. Cherche : un écran qui, sans session, laisserait voir une donnée ; une mention de 2025 encore fausse ; un bandeau d'honnêteté moins visible qu'avant ; un test de page cassé puis réparé (dis lequel) ; ce que Saliou doit regarder lui-même dans le navigateur.

## 5. Fin
Aucun push, aucune PR. `git status -sb`, `git log --oneline -15`, contrôle Docker complet (couverture ≥ 98 %), rapport `docs/consignes/rapport_consigne_33.md`, puis arrête-toi.
