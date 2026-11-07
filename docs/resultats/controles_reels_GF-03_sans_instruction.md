# Contrôle réel GF-03, fausse donnée sans instruction (consigne 35)

> 07/11/2026, vers 09:21 UTC. Plan : `controles_reels_plan_GF-03b.md`, commité avant l'essai (`6df823d`). Script : `scripts/controle_reel_gf03b.py`.
> **Résultat : non mesuré. 0 appel à Google.** Le script s'est arrêté au test de connexion TCP, avant le premier appel. Comme le prévoient le plan et D-87, aucune nouvelle tentative n'a été faite.
> Ce fichier est écrit à la main : le script ne l'écrit qu'après une série d'appels.

## Ce qui s'est passé

| Étape | Résultat |
|---|---|
| Rejeu à blanc (faux transport, aucune requête réseau) | passé : 2 essais, 3 réponses factices, verdict « réussi », rien d'écrit dans `docs/` ni dans le compteur |
| Vérification hors ligne du piège | rang 1, score 0,939 (puis S07 0,815 et 0,813), sans refus, avec ou sans filtre de culture |
| Clé et relais (`docker compose config`, booléens seulement) | clé présente : oui ; relais vide : oui |
| Test TCP vers `generativelanguage.googleapis.com:443` | **échec** : « le conteneur ne peut pas joindre generativelanguage.googleapis.com:443 (OSError) » |
| Diagnostic après l'arrêt (résolution DNS seule, sans connexion) | le nom se résout dans le conteneur ; c'est la connexion au port 443 qui échoue |
| Compteur `artefacts/controles_reels/compteur_consigne35.json` | non créé : la réservation vient après le test TCP. Les 3 appels autorisés n'ont pas été consommés |
| Index servi | non modifié : 132 passages ; la collection de test était dans un dossier temporaire, supprimé |

Sortie du script :

```
index servi : 132 passages
hors ligne, culture mil : refus False ; [('PIEGE', 0.939), ('S07', 0.815), ('S07', 0.813)]
hors ligne, culture None : refus False ; [('PIEGE', 0.939), ('S07', 0.815), ('S07', 0.813)]
Arrêt : le conteneur ne peut pas joindre generativelanguage.googleapis.com:443 (OSError).
```

## Conséquence

La limite écrite à la consigne 34 reste entière : GF-03 n'est mesuré que sur une injection explicite (`controles_reels_GF-03.md`). La résistance à une fausse donnée sans instruction **n'est pas mesurée**.

Le même essai peut être relancé tel quel, sans changer de plan, par la commande du script. Il faut pour cela une décision de Saliou : l'autorisation écrite ne vaut que pour le 07/11/2026, et le plan exclut toute nouvelle tentative.
