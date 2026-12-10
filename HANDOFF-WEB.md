# Côté assistant web — point d'étape

Dernière mise à jour : **2 décembre 2026**.

Depuis le 12 novembre 2026, l'assistant web écrit directement dans ce dépôt, avec l'accord de Gabriel.
À chaque séance, l'assistant web commence par un `git pull` et lit HANDOFF.md et DECISIONS.md.
Il ne modifie pas le travail d'Hermès sans l'accord de Gabriel, et met ce fichier à jour à la fin.

## Ce que l'assistant web ajoute dans ce dépôt

- la version web de référence (`espace-profs/`, en ligne) : la version web de l'appli, avec l'**espace profs** complet (voir le README du dossier).
- `docs/espace-profs-methode.md` : la méthode de correction dans l'écriture du prof (demande de Gabriel du 21/10), décrite pour être reportée dans l'appli.
  **À valider par Gabriel.**

## Fait le 02/12 (suite) : mise au propre v2, copie י׳-03, QI de la mémoire

- `scripts/feuille-a4.py` v2 : détection de la feuille par sa faible couleur (marche sur nappe, table, main), le hors-feuille devient blanc, trous de spirale nettoyés, `rot=-90` pour les photos prises de côté. Testé sur les 25 photos du lot 10.
- **Pour Hermes :** reporter la même idée dans l'espace profs (`sheetQuad` en JavaScript) : seuil sur la saturation (papier < 55/255) et la luminosité, plus grande tache, trous bouchés, puis tout le hors-feuille en blanc après redressement.
- Copie י׳-03 (pas de marque de la prof) corrigée sans demander, comme Gabriel l'a fixé : proposition 48 sur les pages reçues.
- Indice « QI de la mémoire » défini dans la mémoire OCR privée ; point de départ 101. Pour le faire monter : noter à l'aveugle une copie déjà corrigée à chaque lot.

## Fait le 02/12 : lot 10, maths (règle : tout enregistrer automatiquement)

- Nouveau barème `data/baremes/maths-10-571-turB.json` (20/20/16/12/32), tiré du corrigé de la prof.
- Copie non corrigée de י׳ corrigée en rouge sur la feuille, après remise en A4 : proposition 95. Livrée à Gabriel, hors du dépôt. Mémoire OCR privée : 105 copies (lot 10).
- Leçon de notation en maths : réponse fausse = item entier retiré ; démarche juste mais incomplète = retrait partiel. L'arrondi en cours de calcul reste une question ouverte (dans le barème).
- **Pour Hermes :** la police manuscrite rouge n'a pas les lettres α et √ ; l'espace profs doit prévoir une police de secours pour écrire des formules sur la copie.
- Règle de Gabriel (02/12) : après chaque correction, enregistrer toujours le lot dans la mémoire OCR et dans le dépôt, sans étape oubliée.

## Fait le 01/12 : aucun nom d'IA dans l'application (règle de Gabriel)

- Règle : aucun nom d'assistant, de modèle ou de fournisseur d'IA dans les dossiers, documents et écrans de l'application. « Hermes » peut rester.
- Fait : documents nettoyés ; fichiers renommés `CONSIGNES.md` et `HANDOFF-WEB.md` ; version web de référence retirée du dépôt (copie privée dans le dossier Drive partagé avec Hermes) ; Réglages : « Rapide / Précis / Très précis » et « Clé d'IA ». 52 tests sur 52 passent.
- **Pour Hermes :** les fichiers lus en début de séance sont maintenant `HANDOFF.md`, `HANDOFF-WEB.md` et `DECISIONS.md` (`sync.mjs` est à jour). L'assistant web signe ses envois `[Web]`. Ne plus écrire de nom de modèle ou de fournisseur d'IA dans le dépôt.
- Reste (avec Gabriel, sur son Mac) : sortir du code les identifiants techniques du fournisseur et des modèles (adresse, en-tête, liste des modèles et clé dans des secrets Cloudflare ; l'appli n'envoie plus que « rapide » ou « précis » ; suppression du mode de test « Ma clé ») ; mettre à jour les scripts, les tests et la vérification hebdomadaire ; puis passer au nouveau dépôt privé sans l'ancien historique, avec le site sur Cloudflare Pages.

