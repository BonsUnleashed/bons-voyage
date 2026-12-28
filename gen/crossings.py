"""Toll offices, expedition books and charts. Shared between Forge and NeoForge.

The 428 older templates are frozen. The toll office is one more optional attachment
for the larger surface ruins. The books and charts are ordinary chest finds.
"""
import json
from pathlib import Path
from core import Build
from loot import curiosity_loot_json
NS='waystone_ruins:'
LOGS=[
 ('Three lines in chalk','At the stoa, a blue-green border ends where a slab should be. A carpenter’s gauge fits the gap. If a ladder still hangs below it, climb down facing the sea.','The Temple of the Way uses the same border. Downstairs, look for two quartz jambs and follow the blue-green line through the blocked door.'),
 ('The second lock','I thought the first sealed room was the archive. Then my lamp showed a strip of cyan beneath the dust. It ran straight into the masonry.','At the Temple of the Way the records lay beyond a second seal. Someone carved the same jambs we saw above. Look for an interruption between them.'),
 ('A cistern in summer','The old spring was still running. Beside it a dry strip of paving stopped at a cap between two carved stones. It rang hollow under my heel.','I crouch and knock on the paving with my brush now. Wood answers when there is a ladder or a chest beneath. It has saved me a great deal of digging.'),
 ('The clerk’s back stair','The toll offices have no door that I could see. One had a cyan stripe running under the front wall. The wall was soft clay just there. I went through it and ruined a good coat.','Martin walked around the back, found a ladder and climbed in through a hatch in the roof. He has not stopped talking about it.'),
 ('The empty road','Three ledgers list my grandmother. In the first she kept a ford. In the second she put a price on each crossing. In the last she took the hinges off the gate.','Her last entry says to bank the fire, wade the ford and walk into daylight. I found the hinges in her garden. She had used them for the lid of a beehive.')]
OFFICE_BOOK=('The toll office',
 'The river took the roof off our office in the spring. We put it back with a hatch, so the next flood has a way out.',
 'Five houses still owe for last winter. I count the sacks twice and write the sum once. Nobody has ever asked to see the book.')
def literal(s,colour=None):
    v={'text':s,'italic':False}
    if colour:v['color']=colour
    return json.dumps(v,ensure_ascii=False,separators=(',',':'))
def book(title,pages,author='Ira, field surveyor'):
    assert len(title)<=32 and all(len(s)<=231 for s in pages)
    tag='{title:'+json.dumps(title,ensure_ascii=False)+',author:'+json.dumps(author)+',pages:'+json.dumps([literal(s) for s in pages],ensure_ascii=False)+'}'
    return item('written_book',[dict(function='minecraft:set_nbt',tag=tag)])
def item(name,fn=None):
    e=dict(type='minecraft:item',name='minecraft:'+name)
    if fn:e['functions']=fn
    return e
def named(base,title,lore,mark=None):
    funcs=[dict(function='minecraft:set_name',name=json.loads(literal(title,'gold'))),
           dict(function='minecraft:set_lore',lore=[json.loads(literal(t,'gray')) for t in lore])]
    if mark:funcs.append(dict(function='minecraft:set_nbt',tag='{Voyage:"'+mark+'"}'))
    return item(base,funcs)
def pool(entries,chance=1):
    p=dict(rolls=1,entries=entries)
    if chance<1:p['conditions']=[dict(condition='minecraft:random_chance',chance=chance)]
    return p
def chart():
    return named('paper','Chart of the Lost Roads',['Use on a ruin waystone.','Shows the nearest ruin you have not used.'],'chart')


def archive(theme):
    """The toll clerk's hiding place. Both ways in survive a missing clue book."""
    b=Build('road_archive',theme,seed=217)
    b.foundation(0,0,6,6)
    b.plug(0,3,'west_up')
    b.fill(0,2,0,6,2,6,'floor')
    b.fill(1,3,1,6,5,5,'brick')
    b.fill(2,3,2,5,5,4,'minecraft:air')
    b.fill(1,6,1,6,6,5,'cobble')
    for x,z in [(1,1),(1,5),(6,1),(6,5)]:
        b.fill(x,3,z,x,5,z,'chiseled')
        b.set(x,6,z,'minecraft:chiseled_stone_bricks')
    # A framed doorway, walled up with thin clay. The stripe runs underneath it.
    for z in (2,4):
        b.fill(1,3,z,1,4,z,'minecraft:smooth_quartz')
    for z in (2,3,4):
        b.set(1,5,z,'minecraft:smooth_quartz')
    for x in range(5):b.set(x,2,3,'minecraft:cyan_terracotta')
    for y in (3,4):
        b.set(1,y,3,'minecraft:clay')
    b.set(5,3,3,'minecraft:barrel[facing=west,open=false]',
          be={'id':'minecraft:barrel','LootTable':NS+'chests/road_archive'},protect=True)
    b.set(5,5,3,'minecraft:lantern[hanging=true,waterlogged=false]')
    b.set(4,3,4,'minecraft:decorated_pot[facing=north,cracked=false,waterlogged=false]')
    # Rear ladder on the east wall goes up to the coping, then back down through a hatch.
    for y in range(3,7):b.set(6,y,3,'minecraft:stone_bricks')
    b.set(7,1,3,'cobble')
    b.set(7,2,3,'floor')
    for y in range(3,7):b.set(7,y,3,'minecraft:ladder[facing=east,waterlogged=false]')
    for y in range(3,6):b.set(3,y,2,'minecraft:ladder[facing=south,waterlogged=false]')
    b.set(3,6,2,'minecraft:spruce_trapdoor[facing=south,half=top,open=false,powered=false,waterlogged=false]')
    b.set(3,6,3,'minecraft:cyan_terracotta')
    b.clearance(ground_y=3)
    return b


def emit(data,themes):
    d=Path(data)
    def load(n):return json.loads((d/(n+'.json')).read_text(encoding='utf8'))
    def save(n,v):
        f=d/(n+'.json');f.parent.mkdir(exist_ok=True,parents=True)
        f.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    for theme in themes:
        key='worldgen/template_pool/satellites_'+theme
        g=load(key)
        sid='road_archive_'+theme
        b=archive(theme)
        from finish import apply as finish
        finish(b, sid, 2)
        b.emit(str(d/'structures'/(sid+'.nbt')))
        assert b.emitted_origin==(0,0,0),b.emitted_origin
        g['elements'].append(dict(weight=1,element=dict(element_type='minecraft:single_pool_element',location=NS+sid,processors=NS+'waystone_chest',projection='rigid')))
        # Original odds of an empty socket stay 4/13. The 10 nonempty weights share 9/13.
        for row in g['elements']:
            row['weight'] *= 10 if row['element']['element_type']=='minecraft:empty_pool_element' else 9
        assert sum(row['weight'] for row in g['elements'])==130
        save(key,g)
    # A small sealed room, so it holds what the other sealed rooms hold, plus the clerk's book.
    office=curiosity_loot_json()
    office['pools'].append(pool([book(OFFICE_BOOK[0],OFFICE_BOOK[1:])]))
    save('loot_tables/chests/road_archive',office)
    for f in sorted((d/'loot_tables/chests').glob('*.json')):
        k='loot_tables/chests/'+f.stem
        t=load(k)
        t['pools'] += [pool([book(title,[a,b]) for title,a,b in LOGS],0.27),
                       pool([chart()],0.16 if f.stem!='crypt' else 0.045)]
        save(k,t)
