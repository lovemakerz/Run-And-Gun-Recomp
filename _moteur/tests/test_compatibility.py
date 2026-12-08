import io,hashlib,zipfile,unittest,subprocess,tempfile,shutil,sys,json
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import controls_settings_v098 as config,sdl_bundle_v098 as sdl,publish_v100 as pub
class Compatibility(unittest.TestCase):
 def run_c(self,source):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);(p/'test.c').write_text(source)
   for cc in ('gcc','clang'):
    if shutil.which(cc):
     subprocess.run([cc,'-O2','-std=c11','-Wall','-Wextra','-Werror','-march=x86-64','-mtune=generic','-I',str(ROOT),str(p/'test.c'),'-o',str(p/cc)],check=True)
     subprocess.run([str(p/cc)],check=True)
 def test_page_navigation(self):
  self.run_c(r'''#include "ui_v098.h"
#include <assert.h>
int main(void){
 RGMenu m={.resolution=1,.crt=3,.strength=70,.volume=100};unsigned a=1;
 rg_menu_input(&m,RG_M_TOGGLE,&a,1);assert(m.open&&m.row==RG_MENU_PRESET);
 rg_menu_input(&m,0,&a,1);rg_menu_input(&m,RG_M_DOWN,&a,1);assert(m.row==RG_MENU_RESUME);
 rg_menu_input(&m,RG_M_DOWN,&a,1);assert(m.row==RG_MENU_RESUME); // held key cannot race through menu
 rg_menu_input(&m,0,&a,1);rg_menu_input(&m,RG_M_DOWN,&a,1);assert(m.row==RG_MENU_GRAPHICS);
 rg_menu_input(&m,RG_M_OK,&a,1);assert(m.page==1&&m.row==RG_MENU_PRESET);
 for(unsigned page=0;page<=4;page++){
  unsigned n;const unsigned *rows=rg_page_rows(page,&n);
  for(int w=640;w<=2560;w*=2){RGMenuLayout l=rg_menu_layout_page(w,360,page);assert(l.count==n&&l.step>0);
   for(unsigned j=0;j<n;j++){RGMouseAction hit=rg_mouse_hit(l,l.x+16,rg_menu_row_y(l,j)+l.step/2,0,0);assert(hit.row==(int)rows[j]);}}
 }
 assert(rg_mouse_apply(&m,(RGMouseAction){RG_MENU_RESOLUTION,RG_M_RIGHT},&a,1)==1&&m.resolution==2&&m.custom);
 rg_mouse_apply(&m,(RGMouseAction){RG_MENU_BACK,RG_M_OK},&a,1);assert(m.page==0&&m.row==RG_MENU_GRAPHICS);
 rg_mouse_apply(&m,(RGMouseAction){RG_MENU_CONTROLS,RG_M_OK},&a,1);assert(m.page==2);
 rg_mouse_apply(&m,(RGMouseAction){RG_MENU_KEYBOARD,RG_M_OK},&a,1);assert(m.page==3);
 assert(rg_mouse_apply(&m,(RGMouseAction){RG_MENU_BIND4,RG_M_OK},&a,1)==8);
 rg_mouse_apply(&m,(RGMouseAction){RG_MENU_BACK,RG_M_OK},&a,1);assert(m.page==2&&m.row==RG_MENU_KEYBOARD);
 rg_mouse_apply(&m,(RGMouseAction){RG_MENU_PADMAP,RG_M_OK},&a,1);assert(m.page==4);
 assert(rg_mouse_apply(&m,(RGMouseAction){RG_MENU_BIND8,RG_M_OK},&a,1)==8);
 rg_mouse_apply(&m,(RGMouseAction){RG_MENU_BACK,RG_M_OK},&a,1);assert(m.page==2);
 rg_mouse_apply(&m,(RGMouseAction){RG_MENU_BACK,RG_M_OK},&a,1);assert(m.page==0);
 assert(rg_mouse_apply(&m,(RGMouseAction){RG_MENU_AUDIO_BUFFER,RG_M_LEFT},&a,1)==9);
 assert(!strstr(rg_startup_help(1),"ensemble")&&!strstr(rg_startup_help(2),"together"));
 return 0;
}''')
 def test_binding_mapping(self):
  self.run_c(r'''#include "controls_v098.h"
#include <assert.h>
int main(void){assert(rg_default_keys[8]=='5'&&rg_default_keys[7]==13);assert(rg_bound_game(1u<<13,rg_default_pad)==1);assert(rg_bound_game(1u<<14,rg_default_pad)==2);assert(rg_bound_game(1u<<11,rg_default_pad)==4);assert(rg_bound_game(1u<<12,rg_default_pad)==8);assert(rg_bound_game((1u<<0)|(1u<<6),rg_default_pad)==144);unsigned custom[9]={13,14,11,12,3,2,1,6,4};assert(rg_bound_game(1u<<3,custom)==16);assert(rg_bind_mask(99)==0);return 0;}''')
 def test_simd_pixels(self):
  self.run_c(r'''#include "pixel_pack_v098.h"
#include <assert.h>
#include <stdlib.h>
#include <stdio.h>
int main(void){
 for(size_t n=1;n<8193;n=n<80?n+1:n*2+1){uint8_t *rgb=malloc(n*3);uint32_t *a=malloc(n*4),*b=malloc(n*4);assert(rgb&&a&&b);for(size_t i=0;i<n*3;i++)rgb[i]=(uint8_t)(i*131u+i/17u);for(unsigned mode=0;mode<2;mode++){uint32_t alpha=mode?0xff000000u:0;rg_pack_scalar(a,rgb,n,alpha);rg_pack_pixels(b,rgb,n,alpha);assert(!memcmp(a,b,n*4));unsigned tier=rg_pack_cpu_tier();if(tier>=1){rg_pack_ssse3(b,rgb,n,alpha);assert(!memcmp(a,b,n*4));}if(tier>=2){rg_pack_avx2(b,rgb,n,alpha);assert(!memcmp(a,b,n*4));}}free(rgb);free(a);free(b);}
 printf("SIMD available: %s\n",rg_pack_tier_name(rg_pack_cpu_tier()));return 0;
}''')
 def test_audio_prefill(self):
  self.run_c(r'''#include "audio_prefill_v055.h"
#include <assert.h>
int main(void){for(unsigned n=4;n<=12;n+=4){RGPrefill p={.threshold=n*512};assert(!rg_prefill_ready(&p,0,n*512-1));assert(rg_prefill_ready(&p,0,n*512));rg_prefill_submitted(&p);assert(rg_prefill_ready(&p,1,0));assert(!rg_prefill_ready(&p,0,0));assert(p.underruns==1);}return 0;}''')
 def test_settings_roundtrip(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'saves'/'controls.json';l=Path(d)/'run.log';self.assertEqual(config.read(p),config.DEFAULT);v=config.DEFAULT.copy();v[0]=2;v[1]=2;v[6]=65;v[15]=3
   l.write_text('LIVE_CONTROLS '+' '.join(map(str,v))+'\nLIVE_CONTROLS 999\n');config.remember(p,l);self.assertEqual(config.read(p),v)
   bad=v.copy();bad[6]=27;l.write_text('LIVE_CONTROLS '+' '.join(map(str,bad)));config.remember(p,l);self.assertEqual(config.read(p),v)
   p.write_text('{');self.assertEqual(config.read(p),config.DEFAULT)
 def test_sdl_bundle_integrity(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);f=io.BytesIO();binary=bytearray(128);binary[:2]=b'MZ';binary[60:64]=(64).to_bytes(4,'little');binary[64:70]=b'PE\x00\x00\x64\x86'
   with zipfile.ZipFile(f,'w') as z:z.writestr('SDL2.dll',binary);z.writestr('LICENSE.txt','zlib fixture')
   raw=f.getvalue()
   with patch.object(sdl,'SHA',hashlib.sha256(raw).hexdigest()),patch.object(sdl,'fetch',return_value=raw) as fetch:
    sdl.install(p/'cache',p/'engine');sdl.install(p/'cache',p/'engine2');fetch.assert_called_once();self.assertEqual((p/'engine'/'SDL2.dll').read_bytes(),binary);self.assertTrue((p/'engine'/'SDL2_LICENSE.txt').exists());self.assertRaises(ValueError,sdl.extract,b'bad',p/'bad')
 def test_gpu_and_cpu_wiring(self):
  s=(ROOT/'crt_vulkan_v087.h').read_text();self.assertIn('vkCmdCopyBuffer(vcmd,vin,vgpu',s);self.assertIn('VK_ACCESS_SHADER_READ_BIT',s);self.assertIn('vkWaitForFences(vd,1,&rg_frame_fence',s);self.assertIn('return rg_vk_last_frame',s);self.assertNotIn('RG_VK_TRY(vkQueueWaitIdle(vq))',s)
  s=(ROOT/'live_v098.c').read_text();self.assertIn('if(!next&&!rg_render',s);self.assertIn('rg_sdl_poll',s);self.assertIn('rg_keyboard_game()',s);self.assertIn('rg_wait_tail(deadline)',s);self.assertIn('NvOptimusEnablement=1',s)
  self.assertIn('controls_settings_v098.py',pub.MODULES);self.assertIn('install_sdl(', (ROOT/'publish_v100.py').read_text())
if __name__=='__main__':unittest.main()
