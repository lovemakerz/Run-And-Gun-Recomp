import contextlib, hashlib, json, os, sys, tempfile, unittest, zipfile
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import player_v100 as player, lancer_pc_v098 as host, release_assets_v090 as assets

class ReleaseDiagnostics(unittest.TestCase):
    def run_case(self, mode, trace='', fail=False, selftest=False, benchmark=False, zipfail=False):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);engine=root/'app'/'engine';engine.mkdir(parents=True)
            (engine/'RunAndGun.exe').write_bytes(b'engine')
            (engine/'release_manifest.json').write_text(json.dumps({'engine_sha256':hashlib.sha256(b'engine').hexdigest()}))
            (root/'roms').mkdir();(root/'roms'/'rungun.zip').write_bytes(b'fixture')
            (root/'saves').mkdir();save=root/'saves'/'menu.json';save.write_text('original')
            diag=root/'diagnostics';diag.mkdir();(diag/'old.zip').write_bytes(b'keep')
            def run(folder,log,**kw):
                log.write_text('LIVE END user quit\n');log.with_name('jeu_hote.log').write_text(trace)
                save.write_text('updated')
                if fail:raise RuntimeError('CPU test crash')
            def validation(*args):print('PLAYER_SELFTEST_OK')
            def bench(*args):return mode=='benchmark'
            with contextlib.ExitStack() as stack:
                for obj,name,value in ((player,'ROOT',root),(player,'SELF_TEST',selftest),(player,'BENCHMARK',benchmark),(host,'ROOT',root)):
                    stack.enter_context(patch.object(obj,name,value))
                for obj,name,value in ((assets,'prepare',None),(player,'message',1),(player.os,'startfile',None)):
                    stack.enter_context(patch.object(obj,name,return_value=value,create=True))
                stack.enter_context(patch.object(host,'run_game',side_effect=run))
                stack.enter_context(patch.object(player,'validation',side_effect=validation))
                stack.enter_context(patch.object(player,'performance_benchmark',side_effect=bench))
                if zipfail:stack.enter_context(patch.object(player,'archive_session',side_effect=OSError('disk full')))
                code=player.main()
            self.assertEqual(code,101 if fail else 0)
            self.assertEqual((diag/'old.zip').read_bytes(),b'keep')
            reports=list(diag.glob('RAPPORT*.zip'));dirs=[p for p in diag.iterdir() if p.is_dir()]
            if mode in ('normal','cancel'):
                self.assertEqual((reports,dirs),([],[]))
            elif zipfail:self.assertEqual(len(dirs),1);self.assertEqual(reports,[])
            else:
                self.assertEqual(len(reports),1)
                with zipfile.ZipFile(reports[0]) as z:self.assertIn('launcher.log',z.namelist());self.assertIsNone(z.testzip())
                self.assertEqual(len(dirs),int(selftest))
            if not (selftest or benchmark):self.assertEqual(save.read_text(),'updated')
    def test_normal_no_report(self):self.run_case('normal')
    def test_crash_report(self):self.run_case('crash',fail=True)
    def test_manual_capture(self):self.run_case('capture','LIVE_SPRITE_MARK frame=100 wide=1\n')
    def test_eeprom_error(self):self.run_case('eeprom','EEPROM_SAVE_FAILED\n')
    def test_manual_benchmark(self):self.run_case('benchmark',benchmark=True)
    def test_cancel_benchmark(self):self.run_case('cancel',benchmark=True)
    def test_publication_selftest(self):self.run_case('selftest',selftest=True)
    def test_disk_failure_keeps_logs(self):self.run_case('crash',fail=True,zipfail=True)
if __name__=='__main__':unittest.main()
