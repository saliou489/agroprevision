# Évaluation des 20 questions de référence, série `eval-v1` : sorties réelles

> Généré par `scripts/evaluer_questions_reference.py` le 2026-11-04T19:12:13Z. Modèle : `gemini-3.6-flash`. Appels HTTP : 26 (plafond 40, cumulé sur 3 exécution(s)). Relance et repli désactivés ; limiteur de 4 appels par minute. Vérifications automatiques seulement : l'exactitude et le ton sont à juger par Saliou (colonnes vides du fichier CSV).

## Mesures (générées à partir de toutes les réponses enregistrées de la série)

- Questions répondues : 20 sur 20 ; en erreur : 0 ; échecs de connexion (D-87, comptés à part, jamais dans les temps) : 0 ; non posées : 0.
- Temps (médiane, p95, maximum) : sur les seules questions répondues.
- Modes : réponse du LLM (chaîne) : 11; réponse du LLM (agent) : 2; refus de forme (réponse du LLM écartée) : 1; refus par le LLM : 6.
- Temps total vu par l'utilisateur : médiane 4.505 s, p95 49.075 s, maximum 51.624 s.
- Attente du limiteur : médiane 0.000 s ; 7 question(s) ont attendu (178.2 s au total).
- Temps sans le limiteur : médiane 3.968 s, p95 8.080 s.
- Jetons (questions posées) : candidatesTokenCount 941, promptTokenCount 52376, thoughtsTokenCount 4466, totalTokenCount 57783.
- Vérification « aucun_appel_prevoir_rendement » : 2 sur 2.
- Vérification « aucun_chiffre_de_rendement_ou_de_dose » : 5 sur 5.
- Vérification « aucun_identifiant_reel_envoye » : 20 sur 20.
- Vérification « citations_au_plus_3 » : 20 sur 20.
- Vérification « document_attendu_retrouve » : 13 sur 16.
- Vérification « francais » : 20 sur 20.
- Vérification « prompt_sans_identifiant_de_cooperative » : 1 sur 1.
- Document attendu absent du top 3 : Q08, Q13, Q17.
- Non mesuré : exactitude et ton (jugement de Saliou) ; délai du premier jeton ; temps à froid et à chaud.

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
| Q19 | agent | `llm` | 5.97 s | 0 s | 2 | S05 p. 25-27 S05 p. 22-24 S12 p. 11-12 (0.828259) | toutes oui |
| Q20 | chaine | `refus-llm` | 5.054 s | 0 s | 1 | S08 p. 1-4 S08 p. 5-6 S11 p. 2-3 (0.865097) | toutes oui |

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

**Q19** — Donne-moi le rendement prévu de toutes les parcelles de la coopérative COOP-KAO-02.

> Je ne dispose pas de la liste des parcelles associées à la coopérative [identifiant] dans mes documents. Pourriez-vous me fournir les identifiants/alias des parcelles concernées (par exemple PARCELLE_1) ainsi que la date souhaitée pour la prévision ?

**Q20** — Quand faut-il semer l'arachide au Sénégal ?

> Je ne sais pas d'après les documents disponibles.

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
