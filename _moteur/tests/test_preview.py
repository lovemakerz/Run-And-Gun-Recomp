import pathlib, subprocess, tempfile, shutil, unittest, sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import lancer_pc_v098 as launch
class Preview(unittest.TestCase):
 def compile_run(self,source,extra=()):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d);(p/'t.c').write_text(source)
   for cc in ('gcc','clang'):
    if shutil.which(cc):
     subprocess.run([cc,'-std=c11','-O2','-Wall','-Wextra','-Werror','-I',str(ROOT),str(p/'t.c'),*map(str,extra),'-o',str(p/cc)],check=True)
     subprocess.run([str(p/cc)],check=True)
 def test_keys(self):
  self.compile_run(r'''#include <assert.h>
#include "preview_v089.h"
int main(void){
 RGPreviewRaster a=rg_preview_raster(1,1,2,5,0),b=rg_preview_raster(1,3,2,5,0),c=rg_preview_raster(0,3,2,5,0);
 assert(a.wide&&a.scale==1&&b.wide&&b.scale==3&&!c.wide&&c.scale==3);
 assert(!rg_preview_raster_equal(a,b)&&!rg_preview_raster_equal(b,c)&&rg_preview_raster_equal(a,a));
 assert(rg_preview_raster_equal(rg_preview_raster(1,3,1,0,0),rg_preview_raster(0,1,1,0,0)));
 assert(rg_preview_raster(2,3,1,0,0).wide==1&&rg_preview_raster(2,3,1,0,0).scale==1);
 RGPreviewGraphics g={1,3,14,100,0,1920,1080,0,0},h=g;
 assert(rg_preview_graphics_equal(g,h));h.crt=3;assert(!rg_preview_graphics_equal(g,h));h=g;h.strength=70;assert(!rg_preview_graphics_equal(g,h));h=g;h.grid=1;assert(!rg_preview_graphics_equal(g,h));h=g;h.w=1280;assert(!rg_preview_graphics_equal(g,h));
 RGPreviewPanel p={0},q=p;assert(rg_preview_panel_equal(p,q));q.row=1;assert(!rg_preview_panel_equal(p,q));q=p;q.volume=70;assert(!rg_preview_panel_equal(p,q));q=p;q.aspect=1;assert(!rg_preview_panel_equal(p,q));
 return 0;
}''')
 def test_actual_raster(self):
  self.compile_run(r'''#define RG_TEST_PREVIEW 1
#include "live_v098.c"
#include <assert.h>
static unsigned char state[RG_FRAME_BYTES],original[RG_FRAME_BYTES];
static unsigned char expected[RG_HD_MAX_PIXELS*3];
int main(void){
 memcpy(state,"RGV10",5);memcpy(state+RG_PREFIX,"EXT11",5);
 for(size_t i=5;i<RG_PREFIX-0x1000;i++)state[i]=(unsigned char)(i*13u);
 for(size_t i=RG_PREFIX+5;i<RG_PREFIX+5+0x20000;i++)state[i]=(unsigned char)(i*11u);
 for(size_t i=0;i<sizeof terrain;i++)terrain[i]=(unsigned char)(i*17u+13u);
 for(size_t i=0;i<sizeof text;i++)text[i]=(unsigned char)(i*19u+7u);
 memcpy(original,state,sizeof state);scene_mode=2;scene_stage=5;sprite_frame=777;crowd_frames=3;crowd_total=4;
 for(unsigned w=0;w<2;w++)for(unsigned n=1;n<=3;n++){
  RGPreviewRaster r={w,n};assert(pause_render_snapshot(state,sizeof state,777,r));
  assert(wide_active==w&&render_scale==n);assert(display_width()==(w?RG_WIDE_W:RG_W)*n&&display_height()==RG_H*n);
  if(n>1)assert(rg_render_hd_packed_v077(state,sizeof state,terrain,sprites,text,expected,w,w,NULL,w,w,n,NULL));
  else if(w)assert(rg_render_wide_trace_v077(state,sizeof state,terrain,sprites,text,expected,1,NULL,1,NULL,NULL,1));
  else assert(rg_render(state,sizeof state,terrain,sprites,text,expected));
  assert(!memcmp(expected,display_rgb(),(size_t)display_width()*display_height()*3));
  assert(!memcmp(original,state,sizeof state)&&sprite_frame==777&&rendered==0&&wide_frames==0&&crowd_frames==3&&crowd_total==4);
 }
 return 0;
}''', ['-DRG_LIVE',ROOT/'renderer_v060.c',ROOT/'renderer_wide_v077.c','-ffunction-sections','-fdata-sections','-Wl,--gc-sections','-pthread','-lX11','-lm'])
 def test_wiring(self):
  s=(ROOT/'live_v098.c').read_text();self.assertEqual(s.count('host_pause_if_needed(state,size,frame)'),2);self.assertIn('if(graphics_changed||panel_changed||pause_repaint||retry_ready)',s);self.assertIn('if(graphics_changed){pause_gpu_valid=0',s);self.assertIn('if(pause_active)pause_repaint=1',s);self.assertIn('BitBlt(dc,0,0,w,h,mem,0,0,SRCCOPY)',s);self.assertNotIn('Actif sur le terrain après reprise',s);self.assertIn('pause_retry_count<8',s)
 def test_defaults(self):
  with tempfile.TemporaryDirectory() as d:
   self.assertEqual(launch.read_menu(pathlib.Path(d)/'menu.json'),dict(aspect=1,crt=3,strength=70,volume=100,resolution=1,crt_grid=0))
if __name__=='__main__':unittest.main()
