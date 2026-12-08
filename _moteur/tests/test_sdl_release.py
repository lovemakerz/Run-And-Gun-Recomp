"""Regression: official SDL runtime archives may omit a standalone license file."""
import hashlib,io,sys,tempfile,unittest,zipfile
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import sdl_bundle_v098 as sdl
import cache_v098 as cache

class SDLRelease(unittest.TestCase):
    def bundle(self, extra=None, machine=b'\x64\x86'):
        dll=bytearray(128);dll[:2]=b'MZ';dll[60:64]=(64).to_bytes(4,'little');dll[64:70]=b'PE\x00\x00'+machine
        f=io.BytesIO()
        with zipfile.ZipFile(f,'w') as z:
            z.writestr('SDL2.dll',dll)
            if extra:z.writestr(*extra)
        return f.getvalue(),bytes(dll)

    def test_upstream_license_exact(self):
        data=sdl.LICENSE_FILE.read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(),sdl.LICENSE_SHA)
        self.assertEqual(hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest(),'23abb73f2b67d1f5b5b9b4d6c949654d525173bb')

    def test_binary_only_archive(self):
        raw,dll=self.bundle()
        with tempfile.TemporaryDirectory() as d,patch.object(sdl,'SHA',hashlib.sha256(raw).hexdigest()),patch.object(sdl,'fetch',return_value=raw) as fetch:
            d=Path(d);sdl.install(d/'cache',d/'engine');sdl.install(d/'cache',d/'engine2');fetch.assert_called_once()
            self.assertEqual((d/'engine'/'SDL2.dll').read_bytes(),dll)
            self.assertEqual((d/'engine2'/'SDL2_LICENSE.txt').read_bytes(),sdl.LICENSE_FILE.read_bytes())

    def test_readme_preserved(self):
        raw,dll=self.bundle(('README-SDL.txt',b'Upstream README fixture'))
        with tempfile.TemporaryDirectory() as d,patch.object(sdl,'SHA',hashlib.sha256(raw).hexdigest()):
            d=Path(d);sdl.extract(raw,d);self.assertEqual((d/'SDL2_LICENSE.txt').read_bytes(),sdl.LICENSE_FILE.read_bytes());self.assertIn(b'Upstream README fixture',(d/'SDL2_NOTICES.txt').read_bytes())

    def test_invalid_runtime_rejected(self):
        raw,_=self.bundle(machine=b'\x4c\x01')
        with tempfile.TemporaryDirectory() as d,patch.object(sdl,'SHA',hashlib.sha256(raw).hexdigest()):
            target=Path(d)/'engine'
            with self.assertRaisesRegex(ValueError,'SHA-256'):sdl.extract(b'wrong',target)
            with self.assertRaisesRegex(ValueError,'x64'):sdl.extract(raw,target)
            self.assertFalse(target.exists())

    def test_invalid_license_rejected_before_writing(self):
        raw,_=self.bundle()
        with tempfile.TemporaryDirectory() as d,patch.object(sdl,'SHA',hashlib.sha256(raw).hexdigest()):
            d=Path(d);bad=d/'license.txt';bad.write_text('corrupt')
            with patch.object(sdl,'LICENSE_FILE',bad),self.assertRaisesRegex(ValueError,'license SHA-256'):sdl.extract(raw,d/'engine')
            self.assertFalse((d/'engine').exists())

    def test_reuse_verified_nearby_sdl_cache(self):
        raw,_=self.bundle()
        with tempfile.TemporaryDirectory() as d,patch.object(sdl,'SHA',hashlib.sha256(raw).hexdigest()):
            d=Path(d);old=d/'RunAndGun_old'/'_moteur';root=d/'RunAndGun_new'/'_moteur';rom=old.parent/'roms';rom.mkdir(parents=True);root.mkdir(parents=True)
            name=f'SDL2-{sdl.VERSION}-win32-x64.zip';source=old/'publication_cache_v090'/name;source.parent.mkdir(parents=True);source.write_bytes(raw)
            cache.reuse(root,rom,'0'*64)
            with patch.object(sdl,'fetch',side_effect=AssertionError('unexpected network')):sdl.install(root/'publication_cache_v090',root/'engine')
            self.assertEqual(source.read_bytes(),raw)

if __name__=='__main__':unittest.main()
