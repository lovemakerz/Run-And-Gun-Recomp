#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 _moteur/lancer_pc_v098.py --roms roms --build-only
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
out="$tmp/RunAndGun-Linux-Natif"
mkdir -p "$out/roms"
gcc -std=c11 -O2 -I_moteur linux/check_input.c -o "$out/Test-Manette" -l:libSDL3.so.0 -ldl
cp recomplauncher.json launcher/import_inputs.py "$out/"
cp LICENSE linux/{Jouer.sh,prepare.py,LINUX.md,menu.bmp,DejaVu-LICENSE.txt} "$out/"
engine=$(python3 -c 'import json;print(json.load(open("_moteur/diagnostics_v098/dernier/resultat.json"))["build"])')
cp "$engine/RunAndGun" _moteur/{audit,portable_v078}.py THIRD_PARTY.md "$out/"
if [[ -n ${LIBRA_DIR:-} ]]; then
    CRT_OUT="$out/crt" linux/crt/build.sh
else
    echo "LIBRA_DIR absent, paquet SDL sans filtres Vulkan additionnels." >&2
fi
tar -C "$tmp" -czf "../RunAndGun-Linux-Natif.tar.gz" RunAndGun-Linux-Natif
