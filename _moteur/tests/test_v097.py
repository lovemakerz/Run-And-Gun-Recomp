import pathlib,subprocess,tempfile,shutil,unittest,sys,os
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from native_v097 import gameplay_extension
from audit import main_image,read_archives
class V098(unittest.TestCase):
 def test_reopen_every_page_and_row(self):
  c=r'''#include "ui_v098.h"
#include <assert.h>
int main(void){unsigned a=1;RGMenu initial={0};rg_menu_input(&initial,RG_M_TOGGLE,&a,1);assert(initial.open&&initial.row==RG_MENU_PRESET);
 for(unsigned page=0;page<5;page++){unsigned n;const unsigned *rows=rg_page_rows(page,&n);for(unsigned i=0;i<n;i++){
 RGMenu m={.open=1,.page=page,.row=rows[i]};assert(rg_menu_input(&m,RG_M_TOGGLE,&a,1)==5&&!m.open);rg_menu_input(&m,0,&a,1);rg_menu_input(&m,RG_M_TOGGLE,&a,1);assert(m.open&&m.row==rows[i]&&m.page==page&&!m.confirm);}}
 RGMousePosition p={0};rg_mouse_anchor(&p,200,300);assert(!rg_mouse_motion(&p,200,300));assert(rg_mouse_motion(&p,201,300));assert(!rg_mouse_motion(&p,201,300));
 RGMenu m={.open=1,.page=1,.row=RG_MENU_CRT,.confirm=1};rg_menu_input(&m,RG_M_BACK,&a,1);assert(!m.confirm&&m.open&&m.page==1&&m.row==RG_MENU_CRT);
 return 0;}'''
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d);(p/'t.c').write_text(c)
   for cc in ('gcc','clang'):
    if shutil.which(cc):subprocess.run([cc,'-std=c11','-Wall','-Wextra','-Werror','-I',str(ROOT),str(p/'t.c'),'-o',str(p/cc)],check=True);subprocess.run([str(p/cc)],check=True)
 def test_full_table(self):
  d=os.environ.get('RG_TEST_ROMS')
  if not d:self.skipTest('Original ROM required')
  rom=main_image(read_archives(pathlib.Path(d))[1]['rungun.zip']);b,t=gameplay_extension(rom);self.assertEqual(len(b),54);self.assertEqual(len(t),32);self.assertEqual(len(set(t)),18);self.assertIn(0x1d854,b)
 def test_no_shader_quarantine_for_cpu_stop(self):
  s=(ROOT/'lancer_pc_v098.py').read_text();self.assertIn('if not stop and not smoke',s);self.assertIn("ROOT/'native_v098.py'",s)
 def test_cursor_anchor(self):
  s=(ROOT/'live_v098.c').read_text();self.assertIn('rg_anchor_cursor();',s);self.assertIn('rg_mouse_motion(&rg_hover_position',s);self.assertIn('LIVE_MENU_OPEN page=',s);self.assertIn('LIVE_WINDOW_CLEANUP',s)
