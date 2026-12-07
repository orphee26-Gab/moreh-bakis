# Passage au privé : dépôt privé + site protégé sur Cloudflare

Décision de Gabriel du 07/12/2026. Ordre important : le nouveau site doit marcher AVANT de rendre le dépôt privé, sinon l'appli s'arrête.

## Étape 1 — Cloudflare (Gabriel, 10 minutes, sur Mac)
1. dash.cloudflare.com → Workers & Pages → Create → Pages → « Direct upload » → nom du projet : `moreh-bakis` (une première page vide suffit).
2. My Profile → API Tokens → Create Token → modèle « Edit Cloudflare Workers », ajouter la permission « Cloudflare Pages : Edit » → copier le jeton (ne jamais le coller dans une conversation).
3. Noter l'Account ID (colonne de droite de la page d'accueil du compte).

## Étape 2 — GitHub (Gabriel)
Dépôt → Settings → Secrets and variables → Actions → New repository secret :
- `CLOUDFLARE_API_TOKEN` = le jeton de l'étape 1 ;
- `CLOUDFLARE_ACCOUNT_ID` = l'Account ID.
Au prochain envoi, le workflow `cloudflare-pages` publie le site sur https://moreh-bakis.pages.dev et met à jour le serveur (qui accepte déjà cette adresse).

## Étape 3 — Protéger l'accès (Gabriel)
Cloudflare → Zero Trust → Access → Applications → Add → Self-hosted → domaine `moreh-bakis.pages.dev` → règle « Emails » : seulement les adresses autorisées (au début : la tienne), connexion par code reçu par e-mail. Gratuit jusqu'à 50 utilisateurs. Les liens « חזרה על הטעויות » envoyés aux élèves passent par la même adresse : ajouter une seconde application Access en « Bypass » pour le seul chemin `/maquette-pro/` le jour où les élèves l'utilisent.

## Étape 4 — Dépôt privé (l'assistant web, sur ton feu vert)
Quand https://moreh-bakis.pages.dev fonctionne : `gh repo edit orphee26-Gab/moreh-bakis --visibility private`. GitHub Pages s'arrête alors ; retirer ensuite `https://orphee26-gab.github.io` de `ALLOWED_ORIGINS`.

## Sécurité, ce qu'il faut savoir
- Le code qui tourne dans le navigateur reste lisible par toute personne qui a accès au site : la protection, c'est le dépôt privé + l'accès réservé (Access). Les secrets restent dans Cloudflare, jamais dans le code.
- Comptes à protéger par la double authentification : GitHub, Cloudflare, Google (Drive Hermes-Sync), compte de l'assistant.
- L'agent Hermes garde l'accès au dépôt privé par les identifiants Git du Mac.
