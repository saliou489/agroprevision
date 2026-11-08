# Contrôle du design de l'interface (consigne 33)

> Fait dans la nuit du 06 au 07/11/2026 sur la branche `AGRO-39-US26-design-sobre`. **Aucun appel à Google** : compteur à 0, et pendant les essais de l'Assistant l'interface ne pouvait pas joindre Google. Aucun mot de passe affiché ni écrit.

## 1. Avec la configuration réelle (`.env`, `config/comptes_demo.json`)

`docker compose --profile api --profile interface up -d` : API et interface saines.

| Contrôle | Résultat |
|---|---|
| `/sante` | `{"statut":"ok","paquet_charge":true,"version_modele":"gru-tout-2022-2024-8334c7d"}` [200] |
| Page de connexion | « AgroPrévision », « Prévision des rendements et assistant agronomique. », Identifiant, Mot de passe, Se connecter ; rien d'autre, pas de menu |
| Mauvais mot de passe | « Identifiant ou mot de passe incorrect. », sous le formulaire ; le mot saisi n'apparaît pas |
| Lien direct `/Parcelles` et `/Performance` sans session | retour à l'écran de connexion, aucune donnée |
| Thème dans le conteneur (`streamlit config show`) | `base = "light"`, `#2F5D3A`, `#FFFFFF`, `#F3F5F2`, `#1F2933`, `sans-serif` |
| Journal de l'interface | 6 lignes, aucune erreur ; côté API, le seul 401 est l'essai volontaire |

**Thème et image Docker** : aucune copie n'est nécessaire. Le service `interface` monte le dépôt dans `/app` et s'y lance ; `.streamlit/config.toml` y est lu directement, ce que confirme `streamlit config show`. Un test le vérifie (`tests/test_theme.py`).

**Limite** : je n'ai pas les vrais mots de passe. La connexion réussie avec tes comptes reste à vérifier par toi.

## 2. Écrans connectés (compte d'essai temporaire, hors dépôt, supprimé après)

Mêmes identifiants et affectations que `scripts/creer_comptes_demo.py`. Clé présente dans l'interface, mais `generativelanguage.googleapis.com` redirigé vers 127.0.0.1 : `sortie impossible: ConnectionRefusedError`. Fenêtre émulée à 1 280 × 800.

| Écran | Résultat |
|---|---|
| Accueil | « Bienvenue, demo.technicien », « Rôle : technicien. », pages, mention de 2025, « État du service », version du modèle, Se déconnecter |
| Menu | absent sans session ; Accueil, Assistant, Parcelles, Courbe NDVI, Performance une fois connecté |
| Parcelles | 3 parcelles, aucune exception |
| Courbe NDVI | titre « NDVI de la parcelle PAR0223 comparé à la moyenne de sa culture, campagne 2024 » ; parcelle `#2F5D3A`, trait plein, ronds ; moyenne `#6B7280`, tirets, carrés ; axes en français |
| Performance | mention exacte de 2025 ; protocoles S, D, R, ST seulement |
| Assistant, secours forcé | bandeau FORCÉ et bandeau du gabarit, texte complet, bordure à gauche de 4 px ; 0,97 t/ha ; « Appels réels à Google cette session : 0 » |
| Déconnexion | retour à la connexion, menu retiré |
| Bouton « Se connecter » | vert foncé `rgb(47, 93, 58)` |
| Journal | 28 lignes, aucune erreur, aucune trace ; `artefacts/cache_reponses/` vide |

Arrêt : `docker compose … down`, plus aucun conteneur `agroprevision`.

## 3. Défaut trouvé pendant ce contrôle

**Le menu n'apparaissait pas après la connexion.** `st.navigation(..., position="hidden")` sans session bloquait l'affichage du menu latéral ensuite. `AppTest` ne le voit pas : les tests passaient, seul l'essai dans un vrai navigateur l'a montré. Correction : ne plus passer `position="hidden"`, puisque Streamlit masque déjà le menu quand il n'y a qu'une page. Vérifié dans le navigateur, et bloqué par `tests/test_theme.py`.

## 4. Captures

**Non prises.** Playwright n'est pas dans l'image, et la fenêtre de l'application était masquée, ce qui empêche les captures du navigateur intégré. `docs/demo/captures_design/` n'est pas créé. Les couleurs et les textes sont vérifiés par les styles calculés de la page, pas à l'œil : **à regarder par Saliou**.
