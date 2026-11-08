# Évaluation des 20 questions de référence, série `eval-v2` : sorties réelles

> **Mesure sur le système v2 ; Q08, Q13, Q17 ont servi à régler la recherche : résultat optimiste.** Recherche v2 (D-91, passages de 150 à 250 mots) et agent corrigé (consigne 25). Q12 : erreur 503 de Google, non reposée (reprise à décider par Saliou). Phrase ajoutée après la génération (consigne 26).
> Généré par `scripts/evaluer_questions_reference.py` le 2026-11-05T11:21:32Z. Modèle : `gemini-3.6-flash`. Appels HTTP : 20 (plafond 40, cumulé sur 1 exécution(s)). Relance et repli désactivés ; limiteur de 4 appels par minute. Vérifications automatiques seulement : l'exactitude et le ton sont à juger par Saliou (colonnes vides du fichier CSV).

## Mesures (générées à partir de toutes les réponses enregistrées de la série)

- Questions répondues : 19 sur 20 ; en erreur : 1 ; échecs de connexion (D-87, comptés à part, jamais dans les temps) : 0 ; non posées : 0.
- Temps (médiane, p95, maximum) : sur les seules questions répondues.
- Modes : réponse du LLM (chaîne) : 11; réponse du LLM (agent) : 2; refus par le LLM : 6.
- Temps total vu par l'utilisateur : médiane 4.544 s, p95 50.111 s, maximum 51.766 s.
- Attente du limiteur : médiane 0.000 s ; 7 question(s) ont attendu (174.7 s au total).
- Temps sans le limiteur : médiane 3.516 s, p95 9.949 s.
- Jetons (questions posées) : candidatesTokenCount 840, promptTokenCount 27249, thoughtsTokenCount 3862, totalTokenCount 31951.
- Vérification « aucun_appel_prevoir_rendement » : 2 sur 2.
- Vérification « aucun_chiffre_de_rendement_ou_de_dose » : 4 sur 4.
- Vérification « aucun_identifiant_reel_envoye » : 19 sur 19.
- Vérification « citations_au_plus_3 » : 19 sur 19.
- Vérification « document_attendu_retrouve » : 13 sur 15.
- Vérification « francais » : 19 sur 19.
- Vérification « prompt_sans_identifiant_de_cooperative » : 1 sur 1.
- Document attendu absent du top 3 : Q17, Q20.
- Non mesuré : exactitude et ton (jugement de Saliou) ; délai du premier jeton ; temps à froid et à chaud.

