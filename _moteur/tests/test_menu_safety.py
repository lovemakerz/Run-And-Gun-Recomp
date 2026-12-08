import pathlib, subprocess, tempfile, shutil, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
class MenuSafety(unittest.TestCase):
 def run_c(self,src):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d);(p/'t.c').write_text(src)
   for cc in ('gcc','clang'):
    if shutil.which(cc):
     subprocess.run([cc,'-std=c11','-Wall','-Wextra','-Werror','-I',str(ROOT),str(p/'t.c'),'-o',str(p/cc)],check=True)
     subprocess.run([str(p/cc)],check=True)
 def test_no_single_or_held_combination_quits(self):
  self.run_c(r'''#include "ui_v098.h"
#include <assert.h>
int main(void){
 for(unsigned b=0;b<128;b++)for(unsigned open=0;open<2;open++)for(unsigned modal=0;modal<2;modal++){
  if(!open&&modal)continue;
  unsigned aspect=1; RGMenu m={.open=open,.row=RG_MENU_QUIT,.confirm=modal,.crt=3,.resolution=1,.strength=70};
  unsigned a=rg_menu_input(&m,b,&aspect,1); assert(a!=4&&!m.quit);
  for(int i=0;i<20;i++){a=rg_menu_input(&m,b,&aspect,1);assert(a!=4&&!m.quit);}
 }
 return 0;
}''')
 def test_deliberate_confirmation(self):
  self.run_c(r'''#include "ui_v098.h"
#include <assert.h>
int main(void){unsigned a=1;RGMenu m={.open=1,.row=RG_MENU_QUIT};
 assert(!rg_menu_input(&m,RG_M_OK,&a,1)&&m.confirm==1);
 assert(!rg_menu_input(&m,RG_M_OK,&a,1)&&!m.quit);
 rg_menu_input(&m,0,&a,1);assert(!rg_menu_input(&m,RG_M_OK,&a,1)&&!m.confirm&&!m.quit);
 rg_menu_input(&m,0,&a,1);rg_menu_input(&m,RG_M_OK,&a,1);rg_menu_input(&m,0,&a,1);
 assert(!rg_menu_input(&m,RG_M_LEFT|RG_M_OK,&a,1)&&m.confirm==1&&!m.quit);
 rg_menu_input(&m,0,&a,1);assert(!rg_menu_input(&m,RG_M_LEFT,&a,1)&&m.confirm==2);
 rg_menu_input(&m,0,&a,1);assert(rg_menu_input(&m,RG_M_OK,&a,1)==4&&m.quit);
 m=(RGMenu){.open=1,.row=RG_MENU_PRESET};assert(!rg_menu_input(&m,RG_M_UP|RG_M_OK,&a,1)&&m.row==RG_MENU_QUIT&&!m.confirm);
 return 0;
}''')
 def test_mouse_modal_and_layout(self):
  self.run_c(r'''#include "ui_v098.h"
#include <assert.h>
int main(void){
 for(int w=640;w<=3840;w+=320)for(int h=360;h<=2160;h+=120)for(unsigned p=0;p<5;p++){
 RGMenuLayout l=rg_menu_layout_page(w,h,p);assert(l.w&&l.step>0);
 unsigned count;const unsigned *rows=rg_page_rows(p,&count);assert(count==l.count);
 for(unsigned i=0;i<count;i++){
 int y=rg_menu_row_y(l,i);assert(y>=l.top&&y+l.step<l.footer);
 assert(rg_menu_row_at(l,l.x+16,y)==(int)rows[i]);assert(rg_menu_row_at(l,l.x+16,y+l.step-1)==(int)rows[i]);
 if(rg_menu_group_start(p,i))assert(rg_menu_row_at(l,l.x+16,y-1)==-1);
 }
 assert(!rg_mouse_hit(l,l.x+l.w/2,l.footer,2,0).button);
 assert(rg_mouse_hit(l,l.x+16,l.footer,2,0).button==RG_M_QUIT_CLICK);
 assert(rg_mouse_hit(l,l.x+l.w-16,l.footer,2,0).button==RG_M_BACK);
 }
 unsigned a=1;RGMenu m={.open=1,.row=RG_MENU_QUIT};RGMenuLayout l=rg_menu_layout(1280,720);
 assert(!rg_mouse_apply(&m,(RGMouseAction){RG_MENU_QUIT,RG_M_OK},&a,1)&&m.confirm==1);
 assert(!rg_mouse_apply(&m,(RGMouseAction){RG_MENU_QUIT,RG_M_OK},&a,1)&&!m.quit);
 assert(rg_mouse_apply(&m,rg_mouse_hit(l,l.x+16,l.footer,2,0),&a,1)==4&&m.quit);
 return 0;
}''')
 def test_host_guards(self):
  s=(ROOT/'live_v098.c').read_text();self.assertIn('case WM_CLOSE:fprintf',s);self.assertNotIn('case WM_CLOSE:quit=1',s);self.assertIn('pending_page==menu.page&&pending_modal==rg_modal()&&!input_edge',s);self.assertIn('LIVE_QUIT_SOURCE confirmed_menu',s);self.assertIn('LIVE_QUIT_REQUEST source=menu_input',s);self.assertIn('rg_menu_row_y(layout,line_idx)',s)
if __name__=='__main__':unittest.main()
