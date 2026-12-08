import json,os,sys,tempfile,unittest,zipfile
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import player_v100 as player, publish_v100 as pub, release_assets_v090 as assets

class PerformanceTests(unittest.TestCase):
 def test_shader_selection(self):
  s=(ROOT/'crt_vulkan_v075.comp').read_text();self.assertIn('layout(constant_id=0) const uint rg_shader_mode=0xffffffffu;',s)
  self.assertEqual(s.count('p.mode'),1);self.assertIn('rg_shader_mode==0xffffffffu?p.mode:rg_shader_mode',s)
  host=(ROOT/'crt_vulkan_v087.h').read_text();self.assertIn('rg_vk_make_pipeline(UINT32_MAX)',host);self.assertIn('vkCmdBindPipeline(vcmd,VK_PIPELINE_BIND_POINT_COMPUTE,selected_pipeline)',host);self.assertIn('vkDestroyPipeline(vd,rg_mode_pipelines[i],NULL)',host)
 def test_gpu_timing_and_hybrid_hints(self):
  s=(ROOT/'live_v098.c').read_text();self.assertIn('AmdPowerXpressRequestHighPerformance=1',s);self.assertIn('NvOptimusEnablement=1',s);self.assertIn('LIVE_FRAME_TIMING',s)
  s=(ROOT/'crt_vulkan_v087.h').read_text();self.assertIn('LIVE_VULKAN_ADAPTER',s);self.assertIn('rg_vk_timing_add(timing_mode,tb-ta,tc-tb,td-tc,te-td,tf-te,fence_ms)',s)
 def test_benchmark_isolated_and_fallback(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);engine=root/'engine';engine.mkdir();logs=root/'diagnostics';logs.mkdir();saves=root/'saves';saves.mkdir();(saves/'rungun.nv').write_bytes(b'private')
   for name in ('RunAndGun.exe',*assets.ASSETS):(engine/name).write_bytes(b'original')
   modes=[]
   def run(args,**kw):
    env=kw['env'];mode=int(env['RUNGUN_CRT']);modes.append((env['RUNGUN_LIVE'],mode));self.assertNotEqual(kw['cwd'],engine);self.assertNotIn('RUNGUN_EEPROM_SAVE',env);self.assertEqual(env['RUNGUN_RESOLUTION'],'3' if env['RUNGUN_LIVE']=='window_script' else '1');self.assertEqual(env['RUNGUN_SYNC_GPU'],'1' if len(modes)==8 else '0')
    (kw['cwd']/'eeprom.bin').write_bytes(b'test only');kw['stdout'].write(('LIVE END frame={0} rendered={0}\n'.format(env['RUNGUN_LIVE_LIMIT'])).encode());kw['stderr'].write(b'LIVE_VULKAN_GPU GPU slang=31\nLIVE_PERF frames=900\n');return SimpleNamespace(returncode=0)
   with patch.object(player,'ROOT',root),patch.object(player,'message',return_value=1),patch.object(player.os,'startfile',create=True),patch.object(player.subprocess,'CREATE_NO_WINDOW',0,create=True),patch.object(player.subprocess,'run',side_effect=run),patch('catalogue_v087.runtime_environment',return_value={}):player.performance_benchmark(engine,SimpleNamespace(ARGS=[]),logs)
   self.assertEqual(modes,[('headless',0),('window',0),('window',3),('window',14),('window',14),('window',14),('window',14),('window_script',14),('window_script',14)]);report=json.loads((logs/'benchmark.json').read_text());self.assertEqual(len(report['cases']),9);self.assertTrue(report['cases'][3]['shader_fallback']);self.assertFalse(report['cases'][2]['shader_fallback']);self.assertEqual((saves/'rungun.nv').read_bytes(),b'private');self.assertEqual((engine/'eeprom.bin').read_bytes(),b'original');self.assertFalse(list(logs.glob('benchmark-*')))
 def test_benchmark_packaged(self):
  s=(ROOT/'publish_v100.py').read_text();self.assertIn("'-DRG_BENCHMARK_LAUNCHER'",s);self.assertIn("'Diagnostic_Performance.exe'",s);self.assertIn('L" --benchmark"',(ROOT/'launch_gui_v100.c').read_text());self.assertIn('benchmark_done=bool(performance_benchmark(engine,host,logdir))', (ROOT/'player_v100.py').read_text())
if __name__=='__main__':unittest.main()