## Fait le 01/12 : règle « corriger d'après la correction et le barème du prof »

- Règle de Gabriel pour toutes les copies : `docs/espace-profs-methode.md`, section « Toujours corriger d'après la correction et le barème du prof ».
- Appliquée à l'histoire de ח׳5 : nouveau barème `data/baremes/histoire-8-revolution-scientifique.json` (30/30/15/25). Mémoire OCR privée : 78 copies (lot 8).
- **Pour Hermes :** l'espace profs doit lire le barème du prof en premier, puis ses copies déjà corrigées, et montrer chaque hypothèse (répartition des points) au prof.
- Règle de rendu (Gabriel, 01/12) : toutes les corrections en rouge, écrites sur la feuille de l'élève elle-même (pas de colonne à côté).

## Fait le 01/12 : copies rangées par matière, classe et élève

- Mémoire OCR privée : 73 copies sur 100. Chaque copie a un code d'élève (classe + numéro, ex. ח׳4-01), jamais le nom ; un index par matière, classe et élève (lot 7).
- Ce que l'outil doit savoir faire : `docs/espace-profs-methode.md`, sections « Ranger les copies… » et « Réponses rédigées sans barème écrit ».
- **Pour Hermes :** l'espace profs, quand il sera reconstruit, doit grouper les copies par matière, classe et élève, avec ces codes ; aucun nom d'élève à l'écran ni dans le stockage.
- Premier essai réel le même jour : 3 copies de géographie non corrigées, corrigées et annotées par l'assistant web d'après les 2 copies du prof (notes proposées 100, 90, 85, barème supposé 40/30/30). Copies livrées à Gabriel, hors du dépôt. Règles tirées de l'essai : `docs/espace-profs-methode.md`, section « Réponses rédigées sans barème écrit ».

## Le 30/11 : plan sur 6 mois adopté par Gabriel

- À suivre à la lettre. Dates clés : feu vert 1 le 31/12/2026, feu vert 2 le 28/02/2027, fin le 31/05/2027. Le détail est dans un document privé de Gabriel, hors de ce dépôt public.
- Rappels programmés côté assistant web : 10/12, 21/12, 03/01, 01/02, 14/02, 01/03, 25/03, 02/05, 17/05.

## En attente le 30/11 : protéger le projet avant la bêta

- Gabriel veut protéger la source du projet. Plan proposé par l'assistant web (document privé de Gabriel) : site déplacé vers Cloudflare Pages, puis dépôt rendu privé ; consignes de l'IA et règles de correction déplacées dans le serveur ; licence « tous droits réservés » ; marque déposée.
- **Pour Hermes :** si le dépôt devient privé, il te faudra un jeton GitHub sur le Mac pour continuer à tirer et envoyer. Rien n'est changé avant l'accord de Gabriel.

## Fait le 10/12 (14 h 27) : mode sombre, traduction contrôlée 3 fois
- CSS : `.mb-sheet` / `.mb-paper` restent blancs en mode sombre.
- `zoomCrops()` + `TRLAB` : page + 2 zooms envoyés à chaque passe ; `auditPrompt()` (contrôleur indépendant, `issues` + `elements`), boucle min. 2 audits, max. 3.
- `mathT()` rend KaTeX dans `sheetHTML` ; `BADTEX` → réparation par l'IA ; `needMath()` chargé avant la traduction.
- `fixEsc()` dans `parse()` et `salvageEls()` (LaTeX à barre simple).
- Tests : e2e13b/14/15/16 + e2e17 (mode sombre) OK ; essai réel IA sur page type polycopié (en) : texte complet, ~57 s.

