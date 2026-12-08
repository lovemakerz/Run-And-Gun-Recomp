import json,sys,tempfile,subprocess,shutil,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import lancer_pc_v098 as host
class Display103(unittest.TestCase):
 def test_menu_preview_and_extent(self):
  source=r'''#include "ui_v098.h"
#include "preview_v089.h"
#include "multipass_policy_v087.h"
#include <assert.h>
int main(void){
 for(unsigned i=0;i<2;i++)for(unsigned m=0;m<2;m++){
  assert(rg_present_choice(0,i,m)==(m?1u:i?0u:2u));assert(rg_present_choice(1,i,m)==2);assert(rg_present_choice(2,i,m)==(i?0u:m?1u:2u));}
 unsigned w=2560,h=1440;rg_mp_output_size(1,&w,&h);assert(w==1920&&h==1080);rg_mp_output_size(2,&w,&h);assert(w==1280&&h==720);
 w=1920;h=1440;rg_mp_output_size(2,&w,&h);assert(w==960&&h==720);w=640;h=480;rg_mp_output_size(2,&w,&h);assert(w==640&&h==480);w=3840;h=2160;rg_mp_output_size(0,&w,&h);assert(w==3840&&h==2160);
 RGMenu m={.open=1,.page=1,.shader_mask=1u<<14};unsigned a=1;assert(rg_graphics_preset_apply(&m,&a,RG_PRESET_WIDE_HD));
 assert(rg_mouse_apply(&m,(RGMouseAction){RG_MENU_VSYNC,RG_M_RIGHT},&a,1)==1&&m.vsync==1&&!m.custom);
 assert(rg_mouse_apply(&m,(RGMouseAction){RG_MENU_MP_CAP,RG_M_RIGHT},&a,1)==1&&m.mp_cap==1&&m.custom&&m.resolution==3);
 assert(rg_graphics_preset_current(&m,a,1)==RG_PRESET_CUSTOM);assert(rg_graphics_preset_apply(&m,&a,RG_PRESET_43_HD));assert(!m.mp_cap&&!m.custom&&m.vsync==1&&a==0&&m.crt==14);
 RGPreviewGraphics g={0,3,14,100,0,1920,1080,1,0},b=g;b.vsync=2;assert(!rg_preview_graphics_equal(g,b));b=g;b.mp_cap=2;assert(!rg_preview_graphics_equal(g,b));return 0;
}'''
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);(p/'t.c').write_text(source)
   for cc in ('gcc','clang'):
    if shutil.which(cc):subprocess.run([cc,'-std=c11','-Wall','-Wextra','-Werror','-I',str(ROOT),str(p/'t.c'),'-o',str(p/cc)],check=True);subprocess.run([str(p/cc)],check=True)
 def test_portable_preferences(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'saves'/'menu.json';log=Path(d)/'host.log'
   self.assertEqual(host.read_display_options(p),{'vsync':0,'mp_cap':0})
   log.write_text('LIVE_MENU_SETTINGS aspect=1 crt=14 strength=100 volume=90 resolution=3 crt_grid=0\nLIVE_PRESET_CUSTOM 1\nLIVE_DISPLAY_OPTIONS vsync=2 mp_cap=1\n')
   host.remember_menu(p,log);self.assertEqual(host.read_display_options(p),{'vsync':2,'mp_cap':1});self.assertEqual(host.read_menu(p)['resolution'],3);self.assertTrue(host.read_preset_custom(p))
   log.write_text('LIVE_MENU_SETTINGS aspect=1 crt=14 strength=100 volume=90 resolution=3 crt_grid=0\nLIVE_DISPLAY_OPTIONS vsync=99 mp_cap=4\n');host.remember_menu(p,log);self.assertEqual(host.read_display_options(p),{'vsync':2,'mp_cap':1})
 def test_gpu_wiring(self):
  s=(ROOT/'crt_vulkan_v087.h').read_text();self.assertIn('rg_vk_swap_pref!=menu.vsync',s);self.assertIn('rg_present_choice(menu.vsync,immediate,mailbox)',s);self.assertIn('VK_FORMAT_FEATURE_BLIT_SRC_BIT|VK_FORMAT_FEATURE_BLIT_DST_BIT',s);self.assertIn('if(rg_mp_can_blit)rg_mp_output_size(menu.mp_cap',s)
  s=(ROOT/'multipass_v087.h').read_text();self.assertIn('vkCmdBlitImage(rg_mp_copy_cmd',s);self.assertIn('vkCmdCopyImage(rg_mp_copy_cmd',s);self.assertIn('rect.x+rect.w,rect.y+rect.h,1',s)
if __name__=='__main__':unittest.main()