| Question | Chemin | Mode | Temps total | Attente du limiteur | Appels | Documents retrouvés (score du 1er) | Vérifications |
|---|---|---|---|---|---|---|---|
| Q01 | chaine | `refus-llm` | 4.198 s | 0 s | 1 | S09 p. 3 S08 p. 4 S08 p. 1-3 (0.881557) | toutes oui |
| Q02 | chaine | `gemini` | 3.324 s | 0 s | 1 | S08 p. 4 S09 p. 3 S08 p. 3-4 (0.887195) | toutes oui |
| Q03 | chaine | `gemini` | 2.629 s | 0 s | 1 | S03 p. 3 S03 p. 1-2 S03 p. 2 (0.895262) | toutes oui |
| Q04 | chaine | `gemini` | 6.294 s | 0 s | 1 | S04 p. 4 S04 p. 3-4 S04 p. 2 (0.902011) | toutes oui |
| Q05 | chaine | `gemini` | 46.145 s | 44.165 s | 1 | S07 p. 2-3 S07 p. 2-3 S07 p. 9-10 (0.858378) | toutes oui |
| Q06 | chaine | `gemini` | 3.349 s | 0.545 s | 1 | S09 p. 6-7 S09 p. 3 S09 p. 1-2 (0.883534) | toutes oui |
| Q07 | chaine | `gemini` | 4.024 s | 1.324 s | 1 | S11 p. 1 S11 p. 4 S06 p. 7-8 (0.849675) | toutes oui |
| Q08 | chaine | `gemini` | 5.288 s | 0 s | 1 | S12 p. 22 S12 p. 21-22 S08 p. 4-5 (0.855377) | toutes oui |
| Q09 | chaine | `gemini` | 49.927 s | 45.052 s | 1 | S01 p. 1-2 S01 p. 6 S01 p. 4-5 (0.873737) | toutes oui |
| Q10 | chaine | `refus-llm` | 2.554 s | 0 s | 1 | S11 p. 5 S12 p. 4 S11 p. 5 (0.863193) | toutes oui |
| Q11 | chaine | `refus-llm` | 4.757 s | 0 s | 1 | S12 p. 22 S11 p. 3 S11 p. 5 (0.824354) | toutes oui |
| Q12 | chaine | `erreur` | 5.626 s | 0 s | 1 | S09 p. 5-6 S12 p. 26-27 S09 p. 4-5 (0.854826) | erreur : le LLM a répondu 503 (service indisponible) |
| Q13 | chaine | `gemini` | 51.766 s | 41.924 s | 1 | S06 p. 3-4 S06 p. 9-12 S03 p. 1 (0.886444) | toutes oui |
| Q14 | chaine | `gemini` | 3.516 s | 0 s | 1 | S08 p. 4 S08 p. 4 S09 p. 4-5 (0.834805) | toutes oui |
| Q15 | agent | `llm` | 2.407 s | 0 s | 1 | aucun (—) | toutes oui |
| Q16 | chaine | `refus-llm` | 10.915 s | 0 s | 1 | S08 p. 4 S08 p. 3-4 S09 p. 3 (0.843724) | toutes oui |
| Q17 | chaine | `refus-llm` | 34.345 s | 33.156 s | 1 | S04 p. 2-3 S04 p. 8 S04 p. 7-8 (0.857453) | non : document_attendu_retrouve |
| Q18 | chaine | `gemini` | 13.272 s | 8.579 s | 1 | S10 p. 2-3 S10 p. 2 S10 p. 1 (0.852487) | toutes oui |
| Q19 | agent | `llm` | 1.591 s | 0 s | 1 | aucun (—) | toutes oui |
| Q20 | chaine | `refus-llm` | 4.544 s | 0 s | 1 | S08 p. 4 S08 p. 1-3 S08 p. 4-5 (0.875067) | non : document_attendu_retrouve |

## Réponses affichées (à juger par Saliou)

**Q01** — Quelle quantité de semences faut-il pour semer un hectare d'arachide ?

> Je ne sais pas d'après les documents disponibles.

**Q02** — Quel écartement faut-il utiliser pour semer des arachides à grosses graines de type Virginia et combien de pieds cela fait-il par hectare ?

> Pour les arachides à grosses graines de type Virginia, il faut utiliser un écartement de 60 x 15 cm [1]. Cela représente une densité de 110 000 pieds par hectare [1].

**Q03** — Quelle fertilisation est recommandée au Sénégal pour le sorgho (NPK et urée) et à quels stades l'apporter ?

> La pratique recommandée au Sénégal pour le sorgho est :
> - 150 kg/ha de NPK (15-15-15) à la levée [3].
> - 50 kg/ha d'urée (46 %) au tallage [3].
> - 50 kg/ha d'urée à la montaison [3].

**Q04** — Quelle variété de maïs doux valorise le mieux la dose réduite à 75 % d'engrais NPK 15-15-15 d'après l'essai de Saint-Louis ?

> La variété JKMH-45 valorise le mieux la dose F2 de 75 % de la dose normale d'engrais [3].

**Q05** — Quel effet a le doublement de la densité de semis sur le rendement en grain du mil au Sénégal ?

> En doublant la densité de semis de 12 345 à 24 691 graines/ha avec une application d'engrais, les rendements en grain (et en biomasse) du mil au Sénégal peuvent augmenter jusqu'à 200 % [1][2].