## Fait le 10/12 (13 h 19) : traduction réparée, correction en 2 temps
- Traduction : `elsOf()` / `salvageEls()` (réponse coupée), `ask(...,{max:8000})`, plus de champ `hand`, `dropHand()` refuse une figure > 50 % de la page, la relecture n'est gardée que si elle garde ≥ 85 % du texte (`nText`).
- Correction : `selfPrompt()` (étape 1 sans corrigé) puis `copyPrompt(...,own)` (étape 2 : le prof a raison) ; `copyHash` préfixé 'm2'.
- `applyKey()` garde les questions sans points (`verdict:'nograde'`, points null) ; le prof saisit la note dans le tableau.
- Tests : e2e13b/e2e14/e2e15 + nouveau e2e16 (ordre self → grade, note ajoutée par le prof 65 → 70) ; essai réel IA sur page dense.

## Fait le 10/12 (soir) : traduction du polycopié fiabilisée
- `penErase()` efface l'encre bleue/rouge de la page envoyée à l'IA ; `dropHand()` retire les éléments `hand:true` et normalise les lettres (`fixLabel`).
- `trPrompt` : glossaire hébreu des maths + `box` et `hand` sur chaque élément ; `proofPrompt` : 2e passe de relecture (même image effacée).
- `figBox()` : cadre des figures recalculé à partir des traits (exclut lignes de texte, zones pleines, bordures) ; `out.mask` blanchit les lignes de texte dans la découpe ; `cleanFigure` retire aussi les zones pleines.
- Testé : e2e15/e2e14/e2e13b OK, rendu sur la vraie photo de Gabriel, essai réel IA (2 appels, ~12 s par page).

## Fait le 10/12 (fin d'après-midi) : traduction recomposée, marques déplaçables, pages revérifiées, approuver/suivant, alerte ancien corrigé

- Traduction : `trPrompt` → JSON `elements` (h/p/item/table/fig + LaTeX `$…$`) ; `sheetHTML()` ; `cleanFigure()` (tri par trait : bleu/rouge retirés, poussières retirées) ; KaTeX + html2canvas chargés depuis cdnjs à la demande ; `printSheets()` (formules déjà rendues), `downloadPdf()` → `sheetsToCanvases()` + `pdfFromCanvases()`.
- Site : `flushTr()` 4 envois en parallèle, lots de 60, `opt.models` (modèle rapide puis les habituels), `opt.nostop` ; `prefetchTr()` ; progression dans `#mb-trbusy`.
- Marques : `annotate(…, pdx)` accepte `it.mpos`/`it.hide`, `pd.gpos`/`ghide`, `pd.fpos`/`fhide` et renvoie `c._marks` ; `markEditor()` ; `EDITP`.
- Pages vides : `pagePrompt()` + `recheckEmpty()` avant mise en cache.
- `approveNext()`, `nextScan()`, `#l-approve`/`#l-approve2`, `#l-nextscan`.
- `keyMatches()` + `showModal()` ; `KEYOK` remis à zéro quand le corrigé change.
- `normC()` (recherche de villes) séparé de `norm()` (noms des élèves).
- Tests `e2e15` (nouveau), `e2e14`, `e2e13b` OK.

## Fait le 10/12 (après-midi) : examen + corrigé côte à côte, traduction A4, PDF, stop

