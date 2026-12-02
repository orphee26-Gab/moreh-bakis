# Espace profs (version web de référence)

Copie de l'appli en un seul fichier (`index.html`), avec l'**espace profs** complet. Ce n'est pas le produit : l'appli est à la racine du dépôt. Cette version sert de modèle pour reporter l'espace profs dans l'appli.

- En ligne : https://orphee26-gab.github.io/moreh-bakis/espace-profs/
- Espace profs : https://orphee26-gab.github.io/moreh-bakis/espace-profs/#teacher
- Méthode détaillée : `docs/espace-profs-methode.md`

Fonctions : calibrage de l'écriture du prof (page de 80 caractères), scan des copies, correction par l'IA page par page, annotations dans l'écriture du prof, vérification par le prof, impression et PDF. Aussi : carte de jeu, leçons à la voix, appel en direct, photo d'exercice, réservation d'un vrai prof (démo), choix des voix.

**IA :** passe par le serveur du projet (`server/`), sans clé dans le navigateur. Pour l'activer, ouvrir Profil › réglages de l'IA et écrire le nom du modèle principal et du modèle rapide (la clé reste sur le serveur). Sans réglage, la page fonctionne en mode démo, avec une copie d'exemple.

## Depuis le 02/12/2026 : la chaîne complète

1. **Chaque photo est remise au propre dès qu'elle arrive** (photo, scan ou PDF) : la feuille est repérée, redressée au format A4 et la lumière égalisée. Si les coins sont mal trouvés (plusieurs feuilles qui se chevauchent, nappe blanche à motifs), le bouton « פינות » sous la page permet de placer les quatre coins au doigt.
2. **Le prof ajoute son barème** (texte ou photo) **et jusqu'à 2 copies qu'il a déjà corrigées** : l'IA les reçoit avant la copie à corriger et note de la même façon (sévérité, retraits, remarques).
3. **Correction en rouge sur la feuille**, que le prof vérifie et modifie avant d'imprimer.

Limite connue : la détection automatique des coins réussit quand la feuille se détache du fond ou remplit la photo ; sinon, la page est gardée entière et nettoyée, et le prof corrige les coins en un geste. Prochaine étape : une détection par les bords de la feuille.
