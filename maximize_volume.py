#!/usr/bin/env python3
"""Masterise un fichier son WAV : compression des pics puis normalisation
automatique à un niveau RMS cible (loudness), avec blanc de 2 s en début et
fondu de 3 s en fin de fichier.

Usage :
    python3 maximize_volume.py <fichier.wav>

Le script mesure les statistiques du fichier avec `sox ... -n stats`, calcule
automatiquement le gain à appliquer pour amener le niveau RMS à la cible
(Target RMS, -12 dBFS par défaut), puis écrit le fichier masterisé dans le
même dossier que l'entrée, avec le suffixe `-master`, ainsi qu'une copie
MP3 (VBR qualité max).

Exemple :
    python3 maximize_volume.py 10_session.wav
    -> produit 10_session-master.wav et 10_session-master.mp3
"""

import os
import re
import shutil
import subprocess
import sys

# Cible de loudness : niveau RMS (dBFS) visé pour le fichier masterisé.
TARGET_RMS_DB = -12.0

# Effets sox appliqués avant la mesure du gain (blanc de 2 s + compression des
# pics + fondu de 3 s), repris tels quels dans la chaîne finale.
PRE_GAIN_EFFECTS = [
    "pad", "2",
    "compand", "0,0.05", "-60,-60,-6,-6,0,-6",
    "fade", "t", "0", "0", "3",
]


def _parse_stats(output):
    """Extrait les niveaux de crête (Pk lev dB) et RMS (RMS lev dB) de la
    sortie de `sox ... stats`. Retourne (peak_db, rms_db) en prenant la valeur
    la plus haute (la moins négative) parmi les canaux."""
    values = {}
    for label in ("Pk lev dB", "RMS lev dB"):
        match = re.search(rf"^{re.escape(label)}\s+(.*)$", output, re.MULTILINE)
        if not match:
            raise RuntimeError(
                f"Impossible de trouver « {label} » dans la sortie de sox :\n{output}"
            )
        nums = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", match.group(1))]
        if not nums:
            raise RuntimeError(f"Aucune valeur trouvée pour « {label} » dans :\n{output}")
        values[label] = max(nums)
    return values["Pk lev dB"], values["RMS lev dB"]


def run_sox_stats(path, effects=None):
    """Exécute `sox <path> [-n] [effets...] stats` et retourne (peak_db, rms_db).

    sox écrit les statistiques sur stderr ; on force LC_ALL=C pour avoir
    un séparateur décimal « . » quelle que soit la locale.
    """
    env = dict(os.environ, LC_ALL="C")
    cmd = ["sox", path, "-n"]
    if effects:
        cmd += effects
    cmd += ["stats"]
    result = subprocess.run(cmd, capture_output=True, text=True, env=env)
    output = result.stderr + result.stdout
    if result.returncode != 0:
        raise RuntimeError(f"sox a échoué sur {path!r} :\n{output.strip()}")
    return _parse_stats(output)


def maximize_volume(input_path):
    """Masterise `input_path` et écrit le résultat à côté avec le suffixe -master."""
    if not os.path.isfile(input_path):
        raise FileNotFoundError(f"Fichier introuvable : {input_path}")
    if shutil.which("sox") is None:
        raise RuntimeError("sox n'est pas installé ou n'est pas dans le PATH.")

    peak_db, rms_db = run_sox_stats(input_path)

    root, ext = os.path.splitext(input_path)
    output_path = f"{root}-master{ext}"

    print(f"Fichier d'entrée : {input_path}")
    print(f"Niveau de crête initial : {peak_db:.2f} dBFS")
    print(f"Niveau RMS initial : {rms_db:.2f} dBFS")

    # Première passe : on mesure le RMS du signal après les effets précédant le
    # gain (blanc de 2 s, compression des pics, fondu de 3 s) pour calculer le
    # gain exact qui amènera le RMS final à la cible.
    _, rms_pre_gain = run_sox_stats(input_path, PRE_GAIN_EFFECTS)
    gain = round(TARGET_RMS_DB - rms_pre_gain, 2)
    print(f"Gain appliqué : {gain:+.2f} dB (cible RMS : {TARGET_RMS_DB:.2f} dBFS)")

    # Chaîne de mastering (inspirée de mastering.sh) :
    # - `pad 2` : blanc de 2 secondes en début de fichier ;
    # - `compand 0,0.05 -60,-60,-6,-6,0,-6` : compression/limitation des pics
    #   (tout ce qui dépasse -6 dB est ramené à -6 dB), ce qui réduit la
    #   dynamique et augmente la loudness perçue ;
    # - `gain <g>` : gain calculé automatiquement pour atteindre le RMS cible
    #   (si le gain dépasse +6 dB après compand, les pics satureront
    #   légèrement : assumé, la cible RMS prime) ;
    # - `fade t 0 0 3` : fondu en fermeture sur les 3 dernières secondes ;
    # - `dither -s` : lissage de la quantification.
    result = subprocess.run(
        ["sox", input_path, output_path,
         *PRE_GAIN_EFFECTS[:2],          # pad 2
         *PRE_GAIN_EFFECTS[2:5],         # compand ...
         "gain", str(gain),
         *PRE_GAIN_EFFECTS[5:],           # fade t 0 0 3
         "dither", "-s"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"sox a échoué lors de la masterisation :\n{result.stderr.strip()}"
        )

    new_peak, new_rms = run_sox_stats(output_path)
    print(f"Niveau de crête final : {new_peak:.2f} dBFS")
    print(f"Niveau RMS final : {new_rms:.2f} dBFS")
    print(f"Fichier de sortie : {output_path}")

    # Copie convertie en MP3 (même nom, extension .mp3), en VBR qualité
    # maximum (`-C 0` = V0 avec lame).
    mp3_path = f"{root}-master.mp3"
    result = subprocess.run(
        ["sox", output_path, "-C", "0", mp3_path],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"sox a échoué lors de la conversion MP3 :\n{result.stderr.strip()}"
        )
    print(f"Copie MP3 (VBR qualité max) : {mp3_path}")
    return output_path


def main(argv):
    if len(argv) != 2:
        print(f"Usage : python3 {os.path.basename(argv[0])} <fichier.wav>", file=sys.stderr)
        return 2
    try:
        maximize_volume(argv[1])
    except (FileNotFoundError, RuntimeError) as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        return 1
    return 0


def cli():
    """Point d'entrée console (uv run maximize-volume / paquet installé)."""
    sys.exit(main(sys.argv))


if __name__ == "__main__":
    cli()
