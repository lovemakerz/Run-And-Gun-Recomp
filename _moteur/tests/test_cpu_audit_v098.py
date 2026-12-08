import os,re,sys,tempfile,subprocess,shutil,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from native_v098 import m68_audit,z80_audit
from audit import main_image,read_archives
class Audit98(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  folder=os.environ.get('RG_TEST_ROMS')
  cls.roms=read_archives(Path(folder))[1]['rungun.zip'] if folder else None
 def test_main_tables(self):
  if not self.roms:self.skipTest('Original ROM required')
  b,r=m68_audit(main_image(self.roms));self.assertEqual((len(b),r['translated'],r['entries'],r['unique_targets'],r['new_targets']),(1153,49993,86,62,49));self.assertEqual(len(r['remaining_boundaries']),196);self.assertEqual(len(r['register_dispatch_sites']),212);self.assertFalse(r['coverage_complete']);self.assertEqual(r['static_graph']['explicit_roots'],940);self.assertEqual(r['static_graph']['reachable_translated'],46536);self.assertEqual(r['static_graph']['reached_boundaries'],[]);self.assertEqual(r['static_graph']['unknown_direct_targets'],[]);self.assertNotIn(0x33a52,b);self.assertIn(0x3d3e,b);self.assertIn(0xbfd0,b);self.assertIn(0xf34e,b);self.assertIn(0xfc70,b)
 def test_sound_tables(self):
  if not self.roms:self.skipTest('Original ROM required')
  z,r=z80_audit(self.roms['247a05']);self.assertEqual((len(z.blocks),r['new_blocks']),(6042,31));self.assertEqual(len(r['register_dispatch_sites']),3);self.assertEqual(r['remaining_boundaries'],{});self.assertFalse(r['coverage_complete']);self.assertTrue(all(x in z.blocks for x in (0x6cc1,0x6c85,0x6ca2,0x6c06)))
 def test_cursor_policy(self):
  # Compile the actual Win32 cursor helpers against a focused simulated API.
  # No cursor visibility counter; no global side effect when outside our client.
  s=(ROOT/'live_v098.c').read_text();a=s.index('static void rg_apply_cursor');b=s.index('static RGMousePosition',a)
  prefix=r'''#include <assert.h>
#include <stddef.h>
typedef int HWND; typedef struct {int x,y;} POINT; typedef struct {int left,top,right,bottom;} RECT;
static HWND hwnd=1,under=1;static POINT pos={5,5};static int calls,visible=-1;static struct {int open;} menu;
#define IDC_ARROW 32512
static void *LoadCursor(void *x,int id){(void)x;assert(id==IDC_ARROW);return (void*)1;}
static void SetCursor(void *p){calls++;visible=p!=NULL;}
static int GetCursorPos(POINT *p){*p=pos;return 1;}
static HWND WindowFromPoint(POINT p){(void)p;return under;}
static int IsChild(HWND p,HWND c){return p==1&&c==2;}
static int ScreenToClient(HWND h,POINT *p){(void)h;(void)p;return 1;}
static int GetClientRect(HWND h,RECT *r){(void)h;*r=(RECT){0,0,10,10};return 1;}
static int PtInRect(const RECT*r,POINT p){return p.x>=r->left&&p.y>=r->top&&p.x<r->right&&p.y<r->bottom;}
'''
  suffix=r'''int main(void){rg_refresh_cursor();assert(!visible&&calls==1);menu.open=1;rg_refresh_cursor();assert(visible&&calls==2);under=2;menu.open=0;rg_refresh_cursor();assert(!visible&&calls==3);under=3;menu.open=1;rg_refresh_cursor();assert(calls==3);under=1;pos.y=15;rg_refresh_cursor();assert(calls==3);pos.y=3;rg_refresh_cursor();assert(visible&&calls==4);return 0;}'''
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'cursor.c';p.write_text(prefix+s[a:b]+suffix)
   for cc in ('gcc','clang'):
    if shutil.which(cc):subprocess.run([cc,'-Wall','-Wextra','-Werror','-std=c11',str(p),'-o',str(Path(d)/cc)],check=True);subprocess.run([str(Path(d)/cc)],check=True)
  self.assertEqual(s.count('WM_SETCURSOR'),2);self.assertIn('if(was_open!=menu.open)rg_refresh_cursor()',s);self.assertIn('hide_menu_overlay();rg_refresh_cursor()',s);self.assertNotIn('ShowCursor(',s)
