"""Validate a normalized inventory capture. Never modifies a save."""
import json, sys, collections
from kits import build
def verify(receipt):
    k=build(receipt['id'])
    errors=[]
    bag=receipt['bag']
    if not bag['uid'] or bag['item']!=k['backpack'] or bag.get('material')!=k['material']:
        errors.append('backpack or pattern differs')
    things=receipt['contents']
    if collections.Counter(o['item'] for o in things)!=collections.Counter(o['item'] for o in k['contents']):
        errors.append('missing, duplicate or unexpected contents')
    ids={bag['uid']}
    gear={o['item'] for o in k['contents'] if 'material' in o}
    cells=set()
    for obj in things:
        item=obj['item']
        if obj['parent']!=bag['uid']:errors.append(item+' outside pack')
        if not obj['uid'] or obj['uid'] in ids:errors.append(item+' missing or reused identity')
        ids.add(obj['uid'])
        if item in gear and obj.get('material')!=k['material']:errors.append(item+' pattern mismatch')
        if item=='Canteen' and (obj.get('liquid'),obj.get('milliliters'),obj.get('capacity_ml'))!=('Water',1500,1500):
            errors.append('need full 1500 ml water canteen')
        if obj.get('stack',1)!=(10000 if item=='Cash' else 1):errors.append(item+' quantity')
        x,y,w,h=(obj[t] for t in ('x','y','w','h'))
        if not (0<=x<x+w<=bag['width'] and 0<=y<y+h<=bag['height']):
            errors.append(item+' outside grid')
            continue
        area={(i,j) for i in range(x,x+w) for j in range(y,y+h)}
        if area & cells:errors.append(item+' overlaps')
        cells.update(area)
    return errors
if __name__=='__main__':
    if len(sys.argv)<2:sys.exit('usage: python receipt.py capture.json')
    errors=verify(json.load(open(sys.argv[1],encoding='utf-8')))
    if errors:sys.exit('\n'.join(errors))
    print('Receipt matches pack definition')
