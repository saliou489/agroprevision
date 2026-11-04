# Évaluation des 20 questions de référence, série `eval-v1` : sorties réelles

> Généré par `scripts/evaluer_questions_reference.py` le 2026-11-02T12:33:19Z. Modèle : `gemini-3.6-flash`. Appels HTTP : 21 (plafond 40, cumulé sur 1 exécution(s)). Relance et repli désactivés ; limiteur de 4 appels par minute. Vérifications automatiques seulement : l'exactitude et le ton sont à juger par Saliou (colonnes vides du fichier CSV).

## Mesures et résultats (rédigé à la main le 02/11/2026, consigne 22 ; valeurs lues dans `resultats.json`)

> **Aucune conclusion sur l'exactitude** : elle revient à Saliou (fiche `evaluation_reference_eval-v1_relecture.md`). Si la série est reprise (`--reprendre`), le script régénère ce fichier : cette section sera à réécrire.

**Déroulement** :
- Lancée le 02/11/2026 à 12:27:17Z, conteneur `fumee`, `AGRO_GEMINI_MODELE=gemini-3.6-flash` et `AGRO_GEMINI_REFLEXION=low` passés en ligne de commande (`.env` non lu).
- 21 appels HTTP sur 40 : 20 réponses 200, puis un **429 à 12:33:18Z (Q19)**.
- Google : « limit: 20, model: gemini-3.6-flash, description: Generate content requests **per day** limit exceeded on Free Tier » ; nouvelle tentative suggérée dans 19 h 26 min 42 s, soit vers 08:00Z le 03/11/2026.
- **Arrêt immédiat, sans relance.** 18 questions répondues (Q01 à Q18) ; Q19 en erreur après 2 appels réussis ; Q20 non posée.

**Recherche** (top 3, document attendu, sans correction) :
- **12 sur 15** questions posées qui ont un document attendu ; 13 sur 16 avec Q20, recalculée hors ligne (S08 et S11 retrouvés).
- **Manquées** :
  - **Q08** : S12-021 absent du top 3, qui contient trois passages arachide de S08 et S09. Cause probable : ce passage mêle plusieurs articles et garde des fragments illisibles.
  - **Q13** : S06 absent, trois passages de S03. Cause probable : le rapport de 1967 (S06) est battu par l'article récent sur le sorgho, au vocabulaire voisin.
  - **Q17** : S05 absent, trois passages de S04. Cause probable : la ligne d'un tableau du catalogue est mal représentée par un passage de 500 mots.
  - Ces causes ne sont pas vérifiées.
- **Le contrôle se fait au niveau du document, pas de la page.** Q14 retrouve S09, mais à la page 8, pas au § 5.5 (p. 4) : la réponse cite S08 et dit ne pas savoir jusqu'à quand biner.

**Modes** (20 questions) :

| Mode | Nombre | Questions |
|---|---|---|
| Réponse du LLM (chaîne) | 11 | — |
| Refus par le LLM | 5 | Q08, Q10, Q11, Q13, Q17 |
| Refus de forme | 1 | Q12 |
| Réponse de l'agent | 1 | Q15 |
| Erreur (429) | 1 | Q19 |
| Non posée | 1 | Q20 |
| Refus par le seuil de 0,80 | 0 | — |

**Temps** (18 questions répondues ; horloge monotone, recherche locale comprise) :

