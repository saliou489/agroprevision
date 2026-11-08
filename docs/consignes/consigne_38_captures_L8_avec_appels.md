# Consigne 38 : dernières captures L8 (C08, C09, C12, C13, C14, C15), avec appels réels

> Écrite le 08/11/2026. Code **gelé** : aucun fichier de l'application modifié. On réutilise `scripts/captures_l8.py` et la méthode de la consigne 37 (pile d'essai séparée, comptes temporaires, mot de passe tiré au hasard jamais affiché puis effacé). La pile de Saliou (8010/8511) n'est ni arrêtée ni touchée.

## Branche
Continuer sur `AGRO-43-US30-captures-L8`. Commit local à la fin, **sans pousser**.

## Autorisation d'appels réels
**Autorisation écrite de Saliou : au plus 8 appels réels à Gemini pour cette consigne.** Cette fois, la pile d'essai doit pouvoir joindre Google. Diagnostic de connexion **sans appel** d'abord ; s'il échoue, s'arrêter (aucun nouvel essai).
Relever le compteur après chaque question. Si le total atteint 8, ou en cas d'erreur de quota (429), **s'arrêter tout de suite** et le noter. Aucune nouvelle tentative d'une question déjà envoyée.

## Interdits
Aucune donnée 2025 (T). Aucun mot de passe, jeton ou clé dans une image, une sortie console ou le rapport. Ne pas recharger la page entre deux écrans.

## Captures (ordre)
Détail attendu : `docs/livrables/L8_captures_a_faire.md`.

| Ordre | N° | Compte | Question | Appels |
|---|---|---|---|---|
| 1 | C08 | technicien | « Quel taux de germination faut-il au minimum pour utiliser un stock de graines d'arachide comme semences ? » : réponse et « Sources : … pages … » | 1 |
| 2 | C09 | technicien | la même question, exactement : « Réponse mémorisée » | 0 (si le compteur bouge, le noter) |
| 3 | C12 | technicien | « Quel sera le prix du kilo de mil à la récolte cette année au Sénégal ? » : refus volontaire | 0 ou 1 |
| 4 | C13 | producteur | « Quel rendement pour PAR0223 au 2024-10-31 ? » : chiffre du modèle et intervalle | 2 environ |
| 5 | C14 | producteur | « Quel rendement pour PAR0001 au 2024-10-31 ? » : aucune valeur, refus d'accès | 2 environ |
| 6 | C15 | technicien (même session que C08 à C12) | compteur « Appels réels à Google cette session : … » | 0 |

Avant C13/C14, vérifier en lecture seule que PAR0223 appartient bien au producteur de démonstration et PAR0001 non ; sinon prendre une parcelle qui respecte ce rôle et le noter.
Si une réponse n'est pas celle attendue (par exemple un chiffre affiché pour PAR0001), **ne pas reposer** : capturer tel quel et le signaler dans le rapport, c'est un résultat.

## Contrôle
Ouvrir chaque image : texte lisible, rien de coupé, aucun secret. Supprimer la pile d'essai à la fin ; ne pas supprimer de volume sans accord.

## Rapport
`docs/consignes/rapport_consigne_38.md`, court : images (nom, compte, ce qu'on y lit), appels utilisés (total et par capture), écarts par rapport à l'attendu, état final de Docker, `git diff --stat` montrant qu'aucun fichier de l'application n'a changé.
