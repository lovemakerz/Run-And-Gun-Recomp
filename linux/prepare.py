"""Rebuild private game data from the local Europe AA archive."""
from pathlib import Path
from audit import main_image, read_archives

_, archives = read_archives(Path('roms'))
r = archives['rungun.zip']
out = Path('private')
out.mkdir(exist_ok=True)
sprites = bytearray(0x800000)
for i, name in enumerate(('247-a11', '247-a08', '247-a09', '247-a10')):
    sprites[2*i::8] = r[name][::2]
    sprites[2*i+1::8] = r[name][1::2]
assets = {
    'sprites.bin': sprites, 'terrain.bin': r['247a13'], 'text.bin': r['247-a12'],
    'main_image.bin': main_image(r), 'samples.bin': r['247-a06'] + r['247-a07'],
    'z80_rom.bin': r['247a05'], 'eeprom.bin': r['rungun.nv']
}
for name, data in assets.items():
    (out / name).write_bytes(data)
from portable_v078 import prepare_eeprom
prepare_eeprom(Path('saves'), out / 'eeprom.bin')