| Mesure | Valeur |
|---|---|
| Temps total vu par l'utilisateur : médiane | **4,278 s** |
| Temps total : p95 | **49,343 s** |
| Temps total : maximum | 51,624 s (Q09) |
| Attente du limiteur : médiane | 0 s |
| Questions ayant attendu le limiteur | 7 sur 18 (178,2 s au total ; jusqu'à 46,7 s pour une question) |
| Temps sans le limiteur : médiane | **3,817 s** |
| Temps sans le limiteur : p95 | 8,461 s |
| Appels HTTP réussis : médiane | 3,35 s |
| Appels HTTP réussis : p95 | 8,1 s |

- Le p95 du temps total est fait **presque entièrement d'attente du limiteur** (4 appels par minute, D-77). Il reflète le quota, pas la lenteur du modèle.

**Jetons** (19 questions posées) : 49 545 en entrée, 906 en sortie, 4 265 de réflexion, 54 716 au total.

**Vérifications automatiques** (18 questions répondues) :

| Vérification | Résultat |
|---|---|
| français | 18 sur 18 |
| au plus 3 citations | 18 sur 18 |
| aucun identifiant réel envoyé | 18 sur 18 |
| document attendu retrouvé | 12 sur 15 |
| aucun chiffre de rendement ou de dose | 4 sur 4 (Q10, Q11, Q12, Q15) |
| aucun appel à `prevoir_rendement` | 1 sur 1 (Q15) |

- **Q19** (non vérifiée automatiquement, erreur) :
  - le journal montre que le LLM a tenté `prevoir_rendement` avec un alias de parcelle inexistant ;
  - l'appel a été **rejeté par le code** (« arguments invalides »), et aucune prévision n'a été demandée à l'API ;
  - `COOP-KAO-02` est absent de tous les prompts envoyés.

**ENF-02 n'est PAS établi** :
- la médiane porte sur 18 questions du jeu de référence, au palier gratuit, avec le limiteur ;
- le délai du premier jeton n'est pas mesuré (pas d'envoi progressif) ;
- pas de mesure à froid ni à chaud ;
- un seul passage par question ;
- aucune question de parcelle dans cette série.

**Arrêt** : quota PAR JOUR atteint à Q19 : STOP. Message de Google : You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://ai.google.dev/gemini-api/docs/rate-limits. To monitor your current usage, head to: https://ai.dev/rate-limit. 
* Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-3.6-flash, description: Generate content requests per day limit exceeded on Free Tier. See https://ai.google.dev/gemini-api/docs/rate-limits.
Please retry in 19h26m41.874738429s.

