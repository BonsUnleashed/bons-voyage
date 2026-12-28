"""1.21.0: more layouts for the underground and river ruins.

Before 1.21.0 every cave type repeated the same four box-shaped rooms and rivers had one shrine. These layouts join the
EXISTING template pools (LAYOUTS below), so no structure id, structure set, spacing or height range changes: a crypt is
as common as before, it only looks different more often. Each layout stays inside the envelope of the room it can
stand in for, and like the older crypts it holds pots and brushable gravel but no loot chest.

Rooms are carved, not boxed: hollow() takes the set of open cells and builds the shell around it, which gives vaults,
apses and necks. Floors at y=0 unless noted; undefined cells stay natural rock.
"""
from core import parse_state
from interiors import candles, hanging_lantern, standing_lantern, floor_skull, wall_skull, lichen

AIR = "minecraft:air"
WATER = "minecraft:water[level=0]"
N6 = ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0), (0, 1, 0))
N26 = [(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if (i, j, k) != (0, 0, 0)]


# ---------------------------------------------------------------- helpers

def box(x0, y0, z0, x1, y1, z1):
    return {(x, y, z) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1) for z in range(z0, z1 + 1)}


def hollow(b, cells, floor="floor", wall="brick"):
    """Open `cells` and close everything around them with a one-block shell."""
    shell = {(x + i, y + j, z + k) for x, y, z in cells for i, j, k in N26} - cells
    for p in sorted(cells):
        b.set(*p, AIR)
    for p in sorted(shell):
        b.set(*p, floor if (p[0], p[1] + 1, p[2]) in cells else wall)


def slab(b, role="slab", half="bottom"):
    return f"{b.resolve(role).split('[')[0]}[type={half},waterlogged=false]"


def stair(b, facing, half="bottom", role="stairs"):
    return f"{b.resolve(role).split('[')[0]}[facing={facing},half={half},shape=straight,waterlogged=false]"


def fix(b, x, y, z, role, be=None):
    b.set(x, y, z, role, be=be, protect=True)


