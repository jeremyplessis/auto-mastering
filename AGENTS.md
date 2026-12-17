# AGENTS.md — auto-mastering

## Description du projet

**auto-mastering** est un projet consistant à créer un script de **maximisation du volume** (normalisation audio) sur des fichiers son de type **WAV**. Le script analyse le niveau sonore maximal d'un fichier WAV et applique un gain pour amener ce niveau au maximum possible (0 dBFS) sans distorsion (pas de clipping), puis réécrit le fichier traité.

## Objectifs

- Lire et parser des fichiers WAV (PCM) de manière fiable.
- Calculer le niveau de crête (peak) du signal audio.
- Appliquer un gain de normalisation pour maximiser le volume sans saturation.
- Écrire le fichier WAV normalisé en conservant les caractéristiques d'origine (fréquence d'échantillonnage, résolution, canaux) lorsque c'est possible.

## Conventions de travail

- Le développement se fait sur la branche `develop` ; la branche `main` contient uniquement les versions publiées.
- Toute modification doit être journalisée dans `CHANGELOG.md` (voir ci-dessous).
- Une **publication de version** signifie :
  1. Mettre à jour `CHANGELOG.md` en regroupant sous un même titre toutes les modifications apportées depuis la dernière publication ;
  2. Envoyer le contenu de `develop` sur `main` (merge) ;
  3. Poser un **tag** de la forme `AAAAMMJJTHHMM` (année, mois, jour, heure, minute, en UTC) sur `main`.

## Tenue du journal des changements (CHANGELOG.md)

Chaque entrée du `CHANGELOG.md` est une **date** (jour des modifications) qui regroupe :

- la **liste non détaillée** de toutes les modifications, résumées en quelques points d'une vingtaine de mots maximum ;
- en dessous, **en repli** (`<details>`), le détail de toutes les modifications au long.
