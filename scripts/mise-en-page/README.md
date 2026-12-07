# Mise en page automatique des copies (recadrage v3)

But : le prof photographie la copie, l'outil trouve seul les 4 coins de la feuille, la remet en A4 sans fond. Aucun réglage à la main en temps normal.

## Fichiers
- `detect.py` : méthode de référence (v2 = ancienne, v3 = nouvelle). La page `maquette-pro/index.html` en contient la traduction (fonction `findSheet`), vérifiée à l'identique.
- `gen.py` : fabrique des photos d'essai avec coins connus (copie propre posée en perspective sur un vrai fond, ombres, doigts, trous de spirale, flou, compression).
- `feats.py` : liste, pour chaque photo, tous les contours candidats et leurs notes.
- `train.py` : apprend la notation (régression logistique) et la vérifie sur une série jamais vue ; écrit `model.json`.
- `evaluate.py` : compare ancienne et nouvelle méthode.

## Données (jamais dans le dépôt)
Dossier local `bench/` (ignoré par git) : `raw/` photos réelles et publiques, `flat/` pages propres, `syn/` et `syn2/` photos générées.
Sources publiques utilisées le 07/12/2026 : OpenCV-Document-Scanner, DocAligner (2 dépôts), DocTr, DocScanner, UVDoc, autocrop_kh, page-dewarp, handwriting-ocr, Receipt-Scanner-in-OpenCV, PubLayNet (exemples), ICDAR-2019-SROIE (scans de reçus). Les copies d'élèves réelles ne quittent jamais l'espace privé.

## Résultats du 07/12/2026 (photos jamais vues)
| | cadrage parfait (recouvrement > 95 %) | > 90 % |
|---|---|---|
| ancienne méthode | 39 % | 61 % |
| nouvelle méthode (page) | 73-79 % | 85 % |
| plafond (bonne réponse parmi les candidats) | 84 % | 92 % |

Sur les 25 vraies copies du lot de maths 10 : bon cadrage sauf carnets ouverts sur deux pages (ambigus).
Temps : environ 0,3 s par photo sur ordinateur.

## Refaire l'entraînement
```
FLAT='bench/flat/*.jpg' PHOTOS='bench/raw/*.jpg' OUT=bench/syn python3 gen.py 400
SEED=99 OUT=bench/syn2 python3 gen.py 250
python3 feats.py bench/syn && python3 feats.py bench/syn2
python3 train.py      # puis recopier les poids de model.json dans SHEET_MODEL de la page
```

## Pistes suivantes
- Ajouter chaque nouveau lot réel (copie + coins validés) au banc d'essai et réentraîner.
- Carnets ouverts sur deux pages : découper en deux pages.
- Petit réseau de détection des coins si le plafond de 84 % devient la limite.