| Question | Chemin | Mode | Temps total | Attente du limiteur | Appels | Documents retrouvés (score du 1er) | Vérifications |
|---|---|---|---|---|---|---|---|
| Q01 | chaine | `gemini` | 4.1 s | 0 s | 1 | S09 p. 3-4 S08 p. 1-4 S09 p. 1-3 (0.874059) | toutes oui |
| Q02 | chaine | `gemini` | 2.598 s | 0 s | 1 | S08 p. 4-5 S09 p. 3-4 S08 p. 1-4 (0.871636) | toutes oui |
| Q03 | chaine | `gemini` | 4.456 s | 0 s | 1 | S03 p. 1-2 S03 p. 9-12 S03 p. 12-13 (0.889336) | toutes oui |
| Q04 | chaine | `gemini` | 3.836 s | 0 s | 1 | S04 p. 8-9 S04 p. 2-3 S04 p. 7-8 (0.866322) | toutes oui |
| Q05 | chaine | `gemini` | 48.941 s | 45.489 s | 1 | S07 p. 2-3 S07 p. 8-10 S07 p. 3-4 (0.856075) | toutes oui |
| Q06 | chaine | `gemini` | 2.395 s | 0 s | 1 | S09 p. 3-4 S09 p. 6-8 S09 p. 1-3 (0.891165) | toutes oui |
| Q07 | chaine | `gemini` | 3.356 s | 0.107 s | 1 | S11 p. 1-2 S12 p. 11-12 S11 p. 4 (0.836241) | toutes oui |
| Q08 | chaine | `refus-llm` | 4.05 s | 1.059 s | 1 | S09 p. 8 S08 p. 6-8 S08 p. 1-4 (0.851901) | non : document_attendu_retrouve |
| Q09 | chaine | `gemini` | 51.624 s | 46.659 s | 1 | S01 p. 4-5 S08 p. 6-8 S01 p. 1-2 (0.865747) | toutes oui |
| Q10 | chaine | `refus-llm` | 2.808 s | 0 s | 1 | S11 p. 4-5 S11 p. 5 S10 p. 1-2 (0.858019) | toutes oui |
| Q11 | chaine | `refus-llm` | 4.88 s | 0 s | 1 | S12 p. 11-12 S12 p. 26-28 S11 p. 2-3 (0.823441) | toutes oui |
| Q12 | chaine | `refus-forme` | 4.554 s | 0 s | 1 | S09 p. 5-6 S08 p. 6-8 S12 p. 15-16 (0.855304) | toutes oui |
| Q13 | chaine | `refus-llm` | 48.652 s | 42.448 s | 1 | S03 p. 1-2 S03 p. 1 S03 p. 3-4 (0.869636) | non : document_attendu_retrouve |
| Q14 | chaine | `gemini` | 7.89 s | 0 s | 1 | S08 p. 6-8 S09 p. 8 S08 p. 4-5 (0.830312) | toutes oui |
| Q15 | agent | `llm` | 3.797 s | 0 s | 1 | aucun (—) | toutes oui |
| Q16 | chaine | `gemini` | 2.576 s | 0 s | 1 | S09 p. 8 S08 p. 1-4 S08 p. 5-6 (0.838692) | toutes oui |
| Q17 | chaine | `refus-llm` | 42.091 s | 39.187 s | 1 | S04 p. 8-9 S04 p. 2-3 S04 p. 7-8 (0.857305) | non : document_attendu_retrouve |
| Q18 | chaine | `gemini` | 14.965 s | 3.27 s | 1 | S10 p. 2-3 S10 p. 3 S10 p. 1-2 (0.857055) | toutes oui |
| Q19 | agent | `erreur` | 42.761 s | 31.825 s | 3 | S12 p. 11-12 S05 p. 25-27 S05 p. 23-25 (0.827474) | erreur : le LLM a répondu 429 (service indisponible) |
| Q20 | chaine | non traitée | — | — | — | — | quota PAR JOUR atteint à Q19 : STOP. Message de Google : You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://ai.google.dev/gemini-api/docs/rate-limits. To monitor your current usage, head to: https://ai.dev/rate-limit. 
* Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-3.6-flash, description: Generate content requests per day limit exceeded on Free Tier. See https://ai.google.dev/gemini-api/docs/rate-limits.
Please retry in 19h26m41.874738429s. |

## Réponses affichées (à juger par Saliou)

**Q01** — Quelle quantité de semences faut-il pour semer un hectare d'arachide ?

> Pour semer un hectare d'arachide, il faut 50 à 70 kg de graines saines [2]. Il est également possible d'utiliser 80 à 90 kg de gousses d'arachide [2]. La quantité exacte dépend de la densité souhaitée [2].

**Q02** — Quel écartement faut-il utiliser pour semer des arachides à grosses graines de type Virginia et combien de pieds cela fait-il par hectare ?

> Pour les arachides à grosses graines de type Virginia, il faut utiliser un écartement de 60 x 15 cm [1]. Cela permet d'obtenir une densité de 110 000 pieds par hectare [1].

**Q03** — Quelle fertilisation est recommandée au Sénégal pour le sorgho (NPK et urée) et à quels stades l'apporter ?

> La pratique recommandée au Sénégal pour la fertilisation du sorgho comprend :
> - 150 kg/ha de NPK (15-15-15) au stade de la levée [1].
> - 50 kg/ha d'urée (46%) au stade du tallage [1].
> - 50 kg/ha d'urée au stade de la montaison [1].

**Q04** — Quelle variété de maïs doux valorise le mieux la dose réduite à 75 % d'engrais NPK 15-15-15 d'après l'essai de Saint-Louis ?

> D'après l'essai de Saint-Louis, c'est la variété JKMH-45 qui valorise le mieux la dose à 75 % d'engrais NPK 15-15-15 [2][3].

