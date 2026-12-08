import pathlib,subprocess,tempfile,shutil,unittest,sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import publish_v100 as pub,lancer_pc_v098 as host
class UI(unittest.TestCase):
 def test_mouse_and_startup(self):
  source=r'''#include "ui_v098.h"
#include <assert.h>
#include <string.h>
int main(void){
 for(int w=640;w<=3840;w*=2)for(int h=360;h<=2160;h*=2){
 RGMenuLayout l=rg_menu_layout(w,h);assert(l.w&&l.step>0);
 unsigned count;const unsigned *rows=rg_page_rows(0,&count);for(unsigned j=0;j<count;j++){unsigned row=rows[j];
 int y=rg_menu_row_y(l,j)+l.step/2;RGMouseAction a=rg_mouse_hit(l,l.x+16,y,0,0);
 assert(a.row==(int)row&&a.button==(rg_menu_adjustable(row)?RG_M_RIGHT:RG_M_OK));
 if(rg_menu_adjustable(row)){a=rg_mouse_hit(l,l.x+l.w/2+1,y,0,0);assert(a.row==(int)row&&a.button==RG_M_LEFT);}
 }
 assert(!rg_mouse_hit(l,l.x+16,l.top-1,0,0).button);
 assert(!rg_mouse_hit(l,l.x+16,l.footer,0,0).button);
 assert(rg_mouse_hit(l,l.x+16,l.footer,1,0).button==RG_M_OK);
 assert(rg_mouse_hit(l,l.x+l.w-16,l.footer,1,0).button==RG_M_BACK);
 assert(!rg_mouse_hit(l,l.x+16,l.top,1,0).button);
 }
 RGMenu m={.open=1,.resolution=1,.crt=3,.strength=70,.volume=100,.shader_mask=(1u<<14),.prev=RG_M_RIGHT};unsigned aspect=1;
 assert(rg_mouse_apply(&m,(RGMouseAction){RG_MENU_PRESET,RG_M_RIGHT},&aspect,1)==7&&m.crt==14&&m.resolution==3&&m.prev==RG_M_RIGHT);
 assert(rg_mouse_apply(&m,(RGMouseAction){RG_MENU_PRESET,RG_M_RIGHT},&aspect,1)==7&&aspect==0&&m.crt==3);
 assert(rg_mouse_apply(&m,(RGMouseAction){RG_MENU_RESOLUTION,RG_M_RIGHT},&aspect,1)==1&&m.custom&&m.resolution==2);
 assert(rg_mouse_apply(&m,(RGMouseAction){RG_MENU_RESOLUTION,RG_M_RIGHT},&aspect,1)==1&&m.resolution==3);
 assert(rg_mouse_apply(&m,(RGMouseAction){RG_MENU_LANGUAGE,RG_M_RIGHT},&aspect,1)==1&&m.language==1);
 assert(rg_mouse_apply(&m,(RGMouseAction){RG_MENU_SERVICE,RG_M_OK},&aspect,1)==0&&m.service_confirm);
 assert(rg_mouse_apply(&m,(RGMouseAction){-1,RG_M_BACK},&aspect,1)==0&&!m.service_confirm);
 assert(rg_mouse_apply(&m,(RGMouseAction){RG_MENU_QUIT,RG_M_OK},&aspect,1)==0&&m.confirm);
 assert(rg_mouse_apply(&m,(RGMouseAction){-1,RG_M_BACK},&aspect,1)==0&&!m.confirm&&!m.quit);
 assert(rg_mouse_apply(&m,(RGMouseAction){RG_MENU_RESET,RG_M_OK},&aspect,1)==3&&aspect==1&&m.resolution==1&&!m.custom);
 assert(rg_mouse_apply(&m,(RGMouseAction){RG_MENU_RESUME,RG_M_OK},&aspect,1)==5&&!m.open);
 assert(rg_mouse_apply(&m,(RGMouseAction){RG_MENU_QUIT,RG_M_OK},&aspect,1)==0&&!m.confirm);
 assert(!rg_startup_hint_visible(0,1,0));assert(rg_startup_hint_visible(1,4000000001ull,0));assert(!rg_startup_hint_visible(1,5000000001ull,0));assert(!rg_startup_hint_visible(1,2,1));
 assert(strstr(rg_startup_help(rg_language_effective(0,0x040c)),"Échap"));assert(strstr(rg_startup_help(rg_language_effective(0,0x0409)),"Esc"));assert(strstr(rg_startup_help(2),"START + SELECT"));
 return 0;
}'''
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d);(p/'t.c').write_text(source)
   for cc in ('gcc','clang'):
    if shutil.which(cc):
     subprocess.run([cc,'-std=c11','-Wall','-Wextra','-Werror','-I',str(ROOT),str(p/'t.c'),'-o',str(p/cc)],check=True)
     subprocess.run([str(p/cc)],check=True)
 def test_wiring(self):
  s=(ROOT/'live_v098.c').read_text();self.assertNotIn('WS_DISABLED',s);self.assertIn('MapWindowPoints(window,hwnd,&p,1)',s);self.assertIn('menu_action(rg_mouse_apply',s);self.assertIn('else if(startup_visible())startup_panel(back_dc',s);self.assertIn('if(changed||kind==1)',s);self.assertIn('RG_STARTUP_HINT_NS',s)
 def test_publication_version(self):
  self.assertIn('player_v100.py',pub.MODULES);self.assertIn('lancer_pc_v098.py',pub.MODULES)
  s=(ROOT/'lancer_pc_v098.py').read_text();self.assertIn("s['schema']=98",s);self.assertIn("'live_v098.c','ui_v098.h'",s);self.assertIn('manifest_v098.json',s)
  self.assertIn('publication_build_v098',(ROOT/'publish_v100.py').read_text());self.assertIn('player_v100.py',(ROOT/'launch_gui_v100.c').read_text());self.assertIn('publish_v100.py',(ROOT/'Publication_V100.ps1').read_text(encoding='utf-8-sig'))
if __name__=='__main__':unittest.main()
