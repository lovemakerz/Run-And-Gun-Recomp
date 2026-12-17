#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
python3 -I import_inputs.py
for file in rungun.zip; do
    if [[ ! -s roms/$file ]]; then
        echo "Archive absente : $PWD/roms/$file" >&2
        if [[ ! -t 2 ]] && command -v zenity >/dev/null; then
            zenity --error --no-markup --text="Archive absente : $PWD/roms/$file"
        fi
        exit 1
    fi
done
exec 9>.session.lock
flock -n 9 || { echo "Jeu déjà ouvert" >&2; exit 1; }
python3 -I -c 'import sys,runpy; sys.path.insert(0,"."); runpy.run_path("prepare.py")'
if [[ ${1:-} == --prepare ]]; then exit 0; fi
mkdir -p diagnostics
export RG_RENDERER="${RG_RENDERER:-vulkan}"
exec >diagnostics/game.log 2>&1
cd private
export RUNGUN_LIVE=window RUNGUN_PCM_ADVANCE=1 RUNGUN_WIDE=1
export RUNGUN_AUDIO_LIVE=1 RUNGUN_REVERB=1 RUNGUN_EEPROM_SAVE=../saves/rungun.nv
export RUNGUN_GFX_TERRAIN=terrain.bin RUNGUN_GFX_SPRITES=sprites.bin RUNGUN_GFX_TEXT=text.bin
if [[ ${1:-} == --test ]]; then
    export RUNGUN_LIVE_LIMIT=180
    export RUNGUN_EEPROM_SAVE=../diagnostics/test.nv
fi
exec ../RunAndGun main_image.bin ../saves/rungun.nv z80_rom.bin samples.bin palette.ppm video_state.bin video_checkpoint.bin video_intro.bin
