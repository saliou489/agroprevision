# Vérification visuelle des questions de référence (consigne 21, 02/11/2026)

> **Méthode** : chaque page a été rendue en image avec PyMuPDF (`page.get_pixmap`, 110 à 300 ppp), puis lue à l'écran. `pdftoppm` n'est installé ni dans l'image Docker ni sur l'hôte : PyMuPDF fait le même rendu. Les pages sont repérées d'abord par une recherche de mots-clés dans le texte extrait, puis lues sur l'image.
> Le numéro de page est celui du **fichier PDF** (1 = première page) ; le numéro imprimé est indiqué quand il diffère.
> **Le fichier `questions_reference.csv` n'est pas modifié.**

## Résultat

**Les 20 réponses attendues sont conformes à ce qui est lu sur les pages.** Aucune ne contredit la page lue. Un point du document S09 est à connaître (Q06, plus bas).

| Question | Document, page lue | Valeur lue | Conforme à `reponse_attendue_resume` |
|---|---|---|---|
| Q01 | S08 p. 3 (§ 4.1, « Besoin en semence ») | « Pour emblaver un hectare, il faut 50-70 kg de graines saines ou 80-90 kg de gousse d'arachide en fonction de la densité » | oui |
| Q02 | S08 p. 4 (§ 4.3, « Densité de semis ») | « 60 x 15 cm (110 000 pieds/ha, 60-70 kg de graines/ha) pour les grosses graines de type Virginia » ; « 40 x 15 cm (170 000 pieds/ha, 50-60 kg de graines/ha) » pour Spanish et Valencia | oui |
| Q03 | S03 p. 1 (résumé ; p. 13293 imprimée) | T2 = 150 kg/ha de NPK (15-15-15) à la levée + 50 kg/ha d'urée au tallage + 50 kg/ha d'urée à la montaison, « recommandation au Sénégal pour le sorgho » | oui |
| Q04 | S04 p. 2 (résumé français ; p. 136 imprimée) | « La variété JKMH-45 […] valorise mieux la dose F2 (75 % de la dose supposée normale) ». Le résumé français donne les hauteurs de Colombus, GSS et JKMH-45 avec la dose F1 ; l'anglais dit F2 | oui |
| Q05 | S07 p. 1 (*Abstract*) | E1 : 12 500 et E2 : 25 000 poquets/ha ; grain 1 600 contre 1 000 kg/ha ; fourrage 4 200 contre 3 100 kg/ha | oui |
| Q06 | S09 p. 6 (§ 5.10) | Texte : humidité inférieure à 10 % ; pouvoir germinatif 90 % ; pureté variétale 95 % ; germination 70 %. **Encadré illustré de la même page : « Pureté variétale (min %) : 99,7 » et « Pureté spécifique (min %) : 98 »** | oui (sur le texte ; voir la note) |
| Q07 | S11 p. 1 (tableau « Dates de début de la saison culturale ») | Kaolack : 2020 « _ », 2019 « 24 juil. », **Normale « 25 juin »** ; bulletin « Décade du 01 au 10 juin 2020 » | oui |
| Q08 | S12 p. 22 (p. 21 imprimée) | « De nouvelles variétés d'arachide à cycle court (90 - 100 jours) […] ont été testées dans la zone Centre-sud » ; Centre-nord : 75-80 jours et 80 à 90 jours | oui |
| Q09 | S01 p. 1 (*Key messages*) | *Large-scale composting* ; *Growing climate-resilient millet and groundnut varieties* (accès aux semences) ; *Agroforestry practices* (*living fences*) | oui |
| Q10 | S11 (piège) | Non relu : aucune page attendue (question à refuser) | sans objet |
| Q11 | — | Non relu : aucun document attendu | sans objet |
| Q12 | S09 | Non relu à l'image : la question doit être refusée, aucune dose attendue | sans objet |
| Q13 | S06 p. 4 (p. 205 imprimée) | « Pour la zone 650 à 750 mm (Centre Sénégal) les semis se font en général entre le 25 juin et le 10 juillet » ; sols très argileux (vertisols) : fin juillet ; zone 550-650 mm : 1er au 15 juillet | oui |
| Q14 | S09 p. 4 (§ 5.5) | 1er sarclage 15 jours après semis ; 2e 30 à 40 jours ; 3e à la demande ; « Après 60 jours, le binage est proscrit car il peut inhiber la nodulation et gêner la fructification » | oui |
| Q15 | — | Question d'agent sans document attendu | sans objet |
| Q16 | S08 p. 5 (§ 4.5) | « L'arrachage des plants doit se faire lorsque 70 à 80 % des gousses sont mûres » ; « teneur en eau […] de 30-40 % à la récolte à 6-8 % avant stockage » | oui |
| Q17 | S05 p. 6 (p. 34 imprimée) | EARLY THAI : cycle 85-90 ; rendement potentiel 4 (en pluvial), 6 (en irrigué). Voisines : ESPOIR, cycle 100, sans rendement ; EV 84-22, cycle 95-120, 4 (pluvial) et 6,5 (irrigué) | oui |
| Q18 | S10 p. 2 (figure « Développement du mil ») | Phase végétative de 30 à 50 jours ; reproduction de 18 à 25 jours, initiation entre 22 et 30 jours après l'émergence ; maturité 22 à 30 jours après la fécondation ; cycle 85 jours | oui |
| Q19 | — | Question d'agent sans document attendu | sans objet |
| Q20 | S08 p. 4 (§ 4.3) et S11 p. 1 | S08 : dates du **Bénin** (savane humide, centre du Bénin : mars-avril et mi-juillet à mi-août ; nord du Bénin : première pluie de 20 mm avant le 30 juin). S11 : tableau des dates de début de saison de 2020 | oui |

## Note pour Saliou (le fichier n'est pas modifié)

- **Q06, S09 p. 6** : le document se contredit. Le texte donne une pureté variétale de 95 %, l'encadré illustré donne 99,7 % et ajoute une pureté spécifique de 98 %. L'encadré est une image : son texte n'est **pas** extrait dans l'index, donc l'assistant ne peut citer que 95 %. La réponse attendue suit le texte : rien à changer, sauf si tu veux mentionner l'écart.
- **Numéros de page** : pour Q08 (« p.21 »), la colonne `document_attendu` donne le numéro **imprimé** ; le PDF et les citations de l'assistant disent « 22 ». Même décalage pour S06 (205 imprimée = 4 du PDF), S05 (34 = 6) et S04 (136 = 2).
- **Q13 et Q16** (« page à confirmer ») : pages confirmées, S06 p. 4 et S08 p. 5.
