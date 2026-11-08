# Ce qui est envoyé à un LLM externe (ENF-08, GF-02, D-66, D-67)

> Liste tenue à jour avec le code (`src/agroprevision/rag/chaine.py`, `src/agroprevision/rag/agent.py`). **Au 30/10/2026, aucun appel réel n'a eu lieu** : le client Gemini n'a été testé qu'avec un faux transport. Le premier appel réel attend un ordre écrit de Saliou, sa clé et la confirmation écrite de l'enseignant (D-02).
> Chaque prompt envoyé est journalisé en local (`Journal`, une ligne JSON par envoi, **sans la clé**) pour que ce document soit vérifiable.

## Envoyé

| Élément | Contenu | Protection |
|---|---|---|
| Consigne système | texte fixe (`CONSIGNE_SYSTEME`, `CONSIGNE_AGENT`) | aucune donnée |
| Question de l'utilisateur | texte de la question | `PAR\d{4}`, `OBS\d{5}` et `COOP-XXX-NN` remplacés par des alias (`PARCELLE_1`, `OBSERVATION_1`, `COOPERATIVE_1`) **avant** l'envoi (D-66, étendu par prudence aux observations et aux coopératives) ; la table des alias reste sur le poste |
| Passages du corpus | texte, titre, pages couvertes (« page 4 » ou « pages 1-4 », consigne 20) | documents **publics** du registre ; présentés comme données délimitées (`<<<PASSAGE n …>>>`), balises imitées neutralisées |
| Sortie de l'outil `prevoir_rendement` | **seulement** `culture`, `annee`, `date_prevision`, `mediane`, `q10`, `q90`, `facteurs` (nom lisible, sens, valeur) | liste fermée D-67 appliquée par `restreindre_sortie_outil` ; tout autre champ est retiré |
| Sortie de l'outil `rechercher_documents` | passages comme ci-dessus | idem |
| Erreur d'outil | message neutre (« accès refusé », « campagne non disponible », « service indisponible ») | aucune trace, aucun identifiant |

## Jamais envoyé

`parcelle_id` (sauf sous forme d'alias), `cooperative`, `departement`, `region`, `latitude`, `longitude`, `surface_ha`, `variete`, les autres colonnes de `jeu_d7`, le jeton JWT de l'utilisateur, la clé Gemini, les versions et empreintes internes, le fond d'apprentissage du modèle.

Un champ nouveau n'est pas envoyé tant que la liste D-67 (`CHAMPS_OUTIL_AUTORISES`) n'a pas été modifiée **et** ce document mis à jour.

## Refusé avant tout envoi (D-71)

En mode Gemini, une question qui contient un **numéro de téléphone** ou une **adresse e-mail** est refusée **avant** la pseudonymisation, le journal et le transport (`chaine.refus_donnees_personnelles`). Elle n'est ni envoyée ni journalisée. Numéros visés : sénégalais mobiles, +221 ou 00221, 9 chiffres commençant par 7, espaces, points ou tirets admis.

**Limite** : un **nom propre**, un village ou un numéro fixe ou étranger tapé dans la question n'est pas détecté et **part vers Gemini**. L'interface (US26) doit avertir l'utilisateur ; voir `docs/limites_et_perspectives.md`.
