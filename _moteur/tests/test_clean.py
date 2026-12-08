import tempfile,unittest,subprocess,re,sys,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import catalogue_v087 as cat,cache_v098 as cache,lancer_pc_v098 as host
class Clean(unittest.TestCase):
 def test_win32_name_collision(self):
  # The real Win32 API exports mouse_event(DWORD,DWORD,DWORD,DWORD,ULONG_PTR).
  # Compile the actual new handler declaration against that prototype, and prove
  # the previous spelling cannot compile. This is a focused collision test, not a Win32 build.
  text=(ROOT/'live_v098.c').read_text();signature=re.search(r'static void rg_ui_mouse_event\([^\n{]+\)',text).group()
  prefix='typedef void *HWND; typedef unsigned UINT; typedef long long LPARAM;\nextern void mouse_event(unsigned long,unsigned long,unsigned long,unsigned long,unsigned long long);\n'
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'check.c'
   for cc in ('gcc','clang'):
    if not shutil.which(cc):continue
    p.write_text(prefix+signature+' {}\n');subprocess.run([cc,'-std=c11','-fsyntax-only',str(p)],check=True)
    p.write_text(prefix+signature.replace('rg_ui_mouse_event','mouse_event')+' {}\n');self.assertNotEqual(subprocess.run([cc,'-std=c11','-fsyntax-only',str(p)],capture_output=True).returncode,0)
  self.assertNotRegex(text,r'\bmouse_event\s*\(')
 def test_reuse_verified_assets(self):
  with tempfile.TemporaryDirectory() as d:
   d=Path(d);old=d/'RunAndGun_old';rom=old/'roms';rom.mkdir(parents=True);root=d/'RunAndGun_new'/'_moteur';root.mkdir(parents=True)
   src=old/'shaders_v084';revision='a'*40
   files={'librashader.dll':b'fixture dll','librashader.h':b'fixture header'}
   for name,data in files.items():cat.atomic_bytes(src/'runtime'/name,data)
   cat.json_write(src/'runtime'/'manifest.json',{'version':cat.LIBRA_VERSION,'archive_sha256':cat.LIBRA_SHA,'files':{n:cat.digest(b) for n,b in files.items()}})
   cat.json_write(src/'revision.json',{'commit':revision})
   for mode,(_,rel) in cat.PRESETS.items():
    data=f'preset {mode}'.encode();cat.atomic_bytes(src/'upstream'/revision/rel,data);cat.json_write(src/'installed'/f'{mode}.json',{'commit':revision,'preset':rel,'files':{rel:cat.digest(data)}})
   broken=cat.PRESETS[16][1];cat.atomic_bytes(src/'upstream'/revision/broken,b'corrupt')
   cat.atomic_bytes(old/'publication_cache_v090'/'python-embed.zip',b'python fixture')
   cache.reuse(root,rom,cat.digest(b'python fixture'))
   dest=root/'shaders_v084';self.assertTrue(cat.runtime_valid(dest));self.assertEqual(set(cat.installed(dest)),{12,13,14,15});self.assertEqual((root/'publication_cache_v090'/'python-embed.zip').read_bytes(),b'python fixture');self.assertEqual((src/'upstream'/revision/broken).read_bytes(),b'corrupt')
 def test_compile_error_exposes_log(self):
  import io,contextlib
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'compile.log';out=io.StringIO()
   with contextlib.redirect_stdout(out),self.assertRaises(RuntimeError):host.command([sys.executable,'-c','import sys; print("compiler diagnostic"); sys.exit(1)'],p)
   self.assertIn('compiler diagnostic',out.getvalue());self.assertIn('compile.log',out.getvalue())
if __name__=='__main__':unittest.main()
