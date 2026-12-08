"""Regression for the V101 Windows-only duplicate GPU exports."""
import contextlib, io, re, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import lancer_pc_v098 as host

class WindowsBuild102(unittest.TestCase):
    def test_exact_exports_compile(self):
        text=(ROOT/'live_v098.c').read_text()
        lines=re.findall(r'^__declspec\(dllexport\)\s+(?:DWORD|int)\s+(?:NvOptimusEnablement|AmdPowerXpressRequestHighPerformance)\s*=\s*1\s*;',text,re.M)
        self.assertEqual(len(lines),2)
        for name in ('NvOptimusEnablement','AmdPowerXpressRequestHighPerformance'):
            self.assertEqual(sum(name in line for line in lines),1)
        cc=shutil.which('clang')
        if not cc: return # structural check still enforced on Windows GCC-only hosts
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'exports.c'; obj=Path(d)/'exports.o'
            prefix='typedef unsigned long DWORD;\n'
            cmd=[cc,'--target=x86_64-w64-windows-gnu','-std=c11','-Wall','-Werror','-c',str(p),'-o',str(obj)]
            p.write_text(prefix+'\n'.join(lines)+'\n')
            subprocess.run(cmd,check=True,capture_output=True)
            self.assertTrue(obj.is_file());self.assertEqual(obj.read_bytes()[:2],b'\x64\x86')
            # Reproduce the exact duplicate declarations from V101.
            p.write_text(prefix+'__declspec(dllexport) DWORD NvOptimusEnablement=1;\n__declspec(dllexport) DWORD AmdPowerXpressRequestHighPerformance=1;\n'+'\n'.join(lines)+'\n')
            result=subprocess.run(cmd,capture_output=True,text=True)
            self.assertNotEqual(result.returncode,0)
            self.assertIn('redefinition of',result.stderr);self.assertIn('NvOptimusEnablement',result.stderr);self.assertIn('AmdPowerXpressRequestHighPerformance',result.stderr)
    def test_blocking_error_visible_even_with_long_warnings(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'compilation_host.o.log'
            def run(args,**kw):
                kw['stdout'].write(b"live_v098.c:165:29: error: redefinition of 'NvOptimusEnablement'\n"+b'warning: fixture\n'*2000)
                return SimpleNamespace(returncode=1)
            stream=io.StringIO()
            with patch.object(host.subprocess,'run',side_effect=run), contextlib.redirect_stdout(stream):
                with self.assertRaisesRegex(RuntimeError,'Premiere erreur.*NvOptimusEnablement'):host.command(['gcc'],p)
            self.assertIn('ERREURS BLOQUANTES',stream.getvalue());self.assertIn('error: redefinition',stream.getvalue().split('ERREURS BLOQUANTES')[-1])
            self.assertIn('error: redefinition',p.read_text())
    def test_release_number_consistent(self):
        self.assertIn('0.0.104',(ROOT/'live_v098.c').read_text()) # validated core
        for name in ('publish_v100.py','player_v100.py','Publication_V100.ps1'):
            s=(ROOT/name).read_text(encoding='utf-8-sig');self.assertIn('1.0.0',s);self.assertNotIn('0.0.101',s)
        self.assertIn('RAPPORT_RUNANDGUN_V1.0.0_', (ROOT/'player_v100.py').read_text())
if __name__=='__main__':unittest.main()
