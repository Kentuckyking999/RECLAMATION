from kits import *
from receipt import verify
from copy import deepcopy
import unittest
def mock(k):
    p=build(k)
    cap={'id':k,'bag':dict(item=p['backpack'],material=p['material'],width=10,height=20,uid='B'),'contents':p['contents']}
    for i,o in enumerate(cap['contents']):
        o.update(uid=str(i),parent='B')
        if o['item']=='Canteen':o.update(capacity_ml=1500)
    return cap
class Checks(unittest.TestCase):
    def test_plans(self):
        for key in styles:
            self.assertEqual(validate(build(key)),145)
            self.assertEqual(verify(mock(key)),[])
            a,b=commands(build(key))
            self.assertEqual(a.split().count('MRE_Cheeseburger'),2)
            self.assertEqual(b,'SpawnItem Cash 10 StackCount 10000')
            self.assertEqual(len(build(key)['contents']),20)
    def test_rejections(self):
        for key in styles:
            for idx,patch in [(0,dict(y=6)),(1,dict(milliliters=1499)),(1,dict(liquid='Fuel')),(2,dict(x=0)),(3,dict(uid='2')),(7,dict(stack=9999)),(9,dict(parent='world')),(-1,dict(material='wrong'))]:
                r=mock(key)
                r['contents'][idx].update(patch)
                self.assertTrue(verify(r),patch)
            r=mock(key)
            r['contents'].pop(3)
            self.assertTrue(verify(r))
if __name__=='__main__':unittest.main()
