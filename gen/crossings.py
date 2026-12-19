"""The Roads Remember. Additive content shared between Forge and NeoForge.

The old 428 files are frozen. Puzzles live in optional satellite sockets.
The three different eras have separate shapes, clues and brush sequences.
"""
import json
from pathlib import Path
from core import Build
NS='waystone_ruins:'
SCHOOLS={
 'egyptian':('Benben','Sun', 'orange','prize','The Noon Seal','The tax collector stamped the last jar, then stamped the lid again. Two suns on a lid meant the grain was free.'),
 'greek':('Herma','Tide','cyan','friend','The Ferryman’s Half','Both sides show one oar. A passenger kept half the fare until the boat came home.'),
 'babylon':('Kudurru','Hearth','red','plenty','The Unbalanced Weight','A clerk filed the brass down each winter. The poor paid the same price and took home more salt.'),
 'viking':('Varða','Tide','blue','shelter','The Ninth Hearth','Eight cuts count eight winters. A final line runs to the edge, in the direction of the sea.'),
 'mayan':('Sacbe','Sun','lime','explorer','The Rain Counter','A child cut a new line each time the well brimmed. The last three lines cross the rim.')}
ROUTES={
 'first':('First cairns','chiseled_stone_bricks','Sun, Hearth, Tide','The first crews walked at dawn, lit a fire at dusk and met the river in the dark.','The Round of the First Crew','sunflower','waxed_cut_copper'),
 'union':('The common measure','chiseled_quartz_block','Tide, Sun, Hearth','The barges arrived first. At noon a clerk counted each sack. Only then could the ovens open.','One Weight for Five Roads','nautilus_shell','gilded_blackstone'),
 'last':('The last watch','chiseled_deepslate','Hearth, Tide, Sun','We banked the fire. We crossed the ford. Morning found us on the other side.','The Empty Watch','echo_shard','crying_obsidian')}
MARKS={'Sun':'yellow_terracotta','Hearth':'red_terracotta','Tide':'blue_terracotta'}
LOGS=[
 ('Three lines in chalk','At the stoa, a blue-green border ends where a slab should be. A carpenter’s gauge fits the gap. If a ladder still hangs below it, climb down facing the sea.','The Temple of the Way uses the same border. Downstairs, look for two quartz jambs and follow the blue-green line through the blocked door.'),
 ('The second lock','I thought the first sealed room was the archive. Then my lamp showed a strip of cyan beneath the dust. It ran straight into the masonry.','At the Temple of the Way the records lay beyond a second seal. Someone carved the same jambs we saw above. Look for an interruption between them.'),
 ('A cistern in summer','The old aqueduct was empty. On the floor of the cistern a dry strip stopped between two cuts. The cap there rang hollow under my heel.','At the next crossing a pot bore a tilted sun. The same mark sits on the old road stones. I have started carrying a brush.'),
 ('Survey of the cairns','I have rubbed the yellow tile twice. On the first stone I saw a sun. On another, just a pot of dry grain. Both mean daylight.','Sun is yellow. Hearth is red. Tide is blue. Use your brush on the three colours in the order the travellers remembered. Read the cap before setting out.'),
 ('The empty road','Three ledgers list my grandmother. In the first she kept a ford. In the second she put a price on each crossing. In the last she took the hinges off the gate.','Her last entry says to bank the fire, wade the ford and walk into daylight. Look for the dark carving above the colours.')]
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
    return named('paper','Chart of the Lost Roads',['Use on a ruin waystone.','Ink settles only on known terrain.'],'chart')
def journal():
    return book('The Roads Remember',[
     'A survey of the crossings\n\nI left this copy at the gate. Keep it. The pages you add are your own.\n\nOpen Advancements, then The Roads Remember, to see your personal record.',
     'Beside the larger ruins look for three coloured tiles stacked below a carved cap. Tap the cap with a brush to hear a memory. Brush the colours in the order of its story.',
     'Yellow is Sun.\nRed is Hearth.\nBlue is Tide.\n\nA stone cap belongs to the first crews. Quartz marks the union of five schools. Dark slate marks the last watch.',
     'Look beside the post for loose gravel or sand. Brush it gently. A school seal turns up in the strangest places. Keep an eye out for other expedition diaries.',
     'A chart is a piece of old paper. Use it on a ruin waystone in the Overworld. If no other ruins have been surveyed yet, keep the chart and try again after travelling.',
     'To find a hidden descent, crouch and tap the floor with a brush. Wood rings underfoot above a ladder, barrel or chest. Listen where the paving changes.',
     'The last toll clerks hid their books in a room with no door. A cyan stripe runs beneath soft clay. The roof inspector used a ladder around the back.',
     'A room is sometimes a door. The best masons carried a floor line through a sealed wall. When the colour breaks, check the stones between the jambs.'])
