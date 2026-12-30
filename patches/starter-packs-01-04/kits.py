"""Build RECLAMATION starter definitions, placement plans and SCUM admin inputs."""
import json, pathlib, collections, re
ROOT=pathlib.Path(__file__).resolve().parent
# Existing IDs for fit tests only. Material slots are local build keys, not game IDs.
styles={
 '01':('Green woodland','Military_Backpack_02_03','Tactical_Jacket_01_03','MilitaryPants_02',['273021','515739','806744','171b16']),
 '02':('Blue naval','Hiking_Backpack_01_03','Tactical_Jacket_01_09','MilitaryPants_09',['14263a','305679','587e99','101a2a']),
 '03':('Black urban','Military_Backpack_02_02','Tactical_Jacket_01_02','MilitaryPants_10',['111214','242628','383a3b','090a0a']),
 '04':('White snow','Military_Backpack_02_04','Tactical_Jacket_01_04','MilitaryPants_03',['f2f3ef','d6dbdb','aab3b8','727e86'])}
def build(code):
    name,bag,jacket,pants,palette=styles[code]
    objects=[]
    def add(item,w,h,x,y,**data):
        objects.append(dict(item=item,w=w,h=h,x=x,y=y,**data))
    # Layout reservations. Put the long weapon down the side first.
    add('Wushu_Spear_Metal',1,16,0,0,rotate=True)
    add('Canteen',2,3,1,0,liquid='Water',milliliters=1500,fill=1.0)
    for i in range(2):add('MRE_Cheeseburger',3,4,3+3*i,0)
    add('Vitamins_01',2,3,1,3)
    add('Emergency_bandage',3,3,3,4)
    add('1H_Military_Survival_Knife',4,2,6,4)
    for i in range(10):add('Cash',2,1,1+2*(i%4),7+i//4,stack=10000)
    for item,w,h,x,y in [(jacket,4,5,1,10),(pants,4,5,5,10),('CombatBoots',4,4,1,15)]:
        add(item,w,h,x,y,material='BDU_'+code)
    result=dict(id=code,label='Starter Pack '+code,pattern=name,material='BDU_'+code,
                palette=palette,backpack=bag,grid=[10,20],contents=objects)
    validate(result)
    return result
def validate(pack):
    style=styles[pack['id']]
    if (pack['backpack'],pack['material'])!=(style[1],'BDU_'+pack['id']):raise ValueError('bag mismatch')
    slots=set()
    expected=collections.Counter({'Cash':10,'Canteen':1,'MRE_Cheeseburger':2,'Vitamins_01':1,
         'Wushu_Spear_Metal':1,'Emergency_bandage':1,'1H_Military_Survival_Knife':1,
         style[2]:1,style[3]:1,'CombatBoots':1})
    if collections.Counter(o['item'] for o in pack['contents'])!=expected:raise ValueError('kit count')
    for o in pack['contents']:
        if o['item']=='Cash' and o.get('stack')!=10000:raise ValueError('cash')
        if o['item']=='Canteen' and (o.get('liquid'),o.get('milliliters'),o.get('fill'))!=('Water',1500,1):raise ValueError('water')
        if o['item'] in (style[2],style[3],'CombatBoots') and o.get('material')!=pack['material']:raise ValueError('uniform')
        if min(o['w'],o['h'])<=0:raise ValueError('dimensions')
        for x in range(o['x'],o['x']+o['w']):
            for y in range(o['y'],o['y']+o['h']):
                if not (0<=x<pack['grid'][0] and 0<=y<pack['grid'][1]) or (x,y) in slots:raise ValueError('grid conflict')
                slots.add((x,y))
    return len(slots)
def commands(p):
    validate(p)
    # SCUM supports StackCount on SpawnItem. Do not pass it as an item ID in SpawnInventoryFullOf.
    items=[o['item'] for o in p['contents'] if o['item']!='Cash']
    return ['SpawnInventoryFullOf '+p['backpack']+' 1 '+' '.join(items),'SpawnItem Cash 10 StackCount 10000']
if __name__=='__main__':
    out=ROOT/'packs'
    out.mkdir(exist_ok=True)
    lu=['local kits={']
    for key in styles:
        p=build(key)
        cmds=commands(p)
        assert all(len(s)<255 and re.fullmatch(r'[A-Za-z0-9_ ]+',s) for s in cmds)
        (out/(key+'.json')).write_text(json.dumps(p,indent=2)+'\n')
        (out/(key+'-admin.txt')).write_text(''.join('#'+s+'\n' for s in cmds))
        lu.append(' ["'+key+'"]={'+','.join(json.dumps(s) for s in cmds)+'},')
        print(key,validate(p),'reserved cells,',len(p['contents']),'entries,',len(cmds[0]),'command characters')
    path=ROOT/'StarterPacks'/'Scripts'
    path.mkdir(parents=True,exist_ok=True)
    (path/'main.lua').write_text('\n'.join(lu)+'\n}\n'+(ROOT/'dispatch.lua').read_text())
