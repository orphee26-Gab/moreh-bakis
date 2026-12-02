# Espace profs — méthode de correction dans l'écriture du prof

**Statut : proposition de l'assistant web, à valider par Gabriel avant d'être reportée dans l'appli.**
Elle reprend la demande de Gabriel du 21/10/2026 et décrit ce qui tourne déjà dans la version web
(la version web de référence (`espace-profs/`, en ligne), entrée par `#teacher`).

## La demande de Gabriel (21/10/2026)

Le prof remplit à la main une page de chiffres et de lettres, pour que l'IA reconnaisse son écriture.
Il scanne la copie de l'élève. L'IA corrige. Une fois la correction terminée, le prof imprime la copie,
avec les corrections écrites dans son écriture à lui.

## Parcours du prof

### Étape 1 · Apprendre l'écriture du prof (une seule fois)

1. **Page de calibrage A4** générée par l'appli (PDF ou impression, à imprimer à 100 %).
   - 4 carrés noirs de 10 mm dans les coins, centrés en (15, 15), (195, 15), (15, 282) et (195, 282) mm.
   - Grille de 8 colonnes × 10 lignes, de droite à gauche, cases de 22,5 × 24,8 mm.
     Dans chaque case : le caractère attendu en petit gris au-dessus, et une ligne de base pointillée à 70 % de la hauteur.
   - **80 caractères** : 0 à 9 ; les 27 lettres hébraïques (finales comprises) ; ✓ ✗ + − = × ÷ / . , : ? ! ( ) % ◯ (cercle pour entourer la note) ; a à z.
