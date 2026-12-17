# Journal des changements

Toutes les modifications notables de ce projet sont consignées dans ce fichier.
Chaque entrée est datée du jour des modifications et regroupe la liste non détaillée
des changements (quelques points d'une vingtaine de mots maximum), suivie, en repli,
du détail complet des modifications.

## 2026-12-17 — version publiée `20261217T1936`

- Suppression du fichier `mastering.sh` obsolète, remplacé par `maximize_volume.py`.
- Création de la charte graphique du projet (palette, typo, éléments home studio) pour les futurs fichiers HTML.
- Renommage du script `maximize_volume.py` en `masterize.py` (point d'entrée CLI `masterize`).
- Rendu `masterize.py` exécutable (shebang) pour un appel direct via le PATH.
- Ajout du script `scripts/generate_pdfs.py` générant un PDF stylisé (charte graphique) pour chaque fichier .md hors `AGENTS.md`.
- Correction du rendu PDF : les blocs `<details>` du CHANGELOG sont désormais toujours dépliés (lisibles en PDF), avec leur contenu markdown correctement converti en listes et paragraphes.

<details>
<summary>Détail des modifications</summary>

- Suppression du fichier `mastering.sh` (2 lignes), remplacé par le script Python
  `maximize_volume.py` qui offre les mêmes fonctionnalités et plus.
- Création de `docs/charte-graphique.md` : charte graphique lumineuse et moderne inspirée
  du home studio (palette blanc cassé / orange corail / violet, typographie sans-serif,
  éléments graphiques vu-mètre, fader, onde sonore, LED), destinée à guider la génération
  de fichiers HTML du projet.
- Renommage de `maximize_volume.py` en `masterize.py` via `git mv`, mise à jour du
  point d'entrée CLI dans `pyproject.toml` (`masterize = "masterize:cli"`) et des
  exemples d'usage dans la docstring.
- Bit exécutable ajouté sur `masterize.py` (shebang `#!/usr/bin/env python3`) pour
  permettre un appel direct via un lien symbolique dans le PATH (`~/.local/bin/masterize`).
- Création de `scripts/generate_pdfs.py` : génère automatiquement un PDF pour chaque
  fichier `.md` du projet (sauf `AGENTS.md`) en appliquant la charte graphique
  (weasyprint + CSS inspiré de `docs/charte-graphique.md`). PDF générés :
  `CHANGELOG.pdf` et `docs/charte-graphique.pdf`.
- Correction du rendu PDF : les balises `<details>`/`<summary>` sont remplacées par
  un titre + bloc toujours visible (les PDF n'étant pas interactifs), pour que le
  détail des changements soit lisible ligne par ligne.

</details>

## 2026-12-17 — version publiée `20261217T1312`

- Mise en place de la structure du projet et de la documentation initiale (AGENTS.md, CHANGELOG.md).
- Création du script `maximize_volume.py` de maximisation du volume d'un fichier WAV via sox.
- Ajout du support uv : `pyproject.toml` avec point d'entrée CLI `maximize-volume`, `.python-version` et `uv.lock`.
- Ajout d'un blanc de 2 secondes en début du fichier de sortie masterisé.
- Ajout d'un fondu en fermeture sur les 3 dernières secondes du fichier de sortie.
- Production d'une copie MP3 (VBR qualité max) du fichier masterisé.
- Remplacement de la simple normalisation de crête par une vraie chaîne de mastering (compand + normalisation), comme dans `mastering.sh`.
- Vérification sur `10_session.wav` (stéréo 44,1 kHz, 3 min 50 s, crête à −0,00 dBFS) : RMS passé de −18,64 à −13,37 dB (+5,3 dB), sortie à −0,50 dBFS avec blanc de 2 s, MP3 VBR généré.
- Normalisation automatique sur une cible de RMS de −12 dBFS (loudness, puissance d'un CD commercial) au lieu d'une cible de crête.
- Vérification du fonctionnement sur tout type de fichier fourni (mono/stéréo, 8 bits, 22,05/44,1/96 kHz, WAV/FLAC, extension majuscule, très court, déjà fort).

<details>
<summary>Détail des modifications</summary>

- Création du fichier `AGENTS.md` décrivant le projet : création d'un script de
  maximisation du volume sur des fichiers sons de type WAV, les objectifs du projet
  et les conventions de travail (branche `develop`, publication de version sur
  `main` avec tag `AAAAMMJJTHHMM`).
- Création du fichier `CHANGELOG.md` avec le format d'entrée retenu : une date par
  entrée, une liste non détaillée des modifications (points d'une vingtaine de
  mots maximum), puis le détail des modifications en repli.
- Création de `maximize_volume.py` : script Python prenant un unique paramètre (le
  fichier WAV à traiter). Il mesure le niveau de crête avec `sox <fichier> -n stats`,
  calcule automatiquement le gain à appliquer pour amener la crête à 0 dBFS moins
  une marge de sécurité de 0,1 dB (aucune saturation possible, aucun limiteur
  nécessaire), applique ce gain avec `dither -s`, et écrit le résultat dans le même
  dossier que l'entrée avec le suffixe `-master`. Gestion des canaux multiples (pire
  crête retenue), des erreurs (fichier absent, sox manquant, mauvais usage).
- Ajout du support uv : `pyproject.toml` (métadonnées du projet, backend hatchling,
  point d'entrée console `maximize-volume`), `.python-version` (3.14) et `uv.lock`
  généré. Ajout d'une fonction `cli()` dans `maximize_volume.py` pour servir de point
  d'entrée. Le script s'utilise désormais via `uv run maximize-volume <fichier.wav>`
  ou `uv run python maximize_volume.py <fichier.wav>`. Le `.venv` créé par uv est
  déjà couvert par le `.gitignore`.
- Ajout d'un blanc de 2 secondes en début du fichier de sortie : l'effet `pad 2` de
  sox est inséré avant le gain dans la chaîne de traitement. Vérifié sur un fichier
  de 2 s : la sortie fait 4 s, les 2 premières secondes sont à -inf dB et la crête
  globale reste à la cible (-0,10 dBFS).
- Ajout d'un fondu en fermeture linéaire sur les 3 dernières secondes du fichier
  de sortie via `fade t 0 0 3` (le 3ᵉ argument de `fade` étant une position d'arrêt,
  la position 0 désigne la fin du fichier). Vérifié sur un fichier de 5 s : sortie
  de 7 s (blanc + son), crête globale à -0,10 dBFS, −6,12 dB au milieu du fondu et
  −29,69 dB sur la dernière tranche de 0,1 s.
- Production d'une copie MP3 du fichier masterisé : même nom avec l'extension `.mp3`,
  encodée en VBR qualité maximale via `sox <master.wav> -C 0 <master.mp3>` (`-C 0`
  correspond à V0, la meilleure qualité VBR de lame). Vérifié : le MP3 est bien en
  MPEG-1 layer III et sa durée correspond au WAV masterisé (blanc de 2 s inclus).
- Remplacement de la simple normalisation de crête (gain = −pic) par la chaîne de
  mastering de `mastering.sh` : `compand 0,0.05 -60,-60,-6,-6,0,-6` (compression/
  limitation des pics au-dessus de −6 dB, réduisant la dynamique) suivi de
  `gain -n -0.5` (normalisation automatique à −0,5 dBFS). La simple normalisation
  ne changeait quasiment rien sur un fichier dont la crête est déjà proche de 0 dBFS
  (gain ≈ 0) et ne modifiait pas le facteur de crête. Chaîne complète désormais :
  `pad 2` + `compand` + `gain -n -0.5` + `fade t 0 0 3` + `dither -s`. Vérifié :
  crête finale à −0,50 dBFS, durée = entrée + 2 s, MP3 généré.
- Vérification sur le fichier réel `10_session.wav` (fourni dans le dépôt, stéréo
  44,1 kHz 32 bits, 3 min 50 s) : la crête d'entrée étant déjà à −0,00 dBFS, une
  simple normalisation de crête n'aurait rien changé (gain 0) ; avec la chaîne
  compand + normalisation, le RMS passe de −18,64 dB à −13,37 dB (+5,3 dB de
  loudness), la crête finale est à −0,50 dBFS, la durée de sortie est bien
  entrée + 2 s de blanc, et le MP3 VBR (MPEG-1 layer III) est produit.
- Normalisation automatique sur une **cible de RMS de −12 dBFS** (`TARGET_RMS_DB`)
  au lieu d'une normalisation de crête : une première passe mesure le RMS après
  les effets précédant le gain (blanc de 2 s + compand + fondu de 3 s), puis le
  gain appliqué est `−12 − RMS_mesuré`. Si ce gain dépasse +6 dB (crête compand
  plafonnée à −6 dB), les pics saturent légèrement — assumé, la cible RMS
  prime sur l'absence de clipping. Vérifié sur `10_session.wav` : gain +6,87 dB,
  RMS final −12,01 dBFS (crête à 0,00 dBFS, légère saturation des pics) ; et sur
  un fichier test à −20 dB : RMS final exactement −12,00 dBFS. MP3 VBR généré.
- Vérification de robustesse sur tout type de fichier : mono 8 bits 22,05 kHz,
  stéréo 96 kHz, entrée FLAC, extension `.WAV` majuscule, fichier très court
  (0,5 s) et fichier déjà plus fort que la cible (gain négatif) — dans tous
  les cas le RMS final mesuré est exactement −12,00 dBFS et le MP3 est produit.
  La cible −12 dBFS correspond à la puissance (loudness) d'un CD commercial.

</details>
