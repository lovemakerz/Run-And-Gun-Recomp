import json,os,sys,tempfile,unittest,zipfile,subprocess
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import publish_v100 as pub,player_v100 as player

class Delivery(unittest.TestCase):
    def fixture(self,path,extra=None):
        names=('RunAndGun.exe','Diagnostic_Performance.exe','app/player_v100.py','app/python/pythonw.exe','app/engine/RunAndGun.exe','app/engine/SDL2.dll','app/engine/SDL2_LICENSE.txt','app/engine/release_manifest.json','roms/LISEZ_MOI.txt','saves/LISEZ_MOI.txt','diagnostics/LISEZ_MOI.txt')
        with zipfile.ZipFile(path,'w') as z:
            for name in names:z.writestr('game/'+name,(ROOT/'SDL2_LICENSE_2.32.10.txt').read_bytes() if name.endswith('SDL2_LICENSE.txt') else b'fixture')
            if extra:z.writestr(extra,b'forbidden')
    def test_candidate_valid(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'candidate.zip';self.fixture(p);pub.verify_zip(p)
    def test_candidate_guards(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'candidate.zip'
            for extra in ('game/roms/rungun.zip','game/saves/menu.json','game/app/engine/terrain.bin','game/../bad','other/bad'):
                self.fixture(p,extra)
                with self.assertRaises(RuntimeError):pub.verify_zip(p)
    def run_archive_case(self,code,marker,expect_pass):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d);p=d/'candidate.zip';self.fixture(p);r=d/'roms';r.mkdir();(r/'rungun.zip').write_bytes(b'private');logs=d/'logs';logs.mkdir()
            def run(args,**kw):
                game=kw['cwd'];self.assertEqual(args[-1],'--self-test');self.assertEqual((game/'roms'/'rungun.zip').read_bytes(),b'private');self.assertNotIn('PYTHONPATH',kw['env']);self.assertNotIn('msys',kw['env']['PATH'].lower());f=game/'diagnostics'/'session';f.mkdir();(f/'launcher.log').write_text(marker);return SimpleNamespace(returncode=code)
            with patch.dict(os.environ,{'SystemRoot':'C:/Windows','PYTHONPATH':'bad','PATH':'msys64'}),patch.object(subprocess,'CREATE_NO_WINDOW',0,create=True),patch.object(pub.subprocess,'run',side_effect=run):
                if expect_pass:pub.test_archive(p,r,logs)
                else:
                    with self.assertRaises(RuntimeError):pub.test_archive(p,r,logs)
            self.assertEqual(list(d.glob('rg93-*')),[])
            self.assertEqual(len(list(logs.rglob('exit.json'))),1)
            with zipfile.ZipFile(p) as z:self.assertNotIn('game/roms/rungun.zip',z.namelist())
    def test_selftest_success(self):self.run_archive_case(0,'PLAYER_SELFTEST_OK',True)
    def test_selftest_nonzero(self):self.run_archive_case(1,'PLAYER_SELFTEST_OK',False)
    def test_selftest_missing_marker(self):self.run_archive_case(0,'bootstrap failed',False)
    def run_graphics(self,fallback,z80_stop=False):
        import catalogue_v087 as cat
        with tempfile.TemporaryDirectory() as d:
            d=Path(d);engine=d/'engine';engine.mkdir();logs=d/'logs';logs.mkdir()
            host=SimpleNamespace(ARGS=['a'],run_game=lambda *a,**kw:None)
            modes=[]
            def run(args,**kw):
                mode=int(kw['env']['RUNGUN_CRT']);modes.append(mode);frames=int(kw['env']['RUNGUN_LIVE_LIMIT']);kw['stdout'].write(f'LIVE END frame={frames} rendered={frames}\n'.encode());kw['stderr'].write(b'LIVE_STARTUP_HINT begin duration_ms=5000\nLIVE_STARTUP_HINT end\n');kw['stderr'].write(b'LIVE_VULKAN_GPU GPU slang=31\nLIVE_SDL controller subsystem ready\n')
                if mode==14 and z80_stop:kw['stdout'].write(b'Z80_STOP PC=1234 REASON=untranslated target\n')
                if mode==14:kw['stderr'].write(b'LIVE_MULTIPASS_FALLBACK mode=14\n' if fallback else b'LIVE_MULTIPASS_READY CRT Guest Advanced HD\nLIVE_VULKAN_OVERLAP enabled=1 max_inflight=1\nLIVE_VULKAN_OVERLAP frames=1 cpu_gap_ms=5.0 deferred_wait_ms=0.1\n')
                return SimpleNamespace(returncode=0)
            with patch.object(cat,'installed',return_value={i:True for i in cat.PRESETS}),patch.object(cat,'runtime_environment',return_value={'RUNGUN_MP_MASK':'1'}),patch.object(subprocess,'CREATE_NO_WINDOW',0,create=True),patch.object(subprocess,'run',side_effect=run):
                if fallback or z80_stop:
                    with self.assertRaises(RuntimeError):player.validation(engine,host,logs)
                else:player.validation(engine,host,logs)
            self.assertEqual(modes,[3,14])
    def test_graphics_both(self):self.run_graphics(False)
    def test_graphics_reject_fallback(self):self.run_graphics(True)
    def test_graphics_reject_z80_stop(self):self.run_graphics(False,True)
    def test_sources_and_gui(self):
        self.assertIn('player_v100.py',pub.MODULES);self.assertTrue(all((ROOT/n).is_file() for n in pub.MODULES));self.assertIn('--self-test',(ROOT/'launch_gui_v100.c').read_text());self.assertIn('--play-test',(ROOT/'Publication_V100.ps1').read_text(encoding='utf-8-sig'));self.assertIn('test_archive(partial,romdir,logs)',(ROOT/'publish_v100.py').read_text())
if __name__=='__main__':unittest.main()