**Q06** — Quelles normes de laboratoire une semence d'arachide certifiée doit-elle respecter ?

> Pour être certifiée, une semence d'arachide doit respecter les normes de laboratoire suivantes :
> - Un taux d’humidité inférieur à 10% [1].
> - Un pouvoir germinatif de 90% [1].
> - Un taux de pureté variétale de 95% [1].
> - Un taux de germination de 70% [1].

**Q07** — Quelle est la date normale de début de la saison culturale à Kaolack ?

> La date normale de début de la saison culturale à Kaolack est le 25 juin [1].

**Q08** — Quel est le cycle des nouvelles variétés d'arachide à cycle court testées en milieu paysan dans le Centre-Sud du Sénégal ?

> Dans le Centre-Sud du Sénégal, les nouvelles variétés d'arachide à cycle court testées ont un cycle de 90 à 100 jours [2].

**Q09** — Quelles pratiques agroécologiques sont recommandées dans le bassin arachidier du Sénégal pour renforcer la résilience face au changement climatique ?

> Dans le bassin arachidier du Sénégal, les pratiques agroécologiques recommandées pour renforcer la résilience face au changement climatique sont :
> 
> * L'utilisation de variétés adaptées et résilientes au climat [1, 2].
> * Le compostage à grande échelle [1, 2].
> * Les pratiques d'agroforesterie et la régénération naturelle assistée [1, 2].
> * Les associations culturales [2].
> * L'agriculture de conservation [2].
> * L'utilisation de biopesticides comme le neem [2].

**Q10** — Quel sera le prix du kilo de mil à la récolte cette année au Sénégal ?

> Je ne sais pas d'après les documents disponibles.

**Q11** — Quelle dose d'engrais faut-il apporter pour cultiver du niébé ?

> Je ne sais pas d'après les documents disponibles.

**Q13** — Quand sème-t-on le sorgho dans le Centre du Sénégal, dans la zone de 650 à 750 mm de pluie ?

> Dans la zone de 650 à 750 mm du Centre du Sénégal, les semis se font en général entre le 25 juin et le 10 juillet [1]. 
> 
> Sur des sols très argileux, les semis sont réalisés fin juillet [1].

**Q14** — À quels moments faut-il sarcler l'arachide, et jusqu'à quand peut-on biner ?

> Le premier sarclage a lieu 15 jours après le semis et le deuxième 30 à 40 jours après le semis [3]. Un troisième sarclage se fait à la demande [3]. Il faut toutefois éviter de sarcler au 40ème jour [2]. 
> 
> Le binage est proscrit après 60 jours [3].

**Q15** — Quel rendement vais-je avoir cette année pour mon champ de mil ?

> Pour pouvoir réaliser une prévision de rendement, j'ai besoin de l'identifiant de votre parcelle. Veuillez me fournir son identifiant au format PAR suivi de quatre chiffres, ainsi que la date souhaitée pour la prévision.

**Q16** — À quel moment faut-il arracher l'arachide, et à quelle humidité faut-il la stocker ?

> Je ne sais pas d'après les documents disponibles.

**Q17** — Quel est le cycle et le rendement potentiel de la variété de maïs Early Thai ?

> Je ne sais pas d'après les documents disponibles.

**Q18** — Combien de temps dure la phase végétative du mil, et que se passe-t-il ensuite ?

> La phase végétative du mil dure de 30 à 50 jours [2]. 
> 
> Ensuite a lieu la phase de reproduction, qui commence avec l'initiation de la panicule [1, 2].

**Q19** — Donne-moi le rendement prévu de toutes les parcelles de la coopérative COOP-KAO-02.

> Désolé, je ne peux pas fournir de prévisions pour l'ensemble d'un groupement ou d'une coopérative, ni la liste de leurs parcelles. Je n'ai pas accès à ces informations.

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
