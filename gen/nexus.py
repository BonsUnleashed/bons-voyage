"""Authored nexus revisions, 2026-10-23. Coordinates remain in the original site.

Runs after the old design and exploration pass, before existing access/footing
and optional chest checks. Loot entities, brushable finds, seals and ladders
are never erased by carving. No changes to generation frequency or runtime.
"""
from core import parse_state

CHANGES={
 'barrow':'An opened assembly hollow replaces the buried three-by-three cell; paired portal stones and a carved ring record the lost roof.',
 'merchant_karum':'An open customs court puts the arrival stone on the trade axis; stores remain below and sheltered booths flank the court.',
 'courtyard_sanctum':'A tall, open four-pier crown replaces the low lid, with a broad stair and an unobstructed arrival apron.',
 'void_belfry':'Four open arches replace the closed shaft at the base; the waystone becomes the bell tower’s public arrival focus.',
}

def setb(b,x,y,z,state):
    b.set(x,y,z,state,protect=True)

def preserve(b,p):
    state,be=b.blocks.get(p,('',None))
    return bool(be) or p in getattr(b,'secret_blocks',()) or state.startswith(('waystones:','minecraft:ladder','minecraft:suspicious_'))

def carve(b,x0,y0,z0,x1,y1,z1):
    for x in range(x0,x1+1):
        for y in range(y0,y1+1):
            for z in range(z0,z1+1):
                if not preserve(b,(x,y,z)):setb(b,x,y,z,'minecraft:air')

def floor(b,x0,z0,x1,z1,y,role='floor'):
    for x in range(x0,x1+1):
        for z in range(z0,z1+1):
            if not preserve(b,(x,y,z)):setb(b,x,y,z,role)

def pillar(b,x,z,y,top,role='brick'):
    for yy in range(y,top):setb(b,x,yy,z,role)
    setb(b,x,top,z,'chiseled')

def portal(b,x0,x1,z,y,top,role='brick'):
    for x in (x0,x1):pillar(b,x,z,y,top,role)
    for x in range(x0+1,x1):setb(b,x,top,z,role)

def move(b,x,y,z,facing='south'):
    for p,(s,_) in list(b.blocks.items()):
        if s.startswith('waystones:'):
            b.clear(*p);setb(b,*p,'minecraft:air')
    b.waystone(x,y,z,facing=facing)
    setb(b,x,y-1,z,'chiseled')

def approach(b,x0,z0,x1,z1,y):
    floor(b,x0,z0,x1,z1,y)
    carve(b,x0,y+1,z0,x1,y+4,z1)

import json
from pathlib import Path
APPROVED = frozenset(json.loads((Path(__file__).resolve().parents[1]/"decisions.json").read_text(encoding="utf-8"))["change"])

def apply(b):
    if f"{b.name}_{b.theme_name}" not in APPROVED:
        return
    n=b.name
    if n not in CHANGES:return
    if n=='barrow':
        # Keep the earth bank; its centre is now the roofless meeting place.
        carve(b,2,3,2,8,8,8);floor(b,2,2,8,8,2)
        approach(b,4,7,6,10,2)
        for x,z in [(2,2),(8,2),(2,7),(8,7)]:pillar(b,x,z,3,6)
        portal(b,3,7,2,3,7)
        for x,z in [(3,3),(7,3),(3,7),(7,7)]:setb(b,x,2,z,'chiseled')
        move(b,5,3,4)
    elif n=='merchant_karum':
        carve(b,4,5,2,8,9,7)
        approach(b,4,0,6,5,2)
        portal(b,3,8,7,3,8,'minecraft:mud_bricks')
        for x in (3,8):setb(b,x,6,7,'minecraft:blue_terracotta')
        move(b,5,3,6,'north')
    elif n=='courtyard_sanctum':
        cx=8
        base=3
        carve(b,cx-2,base+1,cx-2,cx+2,base+7,cx+2)
        # A broad open crown, not a room with the stone filling it.
        floor(b,cx-2,cx-2,cx+2,cx+2,base)
        role='brick'
        portal(b,cx-2,cx+2,cx-2,base+1,base+6,role)
        for x in (cx-2,cx+2):pillar(b,x,cx+2,base+1,base+4)
        for x in (cx-1,cx,cx+1):
            sy=base
            b.stairs(x,sy,cx+2,'north');b.protected.add((x,sy,cx+2))
        move(b,cx,base+1,cx,'south')
        approach(b,7,11,9,15,2)
    elif n=='void_belfry':
        carve(b,6,3,5,8,7,9);carve(b,5,3,6,9,7,8)
        floor(b,4,4,10,10,2)
        for x,z in ((5,5),(9,5),(5,9),(9,9)):pillar(b,x,z,3,8,'minecraft:purpur_pillar[axis=y]')
        move(b,7,3,7)
    b.nexus_revision=CHANGES[n]
