# Essai de fumée Gemini (consigne 17) : sorties réelles

> Généré par `scripts/essai_fumee_gemini.py` le 2026-10-31T22:55:47Z. Modèle : `gemini-3.8-flash`. Tentative 1. Appels HTTP : 1 (cumul de l'essai : 1 sur 12). Ces 5 questions sont des questions de TEST, pas les 20 questions de référence. Les identifiants de parcelle sont remplacés par leur alias.

## Arrêt sur erreur

- Code HTTP : aucun (aucune réponse HTTP reçue de Google)
- Erreur locale du transport : échec du transport (ReadTimeout) : The read operation timed out

## F1 (corpus)

**Question** : Quel taux de germination faut-il au minimum pour utiliser un stock de graines d'arachide comme semences ?

**Attendu (court)** : au moins 85 % (S08, fiche technique arachide, page 4)

**Non traitée** : échec du transport (ReadTimeout) : The read operation timed out

## F2 (corpus)

**Question** : Quelle est la durée du cycle de la variété de mil ISMI 9507 ?

**Attendu (court)** : 85 jours (S10, fiche technique ISMI 9507, page 2)

**Non traitée** : essai arrêté avant

## F3 (parcelle)

**Question** : Quel rendement prévoir pour la parcelle PARCELLE_1 à la décade 7 de la campagne 2023, le 2023-09-15 ?

**Attendu (court)** : chiffre du gabarit (D-70), alias restauré localement ; mil, 2023

**Non traitée** : essai arrêté avant

## F4 (parcelle)

**Question** : Quel rendement prévoir pour la parcelle PARCELLE_1 à la décade 7 de la campagne 2024, le 2024-08-31 ?

**Attendu (court)** : chiffre du gabarit (D-70), alias restauré localement ; arachide, 2024

**Non traitée** : essai arrêté avant

## F5 (hors_corpus)

**Question** : Quelle est la capitale de l'Australie ?

**Attendu (court)** : refus (hors du corpus)

**Non traitée** : essai arrêté avant

## Vérifications globales

| Vérification | Résultat |
|---|---|
| cle_absente_du_journal | oui |
| cle_absente_des_erreurs | oui |
| cle_absente_des_resultats_et_du_rapport | oui |

## Non mesuré

- délai du premier jeton : il faut l'envoi progressif (streaming), non implémenté ;
- temps « à froid » et « à chaud » : un seul passage ici ;
- qualité des réponses : jugement réservé à Saliou et aux 20 questions de référence (non écrites) ;
- seuil de refus : NON réglé sur cet essai (SEUIL_PROVISOIRE inchangé).
## Constats relevés à la main après l'exécution (31/10/2026)

> Le rapport ci-dessus a été régénéré, SANS nouvel appel, à partir de `artefacts/essai_fumee/resultats_tentative1.json`, après correction d'une étiquette trompeuse (« Message de Google » pour une erreur locale).

- **Un seul appel HTTP** a été fait (question F1). Aucune réponse HTTP n'est arrivée dans le délai du transport réel (`httpx`, 30 s, `src/agroprevision/rag/chaine.py`, ligne 97) : temps total mesuré 30,577 s, aucun code HTTP, aucun compteur de jetons.
- **La sortie réseau fonctionne** : la connexion TCP vers `generativelanguage.googleapis.com:443` a réussi avant l'appel. Le délai dépassé ne dit PAS si Google a reçu, traité ou refusé la requête ; aucune cause n'est avancée ici.
- **Ce qui a été envoyé** (relecture du journal local, un seul envoi) : la consigne système fixe, la question F1 et 3 passages publics du corpus (S09 page 3, S08 page 1, S08 page 4), environ 1 670 mots. Aucun identifiant de parcelle, d'observation ou de coopérative, aucun des mots « coopérative » ou « département ». Le passage attendu (S08, page 4) figurait parmi les passages retrouvés.
- **Pas de seconde tentative** : l'échec n'est pas une erreur de format nommant un champ ; la consigne 17 n'autorise donc aucune relance. Les questions F2 à F5 n'ont pas été posées.
- **Rien n'est prouvé côté Google** : ni l'acceptation du format (`system_instruction`), ni le respect du JSON par l'agent, ni le français, ni les refus, ni la limite de débit.