def milestone(theme,era):
    name,cap,*_=ROUTES[era]
    b=Build('road_'+era,theme,seed=109)
    def place(x,y,z,block):
        b.set(x,y,z,'minecraft:'+block,protect=True)
    b.foundation(0,0,6,4)
    for x in range(7):
        for z in range(5):
            if (x,z) in [(0,0),(6,4),(1,4),(6,0)]:continue
            if era=='union' or z in (1,2,3) or x in (2,4):b.set(x,2,z,'floor')
    # Posts are vertically self-supporting under gravity, even on a slope.
    b.plug(0,2,'west_up')
    b.set(3,2,1,'brick',protect=True)
    for i,colour in enumerate(('Tide','Hearth','Sun')):place(3,3+i,1,MARKS[colour])
    place(3,6,1,cap)
    # A stone seam records which tier of the route this piece belonged to.
    for x in (1,3,5):place(x,2,2,cap)
    if era=='first':
        for x,z,h in [(1,3,1),(4,3,2),(5,3,1),(5,1,1)]:
            for i in range(h):b.set(x,3+i,z,'cobble')
    elif era=='union':
        for x in (1,5):
            b.fill(x,3,1,x,4,1,'brick')
            place(x,5,1,'smooth_quartz_slab[type=bottom,waterlogged=false]')
            b.set(x,3,3,'chiseled')
        for x in range(2,5):place(x,2,3,'cyan_terracotta')
    else:
        for x,z in [(1,1),(4,3),(5,3),(6,2)]:place(x,3,z,'cracked_deepslate_bricks')
        place(1,4,1,'soul_lantern[hanging=false,waterlogged=false]')
        place(5,2,1,'coarse_dirt')
    b.suspicious(2,2,1)
    state,tag=b.blocks[2,2,1]
    tag['LootTable']=NS+'archaeology/road_'+era
    b.set(2,1,1,'brick',protect=True)
    b.clearance(ground_y=3)
    return b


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
    for z in (2,4):
        b.fill(1,3,z,1,4,z,'minecraft:smooth_quartz')
    for x in range(5):b.set(x,2,3,'minecraft:cyan_terracotta')
    for z,c in enumerate(('blue','red','yellow'),2):
        b.set(1,5,z,'minecraft:'+c+'_terracotta')
    # A thin clay doorway underneath the three colours.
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
    def loot(k,pools):save('loot_tables/'+k,dict(type='minecraft:chest',pools=pools))
    def adv(k,title,desc,icon,criteria,parent='journal',rewards=None,allof=False):
        display=dict(title=literal_dict(title),description=literal_dict(desc),icon={'item':'minecraft:'+icon},
                     frame='task',show_toast=True,announce_to_chat=False,hidden=False)
        row=dict(display=display,criteria=criteria,requirements=[[x] for x in criteria] if allof else [list(criteria)])
        if parent:row['parent']=NS+parent
        else:display['background']='minecraft:textures/block/deepslate_tiles.png'
        if rewards:row['rewards']={'loot':[NS+rewards]}
        save('advancements/'+k,row)
    def literal_dict(t):return {'text':t}
    def at(ids):
        return {f'r{i}':dict(trigger='minecraft:location',conditions={'player':[{'condition':'minecraft:entity_properties','entity':'this','predicate':{'location':{'structure':s}}}]}) for i,s in enumerate(ids)}
    def has(base,mark):
        return dict(trigger='minecraft:inventory_changed',conditions={'items':[{'items':['minecraft:'+base],'nbt':'{Voyage:"'+mark+'"}'}]})
    for theme in themes:
        key='worldgen/template_pool/satellites_'+theme
        g=load(key)
        settled=load('worldgen/processor_list/settled_'+theme)
        gravity=[p for p in settled['processors'] if p['processor_type']=='minecraft:gravity']
        assert len(gravity)==1
        save('worldgen/processor_list/road_'+theme,{'processors':gravity+[{'processor_type':NS+'waystone_chest'}]})
        for era in ROUTES:
            sid='road_'+era+'_'+theme
            b=milestone(theme,era)
            b.emit(str(d/'structures'/(sid+'.nbt')))
            assert b.emitted_origin==(0,0,0),b.emitted_origin
            g['elements'].append(dict(weight=1,element=dict(element_type='minecraft:single_pool_element',location=NS+sid,processors=NS+'road_'+theme,projection='rigid')))
        sid='road_archive_'+theme
        b=archive(theme)
        b.emit(str(d/'structures'/(sid+'.nbt')))
        assert b.emitted_origin==(0,0,0),b.emitted_origin
        g['elements'].append(dict(weight=1,element=dict(element_type='minecraft:single_pool_element',location=NS+sid,processors=NS+'waystone_chest',projection='rigid')))
        # Original odds of an empty socket stay 4/13. The 13 nonempty weights share 9/13.
        for row in g['elements']:
            row['weight'] *= 13 if row['element']['element_type']=='minecraft:empty_pool_element' else 9
        assert sum(row['weight'] for row in g['elements'])==169
        save(key,g)
    # The seven existing advancements stay intact. The journal has its own tab.
    # Legacy Traces already performs a test for every individual ruin.
    def done(*ids):
        return {'record':dict(trigger='minecraft:location',conditions={'player':[{'condition':'minecraft:entity_properties','entity':'this','predicate':{'type_specific':{'type':'player','advancements':{NS+i:True for i in ids}}}}]})}
    loot('survey/fieldbook',[pool([journal()])])
    adv('journal','The Roads Remember','A travelling record of the five schools. Inspect the roadside pillars with a brush.','written_book',done('traces'),None,'survey/fieldbook')
    seals={}
    retired=set(json.loads((Path(__file__).absolute().parents[1]/'decisions.json').read_text())['remove'])
    for k,(school,symbol,colour,sherd,name,desc) in SCHOOLS.items():
        key='seal_'+k
        relic=named(sherd+'_pottery_sherd',name,[school+'  /  '+symbol,*wrap(desc)],key)
        seals[k]=relic
        schools=[x for x in load('tags/worldgen/structure/school_'+k)['values'] if x.split(':')[1] not in retired]
        adv('survey/'+k,school,desc,sherd+'_pottery_sherd',at(schools))
        adv('survey/'+key,name,'Keep the '+school+' seal as a record of the crossing.',colour+'_glazed_terracotta',{'seal':has(sherd+'_pottery_sherd',key)},'survey/'+k)
        for table,chance in [('hidden_treasury_',0.55),('curiosity_cache_',0.32)]:
            path='loot_tables/chests/'+table+k
            t=load(path)
            t['pools'].append(pool([relic],chance))
            save(path,t)
    adv('survey/all','Under One Roof','Collect all five school seals over your travels.','decorated_pot',
        {k:has(v[3]+'_pottery_sherd','seal_'+k) for k,v in SCHOOLS.items()},'journal','survey/museum',True)
    loot('survey/museum',[pool([named('wayfinder_armor_trim_smithing_template','Keeper of Five Roads',['For the surveyor who brought the pieces home.'])]),
                          pool([named('decorated_pot','Vessel of Five Houses',['Once set between the five delegations.'])])])
    for era,(name,cap,seq,story,title,icon,block) in ROUTES.items():
        adv('survey/'+era,title,story,icon,{'read':{'trigger':'minecraft:impossible'}},'journal','survey/'+era)
        loot('survey/'+era,[pool([named(block,name,wrap(story))]),pool([chart()]),pool([book(title,[story,seq,'The old captain drew a line through the empty doorway. A route is kept alive each time someone walks it.'])])])
        digs=[dict(relic,weight=2) for relic in seals.values()]
        digs+=[dict(book(title0,[a,b]),weight=2) for title0,a,b in LOGS]
        digs+=[dict(chart(),weight=2),dict(item('amethyst_shard'),weight=3),dict(named(icon,'Relic of '+name,wrap(story)),weight=5)]
        save('loot_tables/archaeology/road_'+era,dict(type='minecraft:archaeology',pools=[pool(digs)]))
    adv('survey/reunion','The Last Toll','Read a milestone from each of the three ages.','flower_banner_pattern',done('survey/first','survey/union','survey/last'),'journal','survey/reunion')
    loot('survey/reunion',[pool([book('The name in the ledger',[
        'We thought three women kept the ford. My grandmother laughed. She rolled back her sleeve. A sun, a hearth and a tide. Three marks on the same wrist.',
        'She kept the ford. She counted every sack. She took the hinges off the gate so nobody could ever close the road again.',
        'I found the hinges in her garden. She had used them for the lid of a beehive.'])]),pool([named('flower_banner_pattern','The Open Road',['A mark the last keeper left to us.'])])])
    loot('chests/road_archive',[pool(list(seals.values())),pool([book('The toll office',[
        'Each house sent one clay seal. The river took the roof off our office and the seals went downstream in five different boats.',
        'I gave a brush to each boatman. Where the stones bear three colours, the road crews left their own records in the sand.'])]),pool([item('honeycomb'),item('copper_ingot'),item('amethyst_shard')])])
    for f in (d/'loot_tables/chests').glob('*.json'):
        k='loot_tables/chests/'+f.stem
        t=load(k)
        t['pools'] += [pool([book(title,[a,b]) for title,a,b in LOGS],0.27),
                       pool([chart()],0.16 if f.stem!='crypt' else 0.045)]
        if f.stem=='waybuilder_hoard':
            t['pools'].append(pool(list(seals.values()),0.65))
        save(k,t)
    adv('survey/chart','A Blank Coast','Find a chart. Use it on a ruin waystone to ink another surveyed site.','map',{'chart':has('paper','chart')})
def wrap(s):
    import textwrap
    return textwrap.wrap(s,32)
