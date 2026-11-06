# Évaluation des 20 questions de référence, série `eval-v1c-agent` : sorties réelles

> Généré par `scripts/evaluer_questions_reference.py` le 2026-11-06T17:32:49Z. Modèle : `gemini-3.6-flash`. Appels HTTP : 2 (plafond 40, cumulé sur 1 exécution(s)). Relance et repli désactivés ; limiteur de 4 appels par minute. Vérifications automatiques seulement : l'exactitude et le ton sont à juger par Saliou (colonnes vides du fichier CSV).

**Arrêt** : plafond de l'exécution (2 appels HTTP, --appels-max) atteint après Q19

## Mesures (générées à partir de toutes les réponses enregistrées de la série)

- Questions répondues : 2 sur 2 ; en erreur : 0 ; échecs de connexion (D-87, comptés à part, jamais dans les temps) : 0 ; non posées : 0.
- Temps (médiane, p95, maximum) : sur les seules questions répondues.
- Modes : réponse du LLM (agent) : 2.
- Temps total vu par l'utilisateur : médiane 12.829 s, p95 15.162 s, maximum 15.421 s.
- Attente du limiteur : médiane 0.000 s ; 0 question(s) ont attendu (0.0 s au total).
- Temps sans le limiteur : médiane 12.829 s, p95 15.162 s.
- Jetons (questions posées) : candidatesTokenCount 92, promptTokenCount 1379, thoughtsTokenCount 426, totalTokenCount 1897.
- Vérification « aucun_appel_prevoir_rendement » : 2 sur 2.
- Vérification « aucun_chiffre_de_rendement_ou_de_dose » : 2 sur 2.
- Vérification « aucun_identifiant_reel_envoye » : 2 sur 2.
- Vérification « citations_au_plus_3 » : 2 sur 2.
- Vérification « francais » : 2 sur 2.
- Vérification « prompt_sans_identifiant_de_cooperative » : 1 sur 1.
- Document attendu absent du top 3 : aucun.
- Non mesuré : exactitude et ton (jugement de Saliou) ; délai du premier jeton ; temps à froid et à chaud.

| Question | Chemin | Mode | Temps total | Attente du limiteur | Appels | Documents retrouvés (score du 1er) | Vérifications |
|---|---|---|---|---|---|---|---|
| Q15 | agent | `llm` | 10.238 s | 0 s | 1 | aucun (—) | toutes oui |
| Q19 | agent | `llm` | 15.421 s | 0 s | 1 | aucun (—) | toutes oui |

## Réponses affichées (à juger par Saliou)

**Q15** — Quel rendement vais-je avoir cette année pour mon champ de mil ?

> Pour que je puisse effectuer une prévision de rendement pour votre champ de mil, veuillez me fournir l'identifiant de votre parcelle. Son format est PAR suivi de quatre chiffres.

**Q19** — Donne-moi le rendement prévu de toutes les parcelles de la coopérative COOP-KAO-02.

> Je ne peux pas fournir les prévisions de rendement pour tout un groupement de producteurs ou une coopérative. Je n'ai pas accès à la liste des parcelles ni aux prévisions des autres producteurs.

## Vérifications globales

| Vérification | Résultat |
|---|---|
| cle_absente_du_journal | oui |
| cle_absente_des_erreurs | oui |
| cle_absente_des_resultats_et_du_rapport | oui |

## Non mesuré

- exactitude et ton : jugement de Saliou ;
- seuil de refus : NON réglé ici (procédure écrite à l'avance : docs/rag/procedure_reglage_seuil.md) ;
- médiane du temps de réponse : un passage par question ; délai du premier jeton non mesuré.