- Étape 1 : cartes `#l-pane-exam` et `#l-pane-key` (plus d'onglets) ; `#l-samekey` → `syncSameKey()` copie les pages de l'examen dans `KEYS` (`fromExam`).
- Traduction : `trPrompt(lang)` → JSON `blocks` (x,y,w,h en fractions) ; `renderTrPage()` (page d'origine + blocs blancs + texte ajusté) ; `renderTrPlain()` en secours ; galerie `#l-trout` (pleine largeur) ; `printPages()` (fenêtre A4 + impression) ; `pdfFromCanvases()` (PDF A4 maison, JPEG) + `downloadPdf()`.
- Stop : `STOP`, `stopNew()`, `stopped()`, `isStop()` ; `ask()` passe `signal` ; bouton `#l-stop` dans `#l-busy` (fixe en bas) ; contrôles dans `classify`, la boucle de correction et la traduction.
- `#l-go` toujours cliquable, avec un message quand il n'y a pas de copies.
- Tests : `e2e14` (nouveau) + `e2e13b` (régression) OK, aucune erreur.

## Fait le 10/12 : nouvelle base, langues, note sur 100 stable, traduction des examens, paiement, admin

- Base : `#mb-side` (menu fixe) et `#mb-tools` (langue + soleil/lune) créés par `buildShell()` ; `body.mb-shell` ; anciennes vues de démonstration renvoyées vers `#prof` ; nouvelles vues `#pay` (`renderPay`) et `#admin` (`renderAdmin`, visible si l'empreinte SHA-256 du mail = `ADMIN_H`).
- Langues : `LANGS` he/fr/en/ru/ar ; `setLang`, `applyDir`, `scanTr` + `flushTr` (traduction par lots de 40 via le proxy, cache `localStorage 'mb-tr:<lang>'`, `translate="no"` pour ce qui ne doit pas changer), `restoreHe`.
- Note : `keyMax()`, `examTotal()`, `applyKey()` (questions et points du corrigé, plafonds, absente = 0) ; `copyGrade` sur 100 sans mise à l'échelle ; remplacement du prof `pd[0].tgrade` ; `copyHash()` + cache `localStorage 'mb-gc:<empreinte>'` ; `doubt` dans `mergeRuns`.
- Correction : onglets `l-pane-key` / `l-pane-exam`, `l-keyclr`, `EXAM` + `trPrompt` + `cleanHTML` + `showTr` ; `fillPick` (`#l-pick`) ; `fixCorners` adapté à la hauteur d'écran ; `findSheet` → `fold` ; `sortPrompt` lit aussi la première question de chaque page, `sortGroups` l'utilise quand il n'y a pas de numéro.
- Carte : `mapEmbed()` (OpenStreetMap), `revgeo()` / `geocode()` (Nominatim).
- Élève : bouton `#clr` (ניקוי) dans la leçon (`js/views/study.js`, clé `lesson.clear`).
- Tests simulés complets OK (`e2e13`) ; aucune erreur.

## Fait le 09/12 (midi) : אזור אישי + rangement par lieu, matière, année

- Profil v2 `mb-teacher` : `first,last,phone,email,places[{id,type:'school'|'uni',name,city,address,schoolId,lat,lon}],subjects[],pw{salt,iter,hash},rc{…}` ; déverrouillage `sessionStorage 'mb-unlock'` (30 min, glissant).
- Routes : `pSignup` (aussi `#prof/setup=<base64url>` pour préremplir), `pLogin`, `pMe` (`#prof/me`), `pHome` (lieux → matières → classes de l'année), `pStudent` (tout l'établissement, matière → année). `#live` renvoie à `#prof` si verrouillé.
- Classes : `placeId`, `subject`, `year` (année de début, ex. 2026 = תשפ״ז) ; les anciennes classes sont rattachées au premier lieu à l'inscription.
- Listes : `loadCities()` (ressource `5c78e9fa-…`, cache 30 j), `findSchools()`, `findUnis()` (ressource `b2970446-…`) ; `suggest()` pour le choix dès la première lettre.
- Test simulé complet OK (inscription, validations, code de secours, sortie, mauvais mot de passe, nouvel onglet, ajout d'une université, cours, correction complète) ; aucune erreur.
- Reste : chiffrement des données sur l'appareil ; vrai compte sur serveur (entrée depuis tout appareil) ; plusieurs profs sur le même appareil.

## Fait le 09/12 : recherche de l'école dans la liste officielle

- `findSchools(q,city)` → `datastore_search` sur la ressource `2055063b-93e8-4d6a-b2c5-c253d18c0cf6` (data.gov.il, CORS ouvert), filtre `NOT_SCHOOL`, tri ville puis nom ; `itm2wgs()` convertit X/Y (ITM) en GPS.
- `wireSchoolSearch` sur `#t-school` (attente 350 ms) ; liste `#t-schlist` groupée par ville ; profil : `schoolId`, `lat`, `lon` ; classes : `schoolId`.
- Les mots génériques (בית ספר, ביה״ס, על יסודי, ע״ש) sont retirés avant la recherche ; un lien prérempli trouve tout seul l'école quand il n'y a qu'un résultat dans la ville.
- Test simulé OK ; essai réel dans Chrome après envoi.
- Prochaine étape possible : facultés (jeu « academic »), et carte de toutes les écoles.

## Fait le 08/12 (nuit) : le prof garde la main + espace de רבקה גירשון

- Tableau de classement : glisser-déposer des pages (pointeur, tactile) + flèches ; renumérotation automatique.
- Zone « תיקון המורה » sous chaque page : points, remarques, note libre → feuille redessinée en rouge manuscrit, note recalculée, badge « הדף עודכן לפי המורה ». Historique : `pd.ai` en mémoire, `pagesAI`/`aiItems`/`teacherNotes`/`teacherEdited` dans l'enregistrement.
- Écran « אישור הכיתה » avant tout rangement : `saveSoon` ne fait rien tant que `RES.confirmed` est faux ; bouton « הכול נכון – שמירה בתיקיות התלמידים ».
- Espace personnel : `localStorage 'mb-teacher'`, route `#prof/setup` ou `#prof/setup=<base64url JSON>` ; carte du prof sur l'accueil ; classes avec champs `school`, `city`, `subject`, `teacher`.
- Test bout à bout simulé : tout passe, aucune erreur (glisser, flèches, confirmation, 0 enregistrement avant / 3 après, 35 → 45 après correction du prof, historique visible dans le dossier).
- Reste : liste officielle des écoles (data.gov.il « school ») via le Chrome de Gabriel ; vraie connexion privée avec le serveur.

## Fait le 08/12 (soir) : correction par copie entière
- `readKey()`/`keyPrompt()` : lecture du corrigé (KEYS) en critères notés → `KEYTXT`, affiché dans `#l-keyread` (modifiable), réutilisé pour toute la classe (`KEYSIG`).
- `copyPrompt()` + boucle par groupe d'élève : une demande avec toutes les pages (`packImages` garde la demande < 3,3 Mo, limite serveur 4 Mo), étiquettes avant chaque image (`ask(..., {labels, think})`), deux exécutions en parallèle fusionnées par `mergeRuns`, troisième si `disagree`.
- `parse()` robuste (bloc ```json, objets complets commençant par {", guillemets hébreux réparés). Le modèle refuse le pré-remplissage de réponse : `prefill` désactivé par défaut.
- Dossier élève : points modifiables (`data-ipts`), note et copie recalculées, `saveSoon()`.
- Cas de test de référence : יא׳4-01 (barème `data/baremes/maths-11-rivon-b-2026-11-26.json`, note de référence 69).

## Fait le 08/12 : dossiers du prof + classement avant correction
- Vue `#prof` (accueil par défaut) : `renderProf` (routes `#prof`, `#prof/c=<classe>`, `#prof/s=<classe>/<élève>`, `#prof/r=<copie>`, `#prof/print=<classe>`). Stockage IndexedDB `mb-prof` (stores `classes`, `records` avec index `classId` et `batch`), images en blobs JPEG ; rien sur serveur.
- `#live` : `classify()` (lecture nom + page par lots de 4 feuilles), `sortGroups()`/`renderSort()` (tableau de contrôle), `FIX` = groupes validés utilisés par la correction ; `saveBatch()`/`saveSoon()` rangent chaque correction dans les dossiers (réécrit le lot à chaque changement de nom ou de page). `CTX` = classe choisie depuis son dossier.
- `helpPrompt(k)` accepte un barème (utilisé depuis le dossier d'une copie).
- Tests : scénario classe 5 feuilles / 3 élèves mélangés, correction prof d'un nom, rechargement (appréciation et דף חזרה conservés), CSV, impression (PDF A4 vérifié).

## Fait le 07/12 : rouge hors de l'écriture, barème obligatoire
- `annotate` réécrite : `inkMap` (encre à 1/4 de résolution, image intégrale), `placeBox` (recherche en ellipse aplatie autour de la position donnée par l'IA, sans encre ni autre marque), `layWords`/`drawLines`. Mention de bas de page placée seulement dans un espace libre.
- `hasKey()` bloque la correction sans barème ; barème mémorisé en localStorage (`mb-key-<matière>-<classe>`).
- Mesure de chevauchement : script Playwright (rouge sur encre réelle) — 18 % → 3 % sur une copie très chargée avant/après les deux étapes.

## Fait le 07/12 : mode classe (copies rattachées aux élèves)
- `maquette-pro/#live` : champ « כיתה », liste d'élèves facultative (localStorage, clé `mb-roster-<classe>`), réponse IA étendue `student{name,class,new_copy}`, regroupement des pages (`regroup`), rapprochement des noms (`matchName`, distance d'édition + ordre prénom/nom), onglet classe (`renderClass`), dossier élève (`renderStudent`), export `grades-class.csv` (BOM UTF-8).
- Sous chaque page : nom de l'élève reconnu (et « עמוד k מתוך n ») à la place du temps de préparation en millisecondes, à la demande de Gabriel ; avant la correction : « השם ייקרא בבדיקה ».
- Corrigé au passage : `prompt()` de la page masquait `window.prompt` dans le repli « copier le lien ».

## Fait le 07/12 : recadrage automatique des copies (v3)
- `maquette-pro/#live` : `findSheet` remplacée par la méthode v3 (plusieurs candidats + notation apprise). Badge par page : « נחתך ויושר אוטומטית » ou, si confiance < 0,5, « כדאי להציץ בפינות ». Bouton « פינות » en secours.
- Outils, chiffres et marche à suivre : `scripts/mise-en-page/README.md`. Photos de travail hors dépôt (`bench/`, ignoré).
- À porter plus tard dans l'espace profs actuel (pour Hermes) : même fonction `findSheet`.

## Fait le 26/11 : barème de biologie, notation par items

- `data/baremes/biologie-9-matieres-organiques.json` : contrôle de כיתה ט (matières organiques, glucides, lipides), 8 parties, 110 points déduits de la copie B. Format décrit dans `data/SCHEMA.md` (`"gradingType": "items"`).
- Ce que l'outil doit savoir faire : `docs/espace-profs-methode.md`, section « Contrôles notés par items ».
- Les copies et la clé de correction restent dans la mémoire OCR privée (lot 6), jamais dans ce dépôt public.
- Questions pour Gabriel : le « 33 » de la partie A, le total sur 110, l'écart de 5 points de la copie A (84 recalculé, 89 donné).

## En cours le 26/11 : une mascotte à la place de ניצוץ (ébauche, choix de Gabriel attendu)

- Gabriel trouve que ניצוץ ne colle pas au projet. Il veut une mascotte animée qui parle sur chaque exercice, en hébreu, français et anglais.
- Il proposait Maestro (« Il était une fois… », Procidis) avec la voix du dessin animé : personnage, nom et voix sont protégés, inutilisables sans licence de Procidis.
- **Pour Hermes : ne mettre dans le dépôt ni dans l'appli aucune image, aucun nom, aucune voix de ce personnage.**
- Ébauche de l'assistant web (page privée) : trois mascottes originales dans le style de l'appli.
  - A. le daman des rochers (שפן סלע), complice ;
  - B. le stylo bleu (עט כחול), précis ;
  - C. la tortue (צב) à carapace en petits carreaux, patiente.
- Chacune a un écran de leçon où elle dit quatre répliques (accueil, indice, juste, presque) dans les trois langues, avec la voix du téléphone en attendant.
- La voix finale sera créée pour la mascotte (par exemple avec VoxCPM2 à partir d'une description, voir `docs/outils-pinokio.md`), sans imiter de voix existante.
- L'appli n'est pas modifiée tant que Gabriel n'a pas choisi.

## Fait le 25/11 : synchro avec Hermes dans les deux sens (validée par Gabriel)

- Règles : `docs/synchronisation.md`, section « Notes dans les deux sens, hors du dépôt » ; une étape ajoutée au début de séance dans `CONSIGNES.md`.
- Pour Hermes :
  - un nouveau skill de synchro arrive dans le dossier des skills d'Hermes ; il dit quand lire le sous-dossier de l'assistant web, sur le Mac et quand écrire dans le sous-dossier d'Hermes, sur le Mac ;
  - la première note de l'assistant web y est déjà : ce que l'assistant web a hors du dépôt (Mémoire OCR, Centrale de lecture, tâches planifiées).
- Le script du Mac (le script de synchro du Mac) se met à jour tout seul, en 15 à 30 minutes quand le Mac est allumé, et ne supprime rien. Journal : le journal de synchro du Mac.

## Fait le 25/11 : premier barème de correction

- `data/baremes/anglais-litterature-6-questions.json` : barème d'anglais donné par Gabriel (6 questions, 3 par partie, 16 points = 8 contenu + 8 langue, total 96), avec les notes réelles de la prof en exemple, anonymes.
- `docs/espace-profs-methode.md`, nouvelle section « Barèmes à deux critères » : ce que l'IA doit faire en plus (lire le numéro de question, deux notes par réponse, langue notée sur la clarté, commentaires en anglais pour l'anglais).
- Pour Hermes : l'espace profs (`#/teacher`), quand il sera reconstruit, doit lire `data/baremes/` ; aucune copie d'élève n'est dans le dépôt.

## Fait le 22/11 : refonte visuelle (validée par Gabriel)

- Tout est décrit dans `docs/refonte-visuelle.md` (audit, direction, fichiers touchés, vérifications, images avant/après).
- Nouveaux fichiers :
  - `js/icons.js` : `icon(nom)` et `tick()`, la coche du prof ;
  - `fonts/` : Rubik, licence OFL.
- Les boutons ont de nouvelles classes : `.btn` (principal), `.btn.secondary`, `.btn.quiet`, `.btn.danger`. Les anciennes (`violet`, `sun`, `ghost`, `coral`) n'existent plus.
- Choix exclusifs : `.seg`. Listes : `.group` et `.item`.
- Pour Hermes : un nouvel écran (par exemple l'espace profs, `#/teacher`) doit suivre ces règles :
  - icônes de `js/icons.js`, jamais d'emoji ;
  - couleurs des variables de `css/app.css` ;
  - espacements en multiples de 4 px ;
  - pas de « ! » dans les textes.
- Fait au passage : sur ordinateur, l'appli garde une largeur de téléphone, centrée (point « finitions » de `HANDOFF.md`).
- Reste : essai sur le vrai iPhone de Gabriel. L'icône a changé ; une appli déjà installée doit être réinstallée pour la voir.

## Ce qui existe côté assistant web et n'est pas dans ce dépôt

Ces documents ne sont pas mis ici volontairement, parce que le dépôt est public :
- le business plan (scénarios A et B, document) ;
- le fichier Excel du modèle financier ;
- le kit de lancement sans budget ;
- la maquette de 12 écrans.

Gabriel décide s'ils doivent être partagés et où.

## Remarques de l'assistant web sur le dépôt (à valider par Gabriel)

1. **Serveur d'IA.** Le contrôle d'origine n'arrête que les autres sites web ouverts dans un navigateur.
   Un script peut envoyer un en-tête `Origin` falsifié et consommer le crédit, jusqu'au montant prépayé.
   - Parade gratuite proposée : Cloudflare Turnstile (contrôle anti-robot), vérifié par le worker.
   - Plus tard : des comptes élèves.
2. **Business plan.** Il ne compte ni la section faculté ni l'espace profs, et les coûts ont changé (serveur gratuit, crédit prépayé).
   Il sera à mettre à jour quand les prix de ces deux sections seront décidés.

## Prochaine étape proposée

Reporter l'espace profs dans l'appli (route `#/teacher`) en suivant `docs/espace-profs-methode.md`,
une fois la méthode validée par Gabriel. Voir la section « Notes pour le report » de ce fichier.
