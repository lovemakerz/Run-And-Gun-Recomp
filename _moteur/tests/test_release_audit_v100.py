import json,os,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import release_audit_v100 as cpu
import lancer_pc_v098 as host
import publish_v100 as pub

class ReleaseAudit(unittest.TestCase):
 def clean_trace(self,limit=240,wide=1,scale=3):
  return f'LIVE END frame={limit} rendered={limit//120}\n',f'LIVE_SCENE frame=120 scene=02/05/00 mode={wide} active={wide}\nLIVE_INTERNAL_RES frame=120 scale={scale} size=1536x672\nLIVE_SCENE frame=240 scene=02/0b/02 mode={wide} active={wide}\nEEPROM_RESULT commands=256 reads=256 writes=0 blocked=0 invalid=0 dirty=0\n'
 def test_valid_trace_and_hidden_cpu_faults(self):
  g,h=self.clean_trace();checks,_=cpu.assess(0,g,h,240,120,1,3,True);self.assertTrue(all(checks.values()))
  for fault in ('STOP PC=01d854 REASON=untranslated indirect target','Z80_STOP PC=6cc1 REASON=untranslated target'):
   checks,_=cpu.assess(0,fault+'\n'+g,h,240,120,1,3,True);self.assertFalse(checks['no_cpu_stop'])
 def test_reject_incomplete_and_wrong_scene(self):
  g,h=self.clean_trace();checks,_=cpu.assess(0,g.replace('rendered=2','rendered=1'),h.replace('02/05','02/04').replace('02/0b','02/03').replace('scale=3','scale=1'),240,120,1,3,True)
  for k in ('exact_end','match_reached','aspect_verified','resolution_verified','replay_reached'):self.assertFalse(checks[k])
 def test_scenarios_are_bounded_and_distinct(self):
  s=cpu.scenarios();self.assertEqual(len(s),5);self.assertEqual(sum(r[2] for r in s),91320)
  self.assertEqual({(r[3],r[4]) for r in s},{(0,1),(1,1),(1,3)});self.assertEqual(len(set(r[1] for r in s)),5)
  for name,script,limit,*_ in s:
   self.assertLessEqual(len(script.splitlines()),4096)
   for line in script.splitlines():
    start,end,port,mask=map(int,line.split());self.assertTrue(0<=start<end<=limit+1 and 0<=port<5 and 1<=mask<=255)
 def test_endurance_requires_observed_transitions(self):
  g,h=self.clean_trace(limit=1800);checks,_=cpu.assess(0,g,h,1800,120,1,3,False,name='long_continue');self.assertFalse(checks['continued_period'])
  def stages(seq):return ''.join(f'LIVE_SCENE frame={300+i*120} scene=02/{stage}/00 mode=1 active=1\n' for i,stage in enumerate(seq))
  extra=stages(('0d','06','05','07','03','05','0d','06','05'))
  checks,_=cpu.assess(0,g,h+extra,1800,120,1,3,False,name='long_continue');self.assertTrue(checks['continued_period'])
  checks,_=cpu.assess(0,g,h+extra,240,120,1,3,False,name='long_continue');self.assertFalse(checks['continued_period'])
  checks,_=cpu.assess(0,g,h+extra,1800,120,1,3,False,name='long_match');self.assertFalse(checks['period_end_and_selection'])
  checks,_=cpu.assess(0,g,h+stages(('0d','0f','00')),1800,120,1,3,False,name='long_match');self.assertTrue(checks['period_end_and_selection'])
 def test_fault_on_host_stream(self):
  g,h=self.clean_trace();checks,_=cpu.assess(0,g,h+'Z80_STOP PC=1234 REASON=untranslated target\n',240,120,1,3,False);self.assertFalse(checks['no_cpu_stop'])
 def build_fixture(self,root):
  folder=root/'build';folder.mkdir();logs=root/'logs';logs.mkdir()
  for n in cpu.ASSETS:(folder/n).write_bytes(bytes(128) if n=='eeprom.bin' else b'fixture')
  (folder/('RunAndGun.exe' if os.name=='nt' else 'RunAndGun')).write_bytes(b'exe');return folder,logs
 def test_isolated_eeprom_and_clean_environment(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);folder,logs=self.build_fixture(root);(root/'saves').mkdir();(root/'saves'/'rungun.nv').write_bytes(b'private')
   def run(argv,**kw):
    w=kw['cwd'];self.assertNotEqual(w,folder);self.assertEqual((w/'eeprom.bin').read_bytes(),bytes(128));self.assertNotIn('RUNGUN_UNTRUSTED',kw['env']);self.assertEqual(kw['env']['RUNGUN_EEPROM_SAVE'],'eeprom.bin');(w/'eeprom.bin').write_bytes(b'x'*128)
    g,h=self.clean_trace();kw['stdout'].write(g.encode());kw['stderr'].write(h.encode());return SimpleNamespace(returncode=0)
   with patch.dict(os.environ,{'RUNGUN_UNTRUSTED':'1'}),patch.object(cpu.subprocess,'run',side_effect=run):
    result=cpu.run_case(folder,logs,('fixture','1 2 1 1\n',240,1,3,True))
   self.assertTrue(result['ok']);self.assertEqual((folder/'eeprom.bin').read_bytes(),bytes(128));self.assertEqual((root/'saves'/'rungun.nv').read_bytes(),b'private');self.assertEqual(list(logs.glob('rg100-cpu-*')),[])
 def test_timeout_not_success(self):
  with tempfile.TemporaryDirectory() as d:
   folder,logs=self.build_fixture(Path(d))
   with patch.object(cpu.subprocess,'run',side_effect=cpu.subprocess.TimeoutExpired('test',1)):
    r=cpu.run_case(folder,logs,('timeout','',240,1,3,True),timeout=1)
   self.assertFalse(r['ok']);self.assertIsNotNone(r['error']);self.assertTrue((logs/'timeout_inputs.txt').is_file());self.assertEqual(list(logs.glob('rg100-cpu-*')),[])
 def test_gate_refuses_bad_match_or_bios(self):
  for mode in ('match','bios','ok'):
   with tempfile.TemporaryDirectory() as d:
    folder,logs=self.build_fixture(Path(d))
    bios={'passed':11,'total':11,'results':[{'ok':True}]*11}
    with patch.object(cpu,'run_case',return_value={'ok':mode!='match'}),patch.object(cpu,'verify_bios',side_effect=RuntimeError('BIOS failed') if mode=='bios' else None,return_value=bios) as vb:
     if mode=='ok':self.assertTrue(cpu.verify(folder,logs)['ok'])
     else:
      with self.assertRaises(RuntimeError):cpu.verify(folder,logs)
     self.assertEqual(vb.called,mode!='match')
    self.assertEqual(json.loads((logs/'cpu_audit.json').read_text())['ok'],mode=='ok')
 def test_player_detects_z80_stop_even_on_zero_exit(self):
  with tempfile.TemporaryDirectory() as d:
   folder,logs=self.build_fixture(Path(d));log=logs/'smoke.log'
   def run(argv,**kw):
    kw['stdout'].write(b'Z80_STOP PC=6cc1 REASON=untranslated target\nLIVE END frame=120 rendered=120\n');return SimpleNamespace(returncode=0)
   with patch.object(host.subprocess,'run',side_effect=run):
    with self.assertRaisesRegex(RuntimeError,'Arret Z80 0x6CC1'):host.run_game(folder,log,smoke=True)
 def test_publish_gate_precedes_package(self):
  s=(ROOT/'publish_v100.py').read_text();self.assertLess(s.index('verified=verify_cpu(folder,audit_logs)'),s.index('with tempfile.TemporaryDirectory(prefix=\'release-\''));self.assertLess(s.index('verified=verify_cpu'),s.index('os.replace(partial,final)'));self.assertNotIn('release_audit_v100.py',pub.MODULES)
