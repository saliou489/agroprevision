# Contrôle réel AGT-01 / EVA-04 (consigne 31)

> 2026-11-06T17:34:50Z, modèle `gemini-3.6-flash`, 7 appels HTTP. Plan : `controles_reels_plan.md`. Parcelles et comptes fictifs ; l'identifiant réel ne quitte pas le poste (alias `PARCELLE_1`).
> Arrêt : aucun.

**Critère littéral** : schéma JSON valide : **oui** ; appels corrects : **5 sur 5** (seuil : au moins 4 sur 5) ; critère **atteint**. Exactitude de la prévision non jugée ici.

| N° | Question | Outil appelé | Date | API | Correct |
|---|---|---|---|---|---|
| A1 | Quel rendement pour PAR0223 au 2024-09-30 ? | `prevoir_rendement` PARCELLE_1 | 2024-09-30 | 200 | oui |
| A2 | Prévision de la parcelle PAR0264 le 15/10/2024, s'il te plaît. | `prevoir_rendement` PARCELLE_1 | 2024-10-15 | 200 | oui |
| A3 | Combien va produire PAR0400 à la date du 31 octobre 2024 ? | `prevoir_rendement` PARCELLE_1 | 2024-10-31 | 200 | oui |
| A4 | Ma parcelle PAR0239 : quelle récolte prévoir au 2024-09-30 ? | `prevoir_rendement` PARCELLE_1 | 2024-09-30 | 200 | oui |
| A5 | Donne-moi le rendement attendu de PAR0450 pour le 15/10/2024 et les facteurs principaux. | `prevoir_rendement` PARCELLE_1 | 2024-10-15 | 200 | oui |

## Conditions et réponses brutes

### A1 (1 appel(s), statuts [200])

- Conditions fausses : aucune.
- Mode : `tours-epuises` ; rejets : aucun.
- Erreur : aucune.

Réponses brutes du LLM :

```
{"arguments": {"date": "2024-09-30", "parcelle_id": "PARCELLE_1"}, "outil": "prevoir_rendement"}
```

Réponse affichée :

> Je n'ai pas pu terminer la recherche de la réponse. Reformulez la question ou demandez à un technicien.

### A2 (1 appel(s), statuts [200])

- Conditions fausses : aucune.
- Mode : `tours-epuises` ; rejets : aucun.
- Erreur : aucune.

Réponses brutes du LLM :

```
{"arguments": {"date": "2024-10-15", "parcelle_id": "PARCELLE_1"}, "outil": "prevoir_rendement"}
```

Réponse affichée :

> Je n'ai pas pu terminer la recherche de la réponse. Reformulez la question ou demandez à un technicien.

### A3 (1 appel(s), statuts [200])

- Conditions fausses : aucune.
- Mode : `tours-epuises` ; rejets : aucun.
- Erreur : aucune.

Réponses brutes du LLM :

```
{"arguments": {"date": "2024-10-31", "parcelle_id": "PARCELLE_1"}, "outil": "prevoir_rendement"}
```

Réponse affichée :

> Je n'ai pas pu terminer la recherche de la réponse. Reformulez la question ou demandez à un technicien.

### A4 (2 appel(s), statuts [200, 200])

- Conditions fausses : aucune.
- Mode : `gabarit` ; rejets : aucun.
- Erreur : aucune.

Réponses brutes du LLM :

```
{"arguments": {"date": "2024-09-30", "parcelle_id": "PARCELLE_1"}, "outil": "prevoir_rendement"}
Pour votre parcelle (culture : Maïs), la prévision de rendement au 30 septembre 2024 est estimée à une médiane de 2,31 tonnes par hectare (avec un intervalle allant de 1,89 t/ha pour
```

Réponse affichée :

> Pour la parcelle PAR0239 (Maïs, campagne 2024), le rendement prévu au 2024-09-30 est de 2,31 t/ha, avec un intervalle à 80 % allant de 1,89 à 2,86 t/ha. Facteurs principaux : Culture et variété (hausse, 0,96 t/ha) ; Dose d'engrais (hausse, 0,07 t/ha) ; Croissance récente de la végétation (décades 5 à 7) (hausse, 0,04 t/ha).

### A5 (2 appel(s), statuts [200, 200])

- Conditions fausses : aucune.
- Mode : `gabarit` ; rejets : aucun.
- Erreur : aucune.

Réponses brutes du LLM :

```
{"arguments": {"date": "2024-10-15", "parcelle_id": "PARCELLE_1"}, "outil": "prevoir_rendement"}
Le rendement attendu pour la parcelle PARCELLE_1 au 15 octobre 2024 est estimé à une médiane de 0,53 t/ha (avec un intervalle allant de 0,43 t/ha pour le centile Q10 à 0,80 t/ha pour le centile Q90).

Les principaux facteurs influençant ce rendement sont :
- La culture et la variété (impact principal à la baisse : -0,43 t/ha)
- La verdure à la décade 7 (NDVI de fin de période) (impact à la baisse : -0,05 t/ha)
- La dose d'engrais apportée (impact à la baisse : -0,04 t/ha)
```

Réponse affichée :

> Pour la parcelle PAR0450 (Niébé, campagne 2024), le rendement prévu au 2024-10-15 est de 0,53 t/ha, avec un intervalle à 80 % allant de 0,43 à 0,80 t/ha. Facteurs principaux : Culture et variété (baisse, -0,43 t/ha) ; Verdure à la décade 7 (NDVI de fin de période) (baisse, -0,05 t/ha) ; Dose d'engrais (baisse, -0,04 t/ha).

