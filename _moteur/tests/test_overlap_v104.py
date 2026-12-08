import re, shutil, subprocess, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class GPUOverlap104(unittest.TestCase):
 def test_fence_state_actual_helper(self):
  source=(ROOT/'crt_vulkan_v087.h').read_text()
  helper=source[source.index('static VkResult rg_vk_finish_pending(void)'):source.index('#ifdef RG_MULTIPASS',source.index('static VkResult rg_vk_finish_pending(void)'))]
  prefix=r'''#include <assert.h>
#include <stdint.h>
typedef int VkResult;
#define VK_SUCCESS 0
#define VK_TRUE 1
static unsigned rg_vk_pending;
static int vd=1,rg_frame_fence=2,calls,result;
static VkResult vkWaitForFences(int d,int n,int *f,int all,uint64_t t){assert(d==1&&n==1&&*f==2&&all==1&&t==UINT64_MAX);calls++;return result;}
'''
  suffix=r'''int main(void){assert(rg_vk_finish_pending()==0&&calls==0);rg_vk_pending=1;result=-4;assert(rg_vk_finish_pending()==-4&&rg_vk_pending&&calls==1);result=0;assert(rg_vk_finish_pending()==0&&!rg_vk_pending&&calls==2);assert(rg_vk_finish_pending()==0&&calls==2);return 0;}'''
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'fence.c';p.write_text(prefix+helper+suffix)
   for cc in ('gcc','clang'):
    if shutil.which(cc):subprocess.run([cc,'-std=c11','-Wall','-Wextra','-Werror',str(p),'-o',str(Path(d)/cc)],check=True);subprocess.run([str(Path(d)/cc)],check=True)
 def test_resource_reuse_order(self):
  source=(ROOT/'crt_vulkan_v087.h').read_text();p=source[source.index('static int crt_present('):source.index('#undef RG_VK_TRY')]
  self.assertLess(p.index('rg_vk_finish_pending()'),p.index('rg_mp_prepare('));self.assertLess(p.index('rg_vk_finish_pending()'),p.index('vkAcquireNextImageKHR('));self.assertLess(p.index('rg_vk_finish_pending()'),p.index('uint32_t *pixels_vk=vmap'))
  self.assertLess(p.index('vkResetFences('),p.index('vkQueueSubmit('));self.assertLess(p.index('vkQueueSubmit('),p.index('rg_vk_pending=1'));self.assertIn('submit_count!=3||menu.open||rg_vk_sync_gpu',p);self.assertIn('pSignalSemaphores=&vdone[index]',p)
  self.assertIn('if(vkDeviceWaitIdle)vkDeviceWaitIdle(vd);rg_vk_pending=0;',source)
 def test_window_script_keeps_ordinary_input(self):
  source=(ROOT/'live_v098.c').read_text();self.assertIn('script_mode=!strcmp(mode,"script")||!strcmp(mode,"window_script")',source);self.assertIn('headless=!strcmp(mode,"script")||!strcmp(mode,"headless")',source);self.assertEqual(source.count('if(!script_mode){ports[1]=(uint8_t)~keys;ports[4]=(uint8_t)~coin;}'),2)
  import player_v100 as player
  lines=[tuple(map(int,l.split())) for l in player.BENCHMARK_MATCH_INPUTS.splitlines()];self.assertTrue(lines);self.assertTrue(all(0<=a<b<=3600 and 0<=p<5 and 0<m<=255 for a,b,p,m in lines))
if __name__=='__main__':unittest.main()