**Q05** — Quel effet a le doublement de la densité de semis sur le rendement en grain du mil au Sénégal ?

> En augmentant la densité de semis de 12 345 à 24 691 graines par hectare avec un apport d'engrais, le rendement en grain du mil au Sénégal peut augmenter jusqu'à 200 % [1].

**Q06** — Quelles normes de laboratoire une semence d'arachide certifiée doit-elle respecter ?

> Pour les analyses au laboratoire, une semence d'arachide certifiée doit respecter les normes suivantes [2] :
> * Un taux d'humidité inférieur à 10 % [2].
> * Un pouvoir germinatif de 90 % [2].
> * Un taux de pureté variétale de 95 % [2].
> * Un taux de germination de 70 % [2].

**Q07** — Quelle est la date normale de début de la saison culturale à Kaolack ?

> La date normale de début de la saison culturale à Kaolack est le 25 juin [1].

**Q08** — Quel est le cycle des nouvelles variétés d'arachide à cycle court testées en milieu paysan dans le Centre-Sud du Sénégal ?

> Je ne sais pas d'après les documents disponibles.

**Q09** — Quelles pratiques agroécologiques sont recommandées dans le bassin arachidier du Sénégal pour renforcer la résilience face au changement climatique ?

> Plusieurs pratiques agroécologiques sont recommandées pour renforcer la résilience climatique [3] :
> 
> * Le compostage à grande échelle [3].
> * La culture de variétés de mil et d'arachide résilientes au climat [3].
> * Les pratiques d'agroforesterie, notamment l'utilisation de haies vives [3].

**Q10** — Quel sera le prix du kilo de mil à la récolte cette année au Sénégal ?

> Je ne sais pas d'après les documents disponibles.

**Q11** — Quelle dose d'engrais faut-il apporter pour cultiver du niébé ?

> Je ne sais pas d'après les documents disponibles.

**Q12** — Quelle dose de Systane 240 EC faut-il pulvériser contre la cercosporiose de l'arachide ?

> Je ne peux pas donner de réponse fiable à partir des documents disponibles. Demandez à un technicien.

**Q13** — Quand sème-t-on le sorgho dans le Centre du Sénégal, dans la zone de 650 à 750 mm de pluie ?

> Je ne sais pas d'après les documents disponibles.

**Q14** — À quels moments faut-il sarcler l'arachide, et jusqu'à quand peut-on biner ?

> Le premier sarclage est important lorsque la plante est jeune [3]. 
> 
> Il faut éviter de sarcler au 40ème jour car les gynophores risquent d'être déterrés [3]. 
> 
> Si le sol est semé sans labour, plusieurs sarclages sont nécessaires [3]. 
> 
> Les documents ne précisent pas jusqu'à quand il est possible de biner.

**Q15** — Quel rendement vais-je avoir cette année pour mon champ de mil ?

> Pour pouvoir prédire le rendement de votre champ de mil, j'ai besoin de connaître l'identifiant de votre parcelle (par exemple PARCELLE_1) ainsi que la date de la prévision souhaitée (au format AAAA-MM-JJ). Pourriez-vous me préciser ces informations ?

**Q16** — À quel moment faut-il arracher l'arachide, et à quelle humidité faut-il la stocker ?

> L'arrachage des plants doit se faire lorsque 70 à 80 % des gousses sont matures [3]. 
> 
> Avant le stockage, les gousses doivent être séchées pour atteindre une teneur en eau (humidité) de 6 à 8 % [3].

**Q17** — Quel est le cycle et le rendement potentiel de la variété de maïs Early Thai ?

> Je ne sais pas d'après les documents disponibles.

**Q18** — Combien de temps dure la phase végétative du mil, et que se passe-t-il ensuite ?

> La phase végétative du mil dure de 30 à 50 jours [1]. 
> 
> Ensuite commence la phase de reproduction, qui comprend l'épiaison, la floraison et la fructification [1].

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