def keep(b, x0, z0, x1, z1, floor):
    """A walkway: its floor and the two cells above survive every later step."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            b.protected.update(((x, floor, z), (x, floor + 1, z), (x, floor + 2, z)))


def wear(b, amount=0.06):
    """Worn floor: single stones are gone and the natural rock shows. Runs before the furniture is set."""
    if b.pristine:
        return
    for p in sorted(b.blocks):
        x, y, z = p
        if p not in b.protected and b.blocks[p][0] != AIR and b.blocks.get((x, y + 1, z), ("",))[0] == AIR \
                and b.rng.random() < amount:
            b.set(x, y, z, "cobble")


def basin(b, cells):
    """Still water that cannot run out or be grown over: its bed, its banks and the air above are fixed."""
    for p in sorted(cells):
        fix(b, *p, WATER)
    for x, y, z in sorted(cells):
        for i, j, k in N6:
            q = (x + i, y + j, z + k)
            if q in cells:
                continue
            if j == 1:
                b.protected.add(q)
            else:
                if q not in b.blocks or b.blocks[q][0] == AIR:
                    b.set(*q, "cobble")
                b.protected.add(q)


def debris(b, cells, count):
    """Fallen bits on open floor. `cells` are (x, y, z) the author allows; walkways are protected and stay free."""
    if b.pristine:
        return
    base = b.resolve("cobble_slab").split("[")[0]
    for p in b.rng.sample(sorted(cells), min(count * 2, len(cells))):
        if count <= 0:
            return
        x, y, z = p
        under = b.blocks.get((x, y - 1, z), ("",))[0]
        if p in b.protected or b.blocks.get(p, ("",))[0] != AIR or under in (AIR, WATER) or "slab" in under or "stairs" in under:
            continue
        b.set(x, y, z, b.rng.choice((f"{base}[type=bottom,waterlogged=false]", "wall", "cobble")))
        count -= 1


def coffin(b, x, y, z, axis="x", length=3):
    """A closed stone coffin: chiselled head, plain body, slab lid."""
    for i in range(length):
        q = (x + i, y, z) if axis == "x" else (x, y, z + i)
        fix(b, *q, "chiseled" if i == 0 else "brick")
        fix(b, q[0], y + 1, q[2], slab(b))


def column(b, x, z, y0, y1, role="brick"):
    fix(b, x, y0, z, "chiseled")
    for y in range(y0 + 1, y1 + 1):
        fix(b, x, y, z, role)


# ---------------------------------------------------------------- shared rooms (every cave type, and the Nether)

def cross_cell(b):
    """Cell: a burial chapel on a cross plan. The stone stands on a step in the deepest arm."""
    cells = set()
    for x in range(1, 8):
        for z in range(1, 8):
            dx, dz = abs(x - 4), abs(z - 4)
            if min(dx, dz) < 2:
                top = 5 if max(dx, dz) < 2 or (dx == 0 and z < 4) else 4 if min(dx, dz) == 0 else 3
                cells |= box(x, 1, z, x, top, z)
    hollow(b, cells)
    b.rooms = [(0, 0, 0, 8, 6, 8)]
    wear(b)
    b.fill(3, 1, 1, 5, 1, 2, "brick", protect=True)
    for x in (3, 4, 5):
        b.stairs(x, 1, 3, "north")
    fix(b, 4, 1, 1, "chiseled")
    b.waystone(4, 2, 1, facing="south")
    b.set(4, 0, 4, "chiseled", protect=True)            # inlaid cross in the crossing floor
    for x, z in ((3, 4), (5, 4), (4, 5)):
        b.set(x, 0, z, "accent", protect=True)
    keep(b, 4, 4, 4, 7, 0)
    coffin(b, 1, 1, 4, "x", 2)
    candles(b, 1, 1, 5, 3)
    wall_skull(b, 1, 2, 3, "south")
    b.pot(7, 1, 3)
    b.pot(7, 1, 5)
    fix(b, 7, 1, 4, "chiseled")
    standing_lantern(b, 7, 2, 4, soul="soul" in b.resolve("light"))
    b.suspicious(3, 0, 6)
    debris(b, box(3, 1, 6, 5, 1, 7), 2)
    b.breach(2, 1, 8, 6, 4, 8, count=2)


def round_vault(b):
    """Vault: a domed rotunda. Eight columns carry the dome and leave a ring to walk around the stone."""
    cells = set()
    for x in range(13):
        for z in range(13):
            d = ((x - 6) ** 2 + (z - 6) ** 2) ** .5
            if d < 5.6:
                cells |= box(x, 1, z, x, 6 if d < 3.2 else 5 if d < 4.3 else 4, z)
    niches = ((6, 0, "south"), (0, 6, "east"), (12, 6, "west"))
    hollow(b, cells)
    b.rooms = [(0, 0, 0, 12, 7, 12)]
    wear(b)
    for x, z in ((3, 4), (3, 8), (9, 4), (9, 8), (4, 3), (8, 3), (4, 9), (8, 9)):
        column(b, x, z, 1, 5)
    for x, z in ((3, 3), (9, 3), (3, 9), (9, 9)):       # a spandrel between each pair keeps the ring open below
        if (x, 4, z) in cells:
            fix(b, x, 4, z, "brick")
    for x in range(5, 8):
        for z in range(5, 8):
            fix(b, x, 1, z, "accent" if (x + z) % 2 else "chiseled")
    b.waystone(6, 2, 6, facing="south")
    for x, z, f in niches:
        i, k = {"south": (0, 1), "east": (1, 0), "west": (-1, 0)}[f]
        fix(b, x - i, 2, z - k, "brick")
        fix(b, x, 1, z, "chiseled")
        fix(b, x, 3, z, AIR)
        fix(b, x, 2, z, AIR)
        fix(b, x - i, 3, z - k, "brick")
        fix(b, x, 4, z, "brick")
        if f == "south":
            candles(b, x, 2, z, 4)
        else:
            floor_skull(b, x, 2, z, 0 if f == "east" else 8)
    hanging_lantern(b, 6, 5, 3, 1, soul="soul" in b.resolve("light"))
    hanging_lantern(b, 6, 5, 9, 1, soul="soul" in b.resolve("light"))
    keep(b, 6, 8, 6, 11, 0)
    b.pot(2, 1, 6)
    b.pot(10, 1, 7)
    b.suspicious(9, 0, 6)
    debris(b, box(1, 1, 1, 11, 1, 11), 6)
    b.shaft(6, 10, 5, 11)                               # gravel-plugged way in, over the clear strip
    b.breach(0, 1, 0, 12, 4, 12, count=2)


def double_sanctum(b):
    """Sanctum: a low forechamber, a narrow stair, and a high vaulted chamber below it."""
    cells = box(1, 2, 1, 7, 4, 4) | box(3, 2, 5, 5, 4, 5)
    cells |= box(3, 1, 6, 5, 4, 6) | {(4, 5, 6)}
    for x in range(1, 8):
        for z in range(7, 14):
            cells |= box(x, 1, z, x, 5 if abs(x - 4) < 3 else 4, z)
    hollow(b, cells)
    b.rooms = [(0, 1, 0, 8, 5, 5), (0, 0, 6, 8, 6, 14)]
    wear(b)
    for x in (3, 4, 5):
        fix(b, x, 1, 5, "brick")
        b.stairs(x, 1, 6, "north")
    for x in (3, 5):                                    # arch over the neck
        fix(b, x, 4, 5, stair(b, "west" if x == 3 else "east", "top"))
    keep(b, 4, 1, 4, 5, 1)
    keep(b, 4, 7, 4, 10, 0)
    for x in (1, 7):                                    # benches in the forechamber
        for z in (2, 3):
            fix(b, x, 2, z, stair(b, "west" if x == 1 else "east"))
    b.pot(1, 2, 1)
    b.pot(7, 2, 1)
    fix(b, 1, 2, 4, "wall")
    standing_lantern(b, 1, 3, 4, soul="soul" in b.resolve("light"))
    for x in (2, 6):
        for z in (8, 11):
            column(b, x, z, 1, 5)
    b.fill(3, 1, 12, 5, 1, 13, "brick", protect=True)
    for x in (3, 4, 5):
        b.stairs(x, 1, 11, "south")
    fix(b, 4, 1, 12, "chiseled")
    b.waystone(4, 2, 12)
    for x in (3, 5):
        fix(b, x, 2, 13, "chiseled")
        candles(b, x, 3, 13, 3)
    coffin(b, 1, 1, 9, "z", 2)
    coffin(b, 7, 1, 9, "z", 2)
    b.suspicious(5, 0, 8)
    debris(b, box(1, 1, 7, 7, 1, 13) | box(1, 2, 1, 7, 2, 4), 4)
    b.breach(0, 2, 0, 8, 4, 4, count=2)


def two_level_crypt(b):
    """Grand crypt: a gallery around an open well, stairs along the wall, and the stone on the floor of the lower hall."""
    cells = box(1, 10, 1, 15, 13, 15) | box(3, 1, 3, 13, 8, 13) | box(5, 14, 5, 11, 14, 11)
    cells |= box(6, 9, 6, 10, 9, 10)                    # the well
    hollow(b, cells)
    b.rooms = [(2, 0, 2, 14, 9, 14), (0, 9, 0, 16, 14, 16)]
    wear(b)
    for i in range(9):                                  # stair down the west wall, from the south end of the gallery
        y, z = 9 - i, 12 - i
        for x in (3, 4):
            if i:
                b.stairs(x, y, z, "south")
            for yy in range(1, y):
                fix(b, x, yy, z, "brick")
            for yy in range(y + 1, min(y + 4, 14)):
                if yy != 9 or i:
                    fix(b, x, yy, z, AIR)
    for z in range(5, 12):                              # its opening in the gallery floor, with a low wall
        for x in (3, 4):
            fix(b, x, 9, z, AIR)
        fix(b, 5, 9, z, "brick")
    for x, z in ((5, 5), (11, 5), (5, 11), (11, 11)):
        column(b, x, z, 1, 8)
        fix(b, x, 9, z, "brick")
        column(b, x, z, 10, 13)
    gap = b.rng.choice(((8, 11), (11, 8), (9, 11), (11, 7)))
    for i in range(6, 11):
        for x, z in ((i, 5), (i, 11), (11, i), (5, i)):
            fix(b, x, 9, z, "brick")
            if (x, z) != gap:
                fix(b, x, 10, z, "brick_wall")
    for z in range(5, 12):
        if (2, z) != (2, 12):
            fix(b, 2, 9, z, "brick")
            fix(b, 2, 10, z, "brick_wall")
    fix(b, 3, 10, 4, "brick_wall")
    fix(b, 4, 10, 4, "brick_wall")
    keep(b, 1, 13, 4, 15, 9)
    b.fill(6, 1, 6, 10, 1, 10, "brick", protect=True)   # dais in the light of the well
    for i in range(7, 10):
        b.stairs(i, 1, 6, "south")
        b.stairs(i, 1, 10, "north")
        b.stairs(6, 1, i, "east")
        b.stairs(10, 1, i, "west")
    fix(b, 8, 1, 8, "chiseled")
    b.waystone(8, 2, 8)
    soul = "soul" in b.resolve("light")
    for x, z in ((6, 6), (10, 10), (6, 10), (10, 6)):
        candles(b, x, 2, z, 4)
    hanging_lantern(b, 8, 9, 8, 5, soul=soul)
    hanging_lantern(b, 13, 12, 13, 1, soul=soul)
    hanging_lantern(b, 13, 12, 3, 1, soul=soul)
    keep(b, 8, 11, 8, 13, 0)
    coffin(b, 13, 1, 5, "z")
    coffin(b, 13, 1, 9, "z")
    coffin(b, 6, 1, 13, "x")
    b.pot(3, 1, 13)
    b.pot(12, 1, 13)
    b.pot(14, 10, 1)
    b.pot(1, 10, 1)
    b.suspicious(12, 0, 4)
    b.suspicious(9, 0, 12)
    debris(b, box(5, 1, 3, 12, 1, 12), 5)
    debris(b, box(6, 10, 1, 15, 10, 4) | box(12, 10, 5, 15, 10, 15), 6)
    b.shaft(13, 14, 14, 5)                              # gravel-plugged way in
    keep(b, 13, 14, 13, 14, 9)
    b.breach(0, 10, 0, 16, 13, 16, count=3)


# ---------------------------------------------------------------- deep caves: the water keepers

def cistern_cell(b):
    """Deep caves: a square pool with a walk around it and the stone on an island in the middle."""
    hollow(b, box(1, 2, 1, 7, 5, 7) | {(x, 6, z) for x in range(3, 6) for z in range(3, 6)}, floor="brick")
    b.rooms = [(0, 1, 0, 8, 6, 8)]
    wear(b)
    pool = {(x, 1, z) for x in range(2, 7) for z in range(2, 7)} - {(4, 1, 4), (4, 1, 5), (4, 1, 6)}
    basin(b, pool)
    fix(b, 4, 1, 4, "chiseled")
    for z in (5, 6):
        fix(b, 4, 1, z, "accent")
    keep(b, 4, 5, 4, 7, 1)
    b.waystone(4, 2, 4, facing="south")
    for x, z in ((1, 1), (7, 1), (1, 7), (7, 7)):
        column(b, x, z, 2, 5)
    fix(b, 4, 2, 1, "brick_wall")                       # the dry spout that once fed the pool
    fix(b, 4, 3, 1, "chiseled")
    candles(b, 3, 2, 1, 2)
    b.pot(5, 2, 1)
    hanging_lantern(b, 4, 6, 4, 0, soul=True)
    b.set(1, 2, 4, slab(b, "cobble_slab"))
    b.breach(0, 3, 0, 8, 5, 8, count=2)


def great_cistern(b):
    """Deep caves: a columned reservoir, two blocks deep, crossed by a causeway to the stone."""
    cells = box(1, 3, 1, 15, 7, 15)
    for c in (1, 2, 4, 5, 7, 8, 9, 11, 12, 14, 15):     # a barrel vault between each pair of column rows
        cells |= box(c, 8, 1, c, 8, 15)
    hollow(b, cells, floor="brick")
    b.rooms = [(0, 2, 0, 16, 8, 16)]
    wear(b, .04)
    dry = {(x, z) for x in range(1, 16) for z in range(1, 16)
           if x in (1, 15) or z in (1, 15) or 7 <= x <= 9 and 6 <= z <= 10 or x == 8}
    piers = [(x, z) for x in (3, 6, 10, 13) for z in (3, 6, 10, 13)]
    if not b.pristine:
        dry -= {(15, 8), (15, 9), (12, 1)}              # the walk has fallen in here
    wet = {(x, z) for x in range(1, 16) for z in range(1, 16)} - dry - set(piers)
    for x, z in sorted(dry | set(piers)):
        for y in (0, 1, 2):
            b.set(x, y, z, "floor" if y == 2 else "cobble", protect=True)
    for x, z in sorted(wet):
        fix(b, x, 0, z, "cobble")
    basin(b, {(x, y, z) for x, z in wet for y in (1, 2)})
    for x, z in piers:
        column(b, x, z, 2, 7)
        for i, f in ((-1, "east"), (1, "west")):
            if (x + i, 7, z) in cells:
                fix(b, x + i, 7, z, stair(b, f, "top"))
    keep(b, 8, 1, 8, 15, 2)
    for x in range(7, 10):
        fix(b, x, 2, 8, "accent")
    fix(b, 8, 3, 8, "chiseled")
    b.waystone(8, 4, 8)
    for x, z in ((7, 6), (9, 6), (7, 10), (9, 10)):
        fix(b, x, 3, z, "brick_wall")
        standing_lantern(b, x, 4, z, soul=True)
    for x, z in ((1, 5), (15, 12)):
        b.pot(x, 3, z)
    b.pot(3, 3, 15)
    b.suspicious(1, 2, 11)
    fix(b, 1, 1, 11, "cobble")
    b.set(8, 3, 15, "minecraft:lectern[facing=north,has_book=false,powered=false]", protect=True)
    debris(b, {(x, 3, z) for x, z in dry}, 6)
    b.shaft(8, 2, 9, 9)                                 # gravel-plugged way in, over the causeway
    b.breach(0, 4, 0, 16, 7, 16, count=3)


# ---------------------------------------------------------------- lush caves: the gardens

GROUND = "minecraft:moss_block"


def plant(b, x, y, z, state):
    if (x, y, z) not in b.protected:
        b.set(x, y, z, state, protect=True)


def berries(b, x, z, top, length):
    """Glow berry vine hanging from the ceiling block above `top`."""
    for i in range(length):
        lit = "true" if b.rng.random() < .5 else "false"
        if i == length - 1:
            plant(b, x, top - i, z, f"minecraft:cave_vines[age=25,berries={lit}]")
        else:
            plant(b, x, top - i, z, f"minecraft:cave_vines_plant[berries={lit}]")


def tree(b, x, z, y, height, reach):
    """A grown azalea: oak trunk, rooted soil, a loose crown that never touches the walkway."""
    fix(b, x, y - 1, z, "minecraft:rooted_dirt")
    for i in range(height):
        fix(b, x, y + i, z, "minecraft:oak_log[axis=y]")
    for i in range(-reach, reach + 1):
        for k in range(-reach, reach + 1):
            for j in (-1, 0, 1):
                d = abs(i) + abs(k) + abs(j)
                q = (x + i, y + height + j, z + k)
                if d <= reach + (j == 0) and q not in b.protected and b.blocks.get(q, ("",))[0] == AIR \
                        and (d < reach or b.rng.random() < .75):
                    kind = "flowering_azalea_leaves" if b.rng.random() < .35 else "azalea_leaves"
                    b.set(*q, f"minecraft:{kind}[distance=1,persistent=true,waterlogged=false]", protect=True)


def dripleaf(b, x, y, z, stems, facing):
    for i in range(stems):
        plant(b, x, y + i, z, f"minecraft:big_dripleaf_stem[facing={facing},waterlogged=false]")
    plant(b, x, y + stems, z, f"minecraft:big_dripleaf[facing={facing},tilt=none,waterlogged=false]")


def root_garden(b):
    """Lush caves: a small walled garden under a cracked vault, the stone in a mossy niche."""
    cells = box(1, 1, 1, 7, 4, 7) | box(2, 5, 2, 6, 5, 6) | box(3, 1, 0, 5, 4, 0)
    hollow(b, cells)
    b.rooms = [(0, 0, -1, 8, 6, 8)]
    wear(b)
    fix(b, 4, 0, 0, "chiseled")
    b.waystone(4, 1, 0, facing="south")
    for x in (3, 5):
        column(b, x, 0, 1, 3)
        fix(b, x, 4, 0, "chiseled")
    for z in range(1, 8):
        fix(b, 4, 0, z, "brick" if z % 2 else "accent")
    keep(b, 4, 1, 4, 7, 0)
    for x0 in (1, 5):                                   # two raised beds beside the path
        for x in range(x0, x0 + 3):
            for z in range(3, 7):
                edge = x in (x0, x0 + 2) and z in (3, 6)
                fix(b, x, 1, z, "wall" if edge else GROUND)
    for x, z, s in ((1, 4, "azalea"), (2, 5, "flowering_azalea"), (7, 4, "flowering_azalea"), (6, 3, "azalea")):
        plant(b, x, 2, z, "minecraft:" + s)
    for x, z in ((2, 3), (2, 6), (6, 6), (7, 5)):
        plant(b, x, 2, z, b.rng.choice(("minecraft:grass", "minecraft:fern", "minecraft:moss_carpet")))
    dripleaf(b, 6, 2, 5, 1, "west")
    plant(b, 4, 5, 4, "minecraft:spore_blossom")
    for x, z in ((2, 2), (6, 2), (2, 6), (5, 6)):
        berries(b, x, z, 5, b.rng.choice((1, 2)))
    for x, z in ((3, 5), (5, 3), (6, 4), (3, 2)):
        plant(b, x, 5, z, "minecraft:hanging_roots[waterlogged=false]")
    lichen(b, 1, 3, 1, "west")
    lichen(b, 7, 3, 7, "east")
    b.pot(1, 1, 1)
    b.pot(7, 1, 1)
    b.suspicious(3, 0, 7)
    b.breach(0, 2, 7, 8, 4, 8, count=3)


def overgrown_conservatory(b):
    """Lush caves: a great garden hall. An azalea has lifted the floor, a pool fills the sunken court."""
    cells = box(1, 1, 1, 15, 6, 15)
    for x in range(1, 16):
        cells |= box(x, 7, 1, x, 7 if abs(x - 8) > 4 else 8, 15)
    cells -= {(x, 7, z) for x in (1, 15) for z in range(1, 16)}
    hollow(b, cells)
    b.rooms = [(0, 0, 0, 16, 9, 16)]
    wear(b, .1)
    for x in (4, 12):                                   # two rows of columns, one of them broken off
        for z in (3, 7, 11, 14):
            broken = not b.pristine and (x, z) in ((12, 11), (4, 14))
            column(b, x, z, 1, 2 if broken else 7)
    for z in range(1, 16):                              # the nave path
        for x in (7, 8, 9):
            fix(b, x, 0, z, "accent" if x == 8 and z % 2 else "floor")
    pool = {(x, 0, z) for x in range(6, 11) for z in range(8, 12)}
    path = {(x, z) for x in (5, 11) for z in range(7, 13)}
    for x, z in sorted(path):
        fix(b, x, 0, z, "brick")
    for x, _, z in sorted(pool):
        fix(b, x, -1, z, "minecraft:clay" if (x + z) % 3 else GROUND)
    basin(b, pool)
    for x, z, n, f in ((6, 8, 1, "east"), (10, 11, 2, "west"), (6, 11, 2, "north")):
        fix(b, x, 0, z, GROUND)
        dripleaf(b, x, 1, z, n, f)
    for x, z in ((8, 9), (9, 10)):
        plant(b, x, 1, z, "minecraft:lily_pad")
    b.fill(6, 1, 1, 10, 1, 3, "brick", protect=True)    # the stone under a garden arch at the head of the nave
    for x in (7, 8, 9):
        b.stairs(x, 1, 4, "north")
    fix(b, 8, 1, 2, "chiseled")
    b.waystone(8, 2, 2, facing="south")
    for x in (6, 10):
        column(b, x, 2, 2, 5)
    for x in range(6, 11):
        fix(b, x, 6, 2, "chiseled" if x == 8 else "brick")
    for x in (6, 10):
        berries(b, x, 3, 7, 3)
    keep(b, 7, 5, 9, 7, 0)
    keep(b, 7, 12, 9, 15, 0)
    for z in range(5, 15):                              # planting beds along both walls
        for x in (1, 2, 14, 15):
            fix(b, x, 0, z, GROUND)
            if b.rng.random() < .55:
                plant(b, x, 1, z, b.rng.choice(("minecraft:azalea", "minecraft:flowering_azalea", "minecraft:grass",
                                               "minecraft:fern", "minecraft:moss_carpet", "minecraft:moss_block")))
    b.blocks.pop((13, 1, 5), None)
    tree(b, 13, 5, 1, 4, 2)
    tree(b, 2, 9, 1, 3, 2)
    for x, z in ((8, 6), (3, 5), (13, 9), (8, 13)):
        if b.blocks.get((x, 7, z), ("",))[0] == AIR:
            top = 8 if (x, 8, z) in cells else 7
            plant(b, x, top, z, "minecraft:spore_blossom")
    for x, z in ((6, 6), (10, 6), (6, 14), (10, 13), (3, 12), (13, 13), (14, 8), (3, 2)):
        berries(b, x, z, 8 if (x, 8, z) in cells else 7, b.rng.choice((1, 2, 3)))
    for x in (3, 13):
        fix(b, x, 1, 1, "wall")
        standing_lantern(b, x, 2, 1)
    b.pot(1, 1, 1)
    b.pot(15, 1, 2)
    b.pot(5, 1, 15)
    b.suspicious(11, 0, 14)
    b.suspicious(4, 0, 5)
    debris(b, box(3, 1, 12, 13, 1, 15), 5)
    b.shaft(8, 14, 9, 10)                               # gravel-plugged way in, over the nave
    b.breach(0, 3, 0, 16, 6, 16, count=4)


# ---------------------------------------------------------------- dripstone caves: the water listeners

DRIP = "minecraft:dripstone_block"


def tip(b, x, y, z, up=True, length=1):
    """A stalagmite (up) or stalactite growing from the block next to its base."""
    names = {1: ["tip"], 2: ["frustum", "tip"], 3: ["base", "frustum", "tip"]}[min(length, 3)]
    if length > 3:
        names = ["base"] + ["middle"] * (length - 3) + ["frustum", "tip"]
    for i, n in enumerate(names):
        q = (x, y + i if up else y - i, z)
        if q in b.protected or b.blocks.get(q, ("",))[0] != AIR:
            return
        b.set(*q, f"minecraft:pointed_dripstone[thickness={n},vertical_direction={'up' if up else 'down'},waterlogged=false]", protect=True)


def basin_cell(b):
    """Dripstone caves: three stepped pools catch the drip; the stone stands above the highest."""
    cells = box(1, 2, 1, 7, 5, 7) - {(1, 5, 1), (7, 5, 1), (1, 5, 7), (7, 5, 7), (1, 2, 1), (7, 2, 1)}
    hollow(b, cells)
    b.rooms = [(0, 1, 0, 8, 6, 8)]
    wear(b)
    b.fill(2, 2, 1, 6, 2, 2, DRIP, protect=True)
    fix(b, 4, 2, 1, "chiseled")
    b.waystone(4, 3, 1, facing="south")
    for x in (3, 4, 5):
        b.stairs(x, 2, 3, "north")
    basin(b, {(1, 2, 4), (1, 2, 5)} | {(1, 1, 7), (2, 1, 7), (2, 1, 6)} | {(7, 1, 5), (7, 1, 6), (6, 1, 6)})
    fix(b, 2, 2, 4, slab(b, "cobble_slab", "top"))
    fix(b, 2, 2, 5, slab(b, "cobble_slab", "top"))
    fix(b, 1, 2, 3, DRIP)
    fix(b, 1, 2, 6, DRIP)
    keep(b, 3, 4, 5, 7, 1)
    tip(b, 1, 5, 4, False, 2)
    tip(b, 7, 5, 6, False, 2)
    tip(b, 2, 5, 6, False, 1)
    tip(b, 7, 2, 3, True, 3)
    candles(b, 2, 3, 1, 3)
    candles(b, 6, 3, 1, 2)
    b.pot(7, 2, 2)
    b.suspicious(5, 1, 7)
    b.breach(0, 3, 0, 8, 4, 8, count=2)


def organ_hall(b):
    """Dripstone caves: a natural cavern the builders only paved. Grown pillars stand behind the stone like organ pipes."""
    def top(x, z):
        d = ((x - 8) ** 2 + (z - 8) ** 2) ** .5
        wave = (x * 7 + z * 5) % 3 == 0
        return max(3, int(8.6 - (d / 3.4) ** 1.6) - (1 if wave else 0))
    cells = set()
    for x in range(1, 16):
        for z in range(1, 16):
            if ((x - 8) / 7.6) ** 2 + ((z - 8) / 7.6) ** 2 <= 1:
                cells |= box(x, 1, z, x, min(8, top(x, z)), z)
    hollow(b, cells, floor="floor", wall=DRIP if b.theme_name == "dripstone" else "cobble")
    b.rooms = [(0, 0, 0, 16, 9, 16)]
    wear(b, .1)
    pipes = {4: 4, 5: 6, 6: 5, 7: 7, 8: 8, 9: 6, 10: 7, 11: 5, 12: 4}
    for x, h in pipes.items():                          # the organ: dripstone shafts of rising and falling height
        for y in range(1, h + 1):
            if (x, y, 3) in cells:
                fix(b, x, y, 3, DRIP)
            if (x, y, 2) in cells:
                fix(b, x, y, 2, DRIP)
        tip(b, x, h + 1, 3, True, 1)
    b.fill(6, 1, 4, 10, 1, 6, "brick", protect=True)
    for x in (7, 8, 9):
        b.stairs(x, 1, 7, "north")
    fix(b, 8, 1, 5, "chiseled")
    b.waystone(8, 2, 5, facing="south")
    for x in (6, 10):
        fix(b, x, 2, 4, "chiseled")
        candles(b, x, 3, 4, 4)
    for z in range(8, 16):                              # the paved approach
        for x in (7, 8, 9):
            if (x, 1, z) in cells:
                fix(b, x, 0, z, "accent" if x == 8 else "brick")
    keep(b, 8, 8, 8, 14, 0)
    for x, z, h in ((3, 7, 5), (13, 9, 5), (5, 12, 6), (12, 5, 4)):     # grown columns and stumps
        for y in range(1, h + 1):
            if (x, y, z) in cells:
                fix(b, x, y, z, DRIP)
        tip(b, x, h + 1, z, True, 1)
    pool = {(x, 0, z) for x in range(11, 14) for z in range(10, 13)} | {(3, 0, 9), (3, 0, 10), (4, 0, 9), (4, 0, 10)}
    pool = {p for p in pool if (p[0], 1, p[2]) in cells and b.blocks[(p[0], 1, p[2])][0] == AIR}
    for x, _, z in sorted(pool):
        b.set(x, -1, z, DRIP, protect=True)
    basin(b, pool)
    for x, z, n in ((10, 9, 2), (6, 9, 1), (12, 11, 3), (4, 10, 2), (9, 12, 2), (6, 13, 1), (11, 7, 2)):
        t = max((y for y in range(1, 9) if (x, y, z) in cells), default=0)
        if t > 3:
            tip(b, x, t, z, False, min(n, t - 3))
    for x, z, n in ((5, 6, 2), (12, 7, 1), (6, 11, 1), (10, 13, 2), (4, 12, 1)):
        tip(b, x, 1, z, True, n)
    b.pot(10, 1, 14)
    b.pot(6, 1, 14)
    b.pot(2, 1, 6)
    b.suspicious(10, 0, 9)
    b.suspicious(5, 0, 9)
    fix(b, 14, 1, 7, "wall")
    standing_lantern(b, 14, 2, 7)
    t = max(y for y in range(1, 10) if (8, y, 12) in cells)
    b.shaft(8, 12, t + 1, 18 - t)                       # gravel-plugged way in, over the approach
    b.breach(0, 2, 0, 16, 4, 16, count=3)


# ---------------------------------------------------------------- the deep dark: rooms built to be crossed quietly

QUIET = "minecraft:gray_wool"


def runner(b, cells, y):
    """Carpet that muffles steps. The first and last cells before a stone stay bare."""
    for x, z in cells:
        fix(b, x, y, z, "minecraft:cyan_carpet" if (x + z) % 4 == 0 else "minecraft:gray_carpet")


def veins(b, cells, y, wall):
    faces = ",".join(f"{f}={'true' if f == wall else 'false'}" for f in ("down", "east", "north", "south", "up", "west"))
    for x, z in cells:
        plant(b, x, y, z, f"minecraft:sculk_vein[{faces},waterlogged=false]")


def listening_cell(b):
    """Deep dark: a padded cell with a narrow window slit into the rock, where someone sat and listened."""
    cells = box(1, 1, 1, 7, 4, 7) | box(2, 5, 3, 6, 5, 5)
    hollow(b, cells)
    b.rooms = [(0, 0, 0, 8, 6, 8)]
    wear(b)
    for z in range(1, 8):                               # wool panels between stone ribs
        if z % 2:
            for x in (0, 8):
                for y in (2, 3):
                    fix(b, x, y, z, QUIET)
    for z in (2, 4, 6):
        for x in (1, 7):
            column(b, x, z, 1, 4)
    b.fill(3, 1, 1, 5, 1, 1, "brick", protect=True)
    fix(b, 4, 1, 1, "chiseled")
    b.waystone(4, 2, 1, facing="south")
    for x in (3, 5):
        candles(b, x, 2, 1, 2, "gray")
    for x in (3, 4, 5):
        fix(b, x, 0, 2, "accent" if b.theme_name != "sculk" else "chiseled")
    keep(b, 4, 2, 4, 7, 0)
    runner(b, [(4, z) for z in range(4, 8)], 1)
    fix(b, 1, 1, 3, stair(b, "west"))                   # the listener's seat and slit
    fix(b, 0, 3, 3, slab(b, "slab", "top"))
    fix(b, 7, 1, 3, "minecraft:lectern[facing=west,has_book=false,powered=false]")
    b.pot(1, 1, 7)
    b.pot(7, 1, 5)
    b.suspicious(6, 0, 6)
    veins(b, [(2, 7), (3, 7), (6, 7)], 3, "south")
    for x, z in ((2, 6), (3, 6), (6, 3), (6, 4)):
        b.set(x, 0, z, "minecraft:sculk")
    b.breach(2, 1, 8, 6, 3, 8, count=2)


def silent_hall(b):
    """Deep dark: a long hall with a muffled aisle, benches facing the stone, and a frame whose bell was taken down."""
    cells = box(1, 1, 1, 15, 5, 15)
    for x in range(1, 16):
        h = 8 if abs(x - 8) < 3 else 7 if abs(x - 8) < 4 else 0
        if h:
            cells |= box(x, 6, 1, x, h, 15)
    hollow(b, cells)
    b.rooms = [(0, 0, 0, 16, 9, 16)]
    wear(b)
    for x in (4, 12):
        for z in (3, 6, 9, 12, 15):
            column(b, x, z, 1, 5)
    for x in (0, 16):                                   # wool panels along both aisles
        for z in range(1, 16):
            if z % 3:
                for y in (2, 3, 4):
                    fix(b, x, y, z, QUIET if (z + y) % 5 else "minecraft:cyan_wool")
    b.fill(5, 1, 1, 11, 1, 4, "brick", protect=True)    # the choir
    for x in range(6, 11):
        b.stairs(x, 1, 5, "north")
    fix(b, 5, 1, 5, "brick")
    fix(b, 11, 1, 5, "brick")
    fix(b, 8, 1, 2, "chiseled")
    b.waystone(8, 2, 2, facing="south")
    for x in (6, 10):                                   # the empty bell frame over the stone
        column(b, x, 1, 2, 6)
    for x in range(6, 11):
        fix(b, x, 7, 1, "brick")
    fix(b, 8, 6, 1, "minecraft:chain[axis=y,waterlogged=false]")
    for x in (5, 11):
        candles(b, x, 2, 3, 4, "gray")
        candles(b, x, 2, 4, 2, "cyan")
    keep(b, 8, 6, 8, 15, 0)
    runner(b, [(8, z) for z in range(6, 16)], 1)
    rows = [z for z in (8, 10, 12, 14)]
    for z in rows:                                      # benches; some have been pushed aside
        for x in (5, 6, 10, 11):
            if b.pristine or b.rng.random() < .8:
                fix(b, x, 1, z, stair(b, "south"))
    soul = True
    for z in (6, 12):
        hanging_lantern(b, 6, 6, z, 2, soul=soul)
        hanging_lantern(b, 10, 6, z, 2, soul=soul)
    coffin(b, 2, 1, 4, "z")
    coffin(b, 14, 1, 10, "z")
    b.pot(1, 1, 1)
    b.pot(15, 1, 1)
    b.pot(1, 1, 15)
    b.suspicious(2, 0, 9)
    b.suspicious(14, 0, 6)
    for _ in range(26):
        x, z = b.rng.choice((1, 2, 3, 13, 14, 15)), b.rng.randint(1, 15)
        if (x, 0, z) not in b.protected:
            b.set(x, 0, z, "minecraft:sculk")
    veins(b, [(x, 15) for x in (2, 3, 6, 10, 13, 14)], 3, "south")
    debris(b, box(1, 1, 6, 3, 1, 15) | box(13, 1, 6, 15, 1, 15), 5)
    b.shaft(8, 13, 9, 10)                               # gravel-plugged way in, over the carpet
    b.breach(0, 1, 5, 16, 5, 16, count=3)


# ---------------------------------------------------------------- rivers (full cubes; floor y=2, stone on a plinth at y=5)

def plinth(b, x=4, z=4, facing="north"):
    b.fill(x - 1, 3, z - 1, x + 1, 3, z + 1, "brick", protect=True)
    fix(b, x, 4, z, "chiseled")
    b.waystone(x, 5, z, facing=facing)


def stepping_piers(b):
    """River: a line of square piers that once carried people across, the stone on the middle one."""
    b.foundation(0, 0, 8, 8)
    for x in range(9):
        for z in range(9):
            if (x + 2 * z) % 5 != 0:
                b.set(x, 2, z, "floor")
    plinth(b)
    for (x, z), h in (((0, 0), 3), ((7, 0), 2), ((0, 7), 1), ((7, 7), 3)):
        for i in (0, 1):
            for k in (0, 1):
                b.fill(x + i, 3, z + k, x + i, 2 + h - (i * k if h > 1 else 0), z + k, "brick")
    for x, z in ((4, 0), (4, 8), (0, 4), (8, 4)):
        b.set(x, 3, z, "cobble")
    b.set(4, 2, 8, "minecraft:mossy_cobblestone", protect=True)   # 1.22.1: the stepping stone stood over a gap in the bed
    b.set(3, 4, 5, "light")
    b.set(5, 4, 3, "light")
    b.suspicious(2, 2, 4)
    b.suspicious(6, 2, 6)
    b.erode(0.10)


def broken_bridge(b):
    """River: two abutments and the pier between them. The arches are gone; the stone stays on the pier."""
    b.foundation(0, 1, 8, 7)
    b.fill(0, 2, 2, 8, 2, 6, "floor")
    plinth(b)
    for x in (0, 8):
        b.fill(x, 3, 2, x, 5, 6, "brick")
        b.fill(x, 6, 2, x, 6, 6, "cobble")
        b.set(x, 7, 2, "brick")
        b.set(x, 7, 6, "brick")
        i = 1 if x == 0 else -1
        b.fill(x + i, 6, 3, x + i, 6, 5, "brick")      # the springing of each arch, corbelled out
        b.fill(x + i, 5, 3, x + i, 5, 5, "cobble")
        b.protected.update((x + i, y, z) for y in (5, 6) for z in (3, 4, 5))
        b.protected.update((x, y, z) for y in range(3, 7) for z in (3, 4, 5))
    for x, z in ((2, 2), (3, 6), (6, 6), (5, 2)):       # fallen voussoirs on the bed
        b.set(x, 3, z, "cobble")
    b.set(3, 4, 3, "light")
    b.set(5, 4, 5, "light")
    b.suspicious(2, 2, 5)
    b.erode(0.08)


def open_apse(b):
    """River: half a round chapel, its curved wall upstream, open towards the current."""
    b.foundation(0, 0, 8, 8)
    for x in range(9):
        for z in range(9):
            d = ((x - 4) ** 2 + (z - 4) ** 2) ** .5
            if d < 4.6:
                b.set(x, 2, z, "accent" if 2.6 < d < 3.4 else "floor")
            if 3.6 <= d < 4.6 and z <= 4:
                h = (5, 5, 4, 3, 2)[z]
                b.fill(x, 3, z, x, 2 + h, z, "brick")
                if h == 5 and x % 2 == 0:
                    b.set(x, 4, z, "accent")
    plinth(b, facing="south")
    b.column(1, 3, 7, 2, "brick")
    b.column(7, 3, 7, 1, "brick")
    b.set(3, 4, 3, "light")
    b.set(5, 4, 3, "light")
    b.suspicious(6, 2, 6)
    b.erode(0.08)


# (theme, structure the layout can stand in for) -> layouts added to that structure's template pool
SHARED = {"crypt_cell": cross_cell, "pillared_vault": round_vault, "stair_sanctum": double_sanctum}
OWN = {"deep": (cistern_cell, great_cistern), "lush": (root_garden, overgrown_conservatory),
       "dripstone": (basin_cell, organ_hall), "sculk": (listening_cell, silent_hall)}
LAYOUTS = {}
for _theme, (_small, _large) in OWN.items():
    LAYOUTS[_theme, "crypt_cell"] = [cross_cell, _small]
    LAYOUTS[_theme, "pillared_vault"] = [round_vault]
    LAYOUTS[_theme, "stair_sanctum"] = [double_sanctum]
    LAYOUTS[_theme, "grand_crypt"] = [two_level_crypt, _large]
LAYOUTS["nether", "nether_crypt"] = [cross_cell]
LAYOUTS["nether", "nether_vault"] = [round_vault]
LAYOUTS["nether", "nether_hall"] = [double_sanctum]
LAYOUTS["drowned", "drowned_shrine"] = [stepping_piers, broken_bridge, open_apse]