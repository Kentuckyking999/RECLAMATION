"""Pack a normalized staging transaction without modifying source records or the live DB."""
import copy, json, sys
from kits import build
from receipt import verify
def assemble(transaction):
    p=build(transaction['id'])
    bag=copy.deepcopy(transaction['bag'])
    if bag['item']!=p['backpack']:raise ValueError('incorrect container')
    bag['material']=p['material']
    remaining=copy.deepcopy(transaction['items'])
    packed=[]
    water=transaction['clean_water_ml']
    if water<0:raise ValueError('invalid water source')
    for slot in p['contents']:
        index=next((i for i,t in enumerate(remaining) if t['item']==slot['item'] and t.get('stack',1)==slot.get('stack',1)),None)
        if index is None:raise ValueError('missing '+slot['item'])
        item=remaining.pop(index)
        if item.get('parent') not in (None,bag['uid']):raise ValueError('item belongs to another container')
        if item['item']=='Canteen':
            current=item['milliliters']
            if item['capacity_ml']!=1500 or not 0<=current<=1500 or (current and item.get('liquid')!='Water'):raise ValueError('invalid canteen')
            water-=1500-current
            if water<0:raise ValueError('not enough water')
            item.update(liquid='Water',milliliters=1500)
        w,h=item['w'],item['h']
        if w>slot['w'] or h>slot['h']:
            if h>slot['w'] or w>slot['h']:raise ValueError('item too large')
            w,h=h,w
            item['rotated']=not item.get('rotated',False)
        item.update(parent=bag['uid'],x=slot['x'],y=slot['y'],w=w,h=h)
        if 'material' in slot:item['material']=slot['material']
        packed.append(item)
    result=dict(id=p['id'],bag=bag,contents=packed,remaining_water_ml=water)
    if remaining:raise ValueError('unexpected extra items')
    errors=verify(result)
    if errors:raise ValueError(errors)
    return result
if __name__=='__main__':
    result=assemble(json.load(open(sys.argv[1],encoding='utf-8')))
    print(json.dumps(result,indent=2))
