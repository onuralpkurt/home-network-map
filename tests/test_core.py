import tempfile, unittest
from pathlib import Path
from types import SimpleNamespace
from home_network_map.core import parse_neighbors, collect, compare_baseline

class CoreTests(unittest.TestCase):
 def test_ip_neigh_parse(self):
  got=parse_neighbors('192.168.1.8 dev wlan0 lladdr AA:BB:CC:DD:EE:FF REACHABLE')
  self.assertEqual(got[0]['mac'],'aa:bb:cc:dd:ee:ff'); self.assertEqual(got[0]['state'],'REACHABLE')
 def test_windows_arp_parse(self):
  got=parse_neighbors('Interface: 192.0.2.1 --- 0x8\n  192.0.2.3          00-11-22-33-44-55     dynamic','arp -a')
  self.assertEqual(got[0]['ip'],'192.0.2.3')
 def test_arp_an_parse(self):
  self.assertEqual(parse_neighbors('? (192.0.2.4) at 00:11:22:33:44:66 on en0')[0]['ip'],'192.0.2.4')
 def test_collect_only_invokes_table_command(self):
  calls=[]
  def runner(cmd,**kwargs):
   calls.append((cmd,kwargs)); return SimpleNamespace(returncode=0,stdout='192.0.2.8 dev eth0 lladdr aa:bb:cc:dd:ee:ff STALE',stderr='')
  self.assertEqual(collect(runner,system='Linux')[0]['ip'],'192.0.2.8')
  self.assertEqual(calls[0][0],['ip','neigh'])
  self.assertEqual(calls[0][1]['timeout'],5)
 def test_unseen_by_mac(self):
  delta=compare_baseline([{'ip':'x','mac':'AA-BB-CC-DD-EE-FF'},{'mac':'00:00:00:00:00:01'}],[{'mac':'aa:bb:cc:dd:ee:ff'}])
  self.assertEqual(len(delta),1)

if __name__=='__main__': unittest.main()