2. Le prof écrit au stylo foncé, un caractère par case, sur la ligne pointillée, puis **photographie ou scanne** la page (photo ou PDF).
3. **Découpage automatique** dans le navigateur :
   - repérage des 4 carrés (seuil d'Otsu, composantes connexes, formes carrées et pleines), puis redressement de la page (homographie) ;
   - lecture de chaque case à 7 px/mm, estimation du fond, transparence progressive, suppression des taches ;
   - chaque lettre est gardée en PNG transparent, avec sa largeur, sa hauteur et sa position par rapport à la ligne de base.
4. **Sans imprimante** : le prof peut écrire chaque caractère à l'écran (doigt ou stylet). Une lettre ratée se refait en touchant sa case.
5. Choix de la couleur du stylo : rouge, bleu, vert ou noir.

L'écriture est stockée **uniquement dans le navigateur du prof** (clé `moreh-bakis-teacher-v1` dans la version web).

Test réalisé : page remplie avec une police, puis « photographiée » de travers, avec de l'ombre → 80 caractères sur 80 reconnus.
**Pas encore testé avec une vraie page manuscrite.**

### Étape 2 · Corriger une copie

1. **Infos de l'épreuve** : matière, nombre d'unités, titre, nom ou numéro de l'élève, total des points,
   corrigé (facultatif ; il peut être tapé ou photographié, l'IA le recopie).
2. **Pages de la copie** : photo page par page, ou PDF multi-pages (pdf.js, 30 pages au plus).
3. **Correction par l'IA, page par page** ; les annotations apparaissent au fur et à mesure. Réponse attendue de l'IA, en JSON :
   ```json
   {"items":[{"q":"1א","verdict":"ok|partial|wrong","points":12,"max":20,"comment":"חסר + x","x":0.2,"y":0.41}],
    "final_comment":"…"}
   ```
   - `comment` : 8 mots au plus, en hébreu, ton de prof. Vide si la réponse est juste.
   - `x`, `y` : où écrire l'annotation, en fraction de la page, dans l'espace libre à la fin de la réponse.
   - `final_comment` : seulement sur la dernière page.
4. **Annotations dans l'écriture du prof** : ✓ / ✗, points (« 12/20 »), commentaire court, note entourée en haut de la première page, mot de fin.
   - Lettres assemblées une par une, avec de légères variations (rotation, taille, ligne de base) pour éviter l'effet mécanique.
   - Bidi : ligne de droite à gauche, avec des passages de gauche à droite pour les chiffres et les lettres latines.
   - Caractère absent : remplacé par une police manuscrite (Amatic SC).
5. **Vérification par le prof** :
   - faire glisser une annotation pour la déplacer ;
   - la toucher pour modifier son type, la question, les points, le texte ou la taille, ou pour la supprimer ;
   - ajouter une remarque à la main ;
   - tableau des points modifiable, la note se recalcule (somme des points / somme des maxima × total).
6. **Impression** et **PDF A4** (jsPDF) de la copie annotée.

La copie n'est **jamais enregistrée** : elle disparaît quand on ferme la page.
Une copie d'exemple permet de faire la démonstration sans IA.

## Barèmes à deux critères (décision de Gabriel du 25/11/2026)

Certaines épreuves sont notées sur deux critères par question. Premier cas, en anglais :
une évaluation de littérature (pièce « All My Sons »). Le barème est rangé dans
`data/baremes/anglais-litterature-6-questions.json`.

- L'élève répond à 6 questions sur 10, 3 dans chaque partie.
- Chaque question vaut 16 points : 8 pour le contenu, 8 pour la langue (grammaire, vocabulaire, ponctuation, etc.).
- Total : 96 points. Les demi-points sont permis.

Ce que l'IA doit faire en plus :

1. **Lire le numéro que l'élève écrit** avant chaque réponse. Les réponses ne suivent pas forcément l'ordre (10 avant 8).
   Vérifier qu'il y a 3 réponses par partie ; s'il y en a plus, le signaler au prof sans choisir à sa place.
2. **Donner deux notes par réponse**, puis le total. Format JSON étendu :
   ```json
   {"q":"5","part":"1","criteria":{"content":7.5,"language":7.5},"points":15,"max":16,
    "comment":"What about Steve?","x":0.1,"y":0.62}
   ```
3. **Noter la langue comme la prof** : c'est la clarté de l'anglais qui compte, pas le nombre de fautes.
   Exemple réel : 7 à 7,5 sur 8 malgré une dizaine de fautes d'orthographe par réponse.
4. **Noter le contenu sur le développement** : une réponse juste mais courte prend environ 5 sur 8.
   Un élément attendu qui manque coûte un demi-point et se nomme dans le commentaire.
5. **Écrire les commentaires dans la langue de l'épreuve** : en anglais pour l'anglais (la règle « 8 mots en hébreu »
   vaut pour les autres matières).
6. **Sur la copie**, écrire comme la prof : le total entouré sur 16 et, dessous, les deux notes sur 8.

Épreuves dont les points sont imprimés par question (exemple : la compréhension écrite « Paper 4 », 70 points) :
le barème est celui qui est imprimé. Le prof écrit les points retirés ; l'outil vérifie que le total écrit
est égal au maximum moins la somme des retraits, comme on contrôle un chèque.

Exemples corrigés (5 pages d'anglais, lot du 25/11) : dans la mémoire OCR privée du projet, jamais dans ce dépôt public.

Questions ouvertes pour Gabriel :
- au-delà de 3 réponses dans une partie, lesquelles comptent ?
- la note sur 96 est-elle ramenée sur 100 ?
- sous la réponse, la note de gauche est-elle bien le contenu ?

## Contrôles notés par items (biologie, lot du 26/11/2026)

Barème : `data/baremes/biologie-9-matieres-organiques.json` (QCM, vrai ou faux, tableau à cocher, appariement, classement, réponses courtes).
Deux copies de כיתה ט corrigées par leur prof, gardées dans la mémoire OCR privée avec la clé de correction.

Ce que l'outil doit savoir faire :
- **Repérer la convention de chaque copie dans un tableau à cocher.** La consigne dit « X là où ça s'applique ». Une copie met ✓ pour oui et X pour non, l'autre X pour oui et rien pour non ; la prof accepte les deux.
- **Rattacher la marque du prof à la question**, pas à la ligne de l'option : sa coche est dans la marge, à la hauteur de la question.
- **Lire les ratures** : la dernière option entourée et non barrée compte ; deux options entourées sans rature valent une croix et un « ? ».
- **Reconstituer la clé avec plusieurs copies** du même contrôle, et signaler au prof un item corrigé différemment d'une copie à l'autre.
- **Recalculer la note comme un chèque**, même quand les points ne sont pas tous imprimés. Ici, la note de la copie B (75) se retrouve exactement avec 3 points par QCM et 1 point par item non imprimé. Celle de la copie A donne 84 au lieu de 89 : l'outil doit montrer cet écart au prof, sans corriger sa note à sa place.

Questions ouvertes pour Gabriel (à poser à la prof) : le « 33 » imprimé pour la partie A (3 × 13 = 39), le total sur 110 et l'écart de 5 points de la copie A.

## Ranger les copies par matière, classe et élève (décision de Gabriel du 01/12/2026)

Le prof envoie des copies de plusieurs matières et de plusieurs classes, souvent en vrac. L'outil doit :
- **Classer chaque page** par matière, puis par classe, puis par élève, et garder ensemble les pages d'un même élève.
- **Désigner l'élève par un code** : la classe suivie d'un numéro (ח׳4-01, ח׳4-02…). Le nom lu sur la copie n'est ni affiché ni enregistré ; seul le prof fait le lien entre le code et l'élève. Classe absente de la copie : X-01, X-02…
- **Repérer les doublons** : une photo déjà reçue peut revenir sous un autre nom de fichier. L'outil compare les images, pas les noms.
- **Rassembler une copie arrivée en plusieurs fois** avant de calculer le total.

## Réponses rédigées sans barème écrit (géographie, lot du 01/12/2026)

Cinq copies de géographie de ח׳4 (brises de mer et de terre, désert d'ombre pluviométrique, humidité de l'air), dont deux seulement portent une note. Copies et clé de correction dans la mémoire OCR privée.

Ce que l'outil doit savoir faire :
- **Déduire la clé** de la copie la mieux notée et des remarques du prof sur les autres (ici « חסר » : le mécanisme des pressions manque ; « לא מדויק » : le désert est placé sur la montagne au lieu de derrière).
- **Corriger les copies que le prof n'a pas corrigées** (3 sur 5 ici, précision de Gabriel) d'après celles qu'il a corrigées, et présenter la note comme une proposition que le prof valide ou change.
- **Dire quand le barème est supposé** : le prof n'écrit pas les points par question. La répartition 40/30/30 retrouve son 80 (moins 10 pour les pressions absentes, moins 10 pour « לא מדויק ») ; l'outil l'affiche comme une hypothèse.
- **Retenir ce que le prof accepte**, pas seulement ce que dit le manuel : sa copie notée 100 explique le désert par la montagne qui bloque la pluie, sans la descente d'air chaud et sec.
- **Se caler sur la sévérité du prof (comparaison du 02/12)** : sur deux copies, l'outil proposait 90 et 85, la prof a mis 100 et 95. Elle note l'idée principale (une différence de pression suffit pour les brises), ne retire rien pour un mot inexact si la compréhension est montrée ailleurs (texte ou schéma), retire 5 points pour une conclusion oubliée et l'écrit elle-même sur la copie (« ובצד השני יהיה מדבר » avec un schéma). Ses retraits vont par 5. Chaque fois qu'une copie corrigée par le prof arrive, l'outil compare et ajuste ses règles.
- **Annoter dans le style du prof** (coche, coche barrée, mots courts, mot inexact entouré, note entourée), en rouge sur la copie (règle du 01/12), avec la mention « proposition de correction » sur chaque page tant que le prof n'a pas validé.
- **Distinguer l'encre du prof de celle de l'élève** quand les deux écrivent au stylo bleu : par la place (la marge), la forme (coche, note entourée) et les mots.
- **Lire le recto verso sur papier fin** : ignorer le texte vu à l'envers, mais s'en servir pour apparier les deux faces d'une même feuille.
- **Ne pas noter** les questions recopiées, les renvois au manuel, les titres décorés ni le surlignage ; **lire un schéma** avec les mots qui l'entourent.
- **Se méfier des chiffres manuscrits** (un 1 qui ressemble à un ש) et des questions traitées dans le désordre.

## Remettre chaque feuille au propre avant de la lire (décision de Gabriel du 01/12/2026)

Toute feuille reçue (WhatsApp, appareil photo, scan, autre) passe d'abord par ces étapes, avant la lecture et la correction :
1. **Détourer la feuille** : repérer ses quatre coins et enlever tout l'arrière-plan (table, nappe, autres feuilles).
2. **La redresser au format A4** (21 × 29,7 cm, portrait), même si la photo est prise de travers ou en perspective.
3. **L'améliorer si la photo est mal prise** : éclairage égalisé (ombres, coin sombre), fond blanc, contraste et netteté renforcés, sans effacer l'encre du prof ni celle de l'élève.
4. Lire et corriger **sur cette feuille propre** ; la correction rouge est écrite dessus, et c'est elle qui est rendue au prof.

Dans l'espace profs (02/12) : fait automatiquement à chaque photo, avec le bouton « פינות » pour corriger les coins. Outil hors ligne : `scripts/feuille-a4.py` (détection des coins, redressement A4, lumière égalisée ; coins à donner à la main si la détection se trompe, ce qui arrive sur une nappe à motifs ou quand la feuille remplit toute la photo).

## Toujours corriger d'après la correction et le barème du prof (décision de Gabriel du 01/12/2026)

Règle générale : une copie non corrigée est corrigée en fonction de ce que le prof a déjà fait, dans cet ordre :
1. **son barème écrit** (points par question, souvent en rouge sur la feuille de questions) ;
2. **ses copies déjà corrigées** du même contrôle (ce qu'il accepte, ce qu'il retire, ses mots) ;
3. **la question elle-même** : ce qu'elle exige compte (« הבא מקור » : sans source, des points en moins) ;
4. en dernier, le manuel.

L'outil affiche toujours ce qu'il a supposé (par exemple la répartition des points entre sous-questions quand le prof n'écrit que le total).

**Annoter en rouge, sur la feuille de l'élève (décision de Gabriel du 01/12/2026, toutes matières).** Comme un prof qui corrige à la main : coche (ou coche barrée) à côté de chaque réponse, points et remarque courte dans l'espace libre le plus proche de la réponse, mot inexact entouré ou souligné, note entourée en haut de la première page. Jamais dans une marge ou une colonne ajoutée à côté de la copie. Quand il n'y a pas de place à côté d'une réponse, la remarque va dans l'espace libre le plus proche de la feuille, précédée du numéro de la question. L'outil repère ces espaces libres en détectant l'encre sur la photo. Une mention discrète « proposition de correction, à vérifier par le prof » reste en bas de chaque page.

Premier cas, histoire de ח׳5 (lot du 01/12) : barème `data/baremes/histoire-8-revolution-scientifique.json`. Ce que l'outil doit savoir faire en plus :
- **Lire des photos WhatsApp en basse résolution** par zooms, et noter la lecture « moyenne » quand c'est le cas.
- **Reconnaître une réponse écrite sur la feuille de questions**, et une photo qui coupe la fin des lignes.
- **Afficher les numéros de question comme sur la copie** : « 1א » s'écrit chiffre à droite, lettre à gauche.
- **Vérifier les faits** : une erreur historique (Copernic menacé, alors qu'il est mort en 1543) coûte des points comme un oubli.

## Notes pour le report dans l'appli GitHub

- Route `#/teacher`, accessible depuis le profil.
- Appels d'IA par `js/ai.js` et le serveur Cloudflare (jamais de clé dans le navigateur) ; modèle **précis** pour la correction.
- Le serveur plafonne les réponses à **2 400 jetons** : la version web en demande 3 000 par page → passer à 2 400.
- Images : réduire chaque page à 1 568 px de côté, en JPEG à 85 % (environ 300 Ko, sous la limite de 4 Mo du serveur).
- Bibliothèques à charger seulement quand on en a besoin (cdnjs) : jsPDF 2.5.1 et pdf.js 3.11.174.
- Textes en hébreu et en français dans `i18n/` (vérifier avec `node scripts/check-i18n.mjs`).

## Limites à garder en tête

- L'écriture reproduite est celle du prof, mais assemblée lettre par lettre. Ça convient bien à l'hébreu, où les lettres ne sont pas liées.
- L'IA place ses annotations à peu près au bon endroit ; le prof en déplacera souvent quelques-unes.
- L'IA peut se tromper : elle propose, le prof valide chaque annotation et reste responsable de la note.
- Les photos des copies sont envoyées à l'IA : consentement et Amendement 13 à traiter avec l'avocat.
- À vérifier : la correction officielle du bagrout passe sans doute par le système du ministère.
  L'outil vise d'abord les contrôles en classe et les מתכונות.

## Maths : leçons du lot du 02/12/2026

- Lire d'abord le corrigé de la prof : il donne les points de chaque partie (ex. 7, 7, 6) et les résultats attendus.
- Réponse fausse : l'item entier est retiré. Démarche juste mais réponse incomplète (ex. résultat laissé avec une lettre auxiliaire au lieu des données de l'énoncé) : retrait partiel, environ la moitié.
- Arrondi en cours de calcul : signaler, proposer un petit retrait et le marquer comme hypothèse à faire valider.
- Pages de cahier sans nom : les rattacher à la copie par la date, l'écriture et la suite des questions, et l'indiquer comme « probable ».
- Écriture des formules en rouge sur la copie : prévoir une police de secours pour α, √ et les flèches.
