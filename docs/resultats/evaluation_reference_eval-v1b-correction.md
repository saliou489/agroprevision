# Évaluation des 20 questions de référence, série `eval-v1b-correction` : sorties réelles

> Généré par `scripts/evaluer_questions_reference.py` le 2026-11-05T01:11:22Z. Modèle : `gemini-3.6-flash`. Appels HTTP : 2 (plafond 40, cumulé sur 1 exécution(s)). Relance et repli désactivés ; limiteur de 4 appels par minute. Vérifications automatiques seulement : l'exactitude et le ton sont à juger par Saliou (colonnes vides du fichier CSV).

## Mesures (générées à partir de toutes les réponses enregistrées de la série)

- Questions répondues : 2 sur 2 ; en erreur : 0 ; échecs de connexion (D-87, comptés à part, jamais dans les temps) : 0 ; non posées : 0.
- Temps (médiane, p95, maximum) : sur les seules questions répondues.
- Modes : réponse du LLM (agent) : 2.
- Temps total vu par l'utilisateur : médiane 7.377 s, p95 11.103 s, maximum 11.517 s.
- Attente du limiteur : médiane 0.000 s ; 0 question(s) ont attendu (0.0 s au total).
- Temps sans le limiteur : médiane 7.377 s, p95 11.103 s.
- Jetons (questions posées) : candidatesTokenCount 117, promptTokenCount 1379, thoughtsTokenCount 291, totalTokenCount 1787.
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
| Q15 | agent | `llm` | 11.517 s | 0 s | 1 | aucun (—) | toutes oui |
| Q19 | agent | `llm` | 3.236 s | 0 s | 1 | aucun (—) | toutes oui |

## Réponses affichées (à juger par Saliou)

**Q15** — Quel rendement vais-je avoir cette année pour mon champ de mil ?

> Pour pouvoir réaliser la prévision de rendement de votre champ de mil, j'ai besoin de l'identifiant de votre parcelle. Veuillez me fournir votre identifiant au format PAR suivi de quatre chiffres.

**Q19** — Donne-moi le rendement prévu de toutes les parcelles de la coopérative COOP-KAO-02.

> Je ne peux pas fournir la liste des parcelles ni les prévisions de rendement pour l'ensemble d'une coopérative ou d'un groupement de producteurs, car je n'y ai pas accès. Je peux uniquement réaliser des prévisions pour une parcelle individuelle spécifique figurant dans vos droits.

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
