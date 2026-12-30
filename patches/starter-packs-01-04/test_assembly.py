from test import mock,styles,verify,deepcopy,unittest
from assemble import assemble
class Assembly(unittest.TestCase):
    def test_assembly(self):
        for k in styles:
            source=mock(k)
            source['items']=source.pop('contents')
            source['clean_water_ml']=1500
            for o in source['items']:
                o.pop('parent')
                o.pop('material',None)
                if o['item']=='Canteen':o.update(liquid=None,milliliters=0)
                if o['item']=='Wushu_Spear_Metal':o.update(w=16,h=1)
            source['items'].reverse()
            before=deepcopy(source)
            result=assemble(source)
            self.assertEqual(result['remaining_water_ml'],0)
            self.assertEqual(sum(o['stack'] for o in result['contents'] if o['item']=='Cash'),100000)
            self.assertEqual(verify(result),[])
            self.assertEqual(source,before)
            for field,value in [('clean_water_ml',1499),('items',source['items'][:-1])]:
                self.assertRaises(ValueError,assemble,{**source,field:value})
if __name__=='__main__':unittest.main()
