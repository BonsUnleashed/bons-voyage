"""1.21.0-beta.3: open space in front of every waystone, at build time.

Waystones puts an arriving player in front of the stone, one and a half blocks above its base. The body then
reaches from +1.5 to +3.3, so the front cell has to be free at levels 1 and 2 and in the lower part of level 3
(a full block at level 0 is only a higher floor).
Waystones takes the first side, the front before all others, whose cells at levels 0 and 1 are not full blocks.
Under the soil that must be the front, or it may choose a side where only those two cells are free.
35 templates had a ceiling, a wall or a post there. Landing.java moves a blocked player aside and stays as the
safety net; with this pass it no longer has anything to do in a freshly generated ruin.

The buildings keep their look:
  * a ceiling at level 3 becomes a top slab of the same stone: flush from above, half a block higher from below;
  * a ceiling at level 2 is opened by one cell, closed again by a top slab above it;
  * a thin slab canopy is raised by half a block over the three by three cells around the stone;
  * a stone that faced a wall is turned to its open side, and three stones or posts are set one or two blocks over;
  * a sunken ruin, whose stone lies in the ground, gets a hollow of four cells in front of it, still under the soil;
  * a ruin on the Nether floor writes its landing as air, because basalt columns grow before it is placed.

Runs after every random step, so nothing else in a template changes.
"""
from core import parse_state

# Kinds whose landing is always written as air: a sunken stone lies in the soil, and a ruin on the Nether floor is
# placed after the basalt columns, which could stand in a cell the template leaves open.
FILLED = ("sunken", "nether_floor")

DIRS = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}

# The stone faced a wall although another side is open.
TURN = {"ziggurat": "south", "ishtar_gate": "west", "chultun_house": "south"}

CANOPY = {"step_pyramid", "scribe_house"}

SLABS = {
    "stone_bricks": "stone_brick", "cracked_stone_bricks": "stone_brick", "chiseled_stone_bricks": "stone_brick",
    "mossy_stone_bricks": "mossy_stone_brick", "cobblestone": "cobblestone", "mossy_cobblestone": "mossy_cobblestone",
    "andesite": "andesite", "polished_andesite": "polished_andesite", "dirt_path": "cobblestone", "coarse_dirt": "cobblestone",
    "sandstone": "sandstone", "cut_sandstone": "cut_sandstone", "smooth_sandstone": "smooth_sandstone",
    "chiseled_sandstone": "smooth_sandstone", "red_sandstone": "red_sandstone", "cut_red_sandstone": "cut_red_sandstone",
    "smooth_red_sandstone": "smooth_red_sandstone", "quartz_block": "quartz", "smooth_quartz": "smooth_quartz",
    "chiseled_quartz_block": "quartz", "calcite": "smooth_quartz", "diorite": "diorite", "polished_diorite": "polished_diorite",
    "mud_bricks": "mud_brick", "packed_mud": "mud_brick", "terracotta": "mud_brick", "blue_terracotta": "mud_brick",
    "cyan_terracotta": "mud_brick", "lapis_block": "mud_brick", "moss_block": "mossy_cobblestone",
    "deepslate_bricks": "deepslate_brick", "cracked_deepslate_bricks": "deepslate_brick", "deepslate_tiles": "deepslate_tile",
    "cracked_deepslate_tiles": "deepslate_tile", "cobbled_deepslate": "cobbled_deepslate", "tuff": "cobbled_deepslate",
    "polished_deepslate": "polished_deepslate", "chiseled_deepslate": "polished_deepslate", "sculk": "deepslate_tile",
    "dripstone_block": "cobbled_deepslate", "polished_blackstone_bricks": "polished_blackstone_brick",
    "cracked_polished_blackstone_bricks": "polished_blackstone_brick", "blackstone": "blackstone",
    "end_stone_bricks": "end_stone_brick", "end_stone": "end_stone_brick", "purpur_block": "purpur",
    "spruce_planks": "spruce", "nether_bricks": "nether_brick", "red_nether_bricks": "red_nether_brick",
    "crimson_planks": "crimson", "warped_planks": "warped",
}

# Growth that must not stand in the landing cell (the dripstone theme scatters tips at random).
LOOSE = ("pointed_dripstone", "amethyst_cluster")

SOFT = {"air", "cave_air", "void_air", "structure_void", "water", "vine", "grass", "fern", "dead_bush", "seagrass", "torch",
        "wall_torch", "soul_torch", "soul_wall_torch", "light", "glow_lichen", "hanging_roots", "moss_carpet",
        "spore_blossom", "small_dripleaf", "snow", "crimson_roots", "warped_roots", "nether_sprouts", "crimson_fungus",
        "warped_fungus", "twisting_vines", "twisting_vines_plant", "weeping_vines", "weeping_vines_plant", "cave_vines",
        "cave_vines_plant", "ladder", "sculk_vein"}


def find_stone(b):
    for pos, (state, _) in b.blocks.items():
        if state.startswith("waystones:") and "half=lower" in state:
            return pos, parse_state(state)[1]["facing"]
    return None, None


def collides(state, level):
    """Does this block reach into the arriving body at `level` above the stone's base (1, 2 or 3)?"""
    name, props = parse_state(state)
    name, props = name.split(":", 1)[1], props or {}
    if name in SOFT or name.endswith(("_carpet", "_button", "_pressure_plate")):
        return False
    if name.endswith("_slab"):
        kind = props.get("type", "bottom")
        return {1: kind != "bottom", 2: True, 3: kind != "top"}[level]
    return True


def turn(b, facing):
    for pos, (state, be) in list(b.blocks.items()):
        if state.startswith("waystones:"):
            name, props = parse_state(state)
            props["facing"] = facing
            b.blocks[pos] = (name + "[" + ",".join(f"{k}={v}" for k, v in props.items()) + "]", be)


def shift(b, x, y, z, facing, old_base="minecraft:air"):
    (ox, oy, oz), _ = find_stone(b)
    for dy in range(3):
        b.set(ox, oy + dy, oz, "minecraft:air")
    b.protected.discard((ox, oy - 1, oz))
    if old_base:
        b.set(ox, oy - 1, oz, old_base)
    b.set(x, y - 1, z, "chiseled", protect=True)
    b.waystone(x, y, z, facing=facing)


def authored(b):
    """The few buildings where a slab cannot do it."""
    if b.name in TURN:
        turn(b, TURN[b.name])
    if b.name == "bone_vault":
        # The last rib arched over the landing. The stone moves one block back, against the end wall.
        shift(b, 4, 2, 11, "north")
    elif b.name == "sacbe_gate":
        # The stone stood behind the gate, facing its wall. It now closes the causeway, seen through the arch.
        shift(b, 14, 3, 3, "west", old_base=None)
        for y in range(3, 7):
            b.set(13, y, 3, "minecraft:air", protect=True)
    elif b.name == "roundhouse":
        # One roof post stood directly in front of the stone: a pair with a beam frames it instead.
        for y in range(3, 7):
            b.set(7, y, 4, "minecraft:air", protect=True)
            for x in (6, 8):
                b.set(x, y, 4, "pillar", protect=True)
        for x in (6, 7, 8):
            b.set(x, 7, 4, "minecraft:spruce_log[axis=x]", protect=True)


def cap(state):
    name, _ = parse_state(state)
    name = name.split(":", 1)[1]
    base = name[:-7] if name.endswith("_stairs") else SLABS.get(name)
    return f"minecraft:{base}_slab[type=top,waterlogged=false]" if base else None


def apply(b, kind="surface"):
    """Clear the landing of this build; raises when a blocked cell has no authored answer."""
    lower, _ = find_stone(b)
    if lower is None:
        return []
    authored(b)
    (x, y, z), facing = find_stone(b)
    dx, dz = DIRS[facing]
    fx, fz = x + dx, z + dz
    changed = []

    def buried(yy):
        """An undefined cell keeps the local ground, except in the open air over a surface ruin."""
        if kind == "water":
            return False
        return kind in ("cave", "sunken") or yy <= (b.ground_y if b.ground_y is not None else 2)

    if kind == "sunken":
        for dy, state in ((0, "minecraft:air"), (-1, "cobble")):          # the stone's own level, and a floor under it
            if (fx, y + dy, fz) not in b.blocks:
                b.set(fx, y + dy, fz, state, protect=True)
                changed.append((dy, "ground"))
    ceiling = None
    for level in (1, 2, 3):
        pos = (fx, y + level, fz)
        entry = b.blocks.get(pos)
        if entry is None:
            if kind in FILLED:
                b.set(*pos, "minecraft:air", protect=True)
                changed.append((level, "ground"))
                continue
            if not buried(pos[1]):
                continue
            state = ceiling or b.resolve("cobble")
        else:
            state = entry[0]
            if not collides(state, level):
                continue
        name = parse_state(state)[0].split(":", 1)[1]
        if name in LOOSE:
            b.set(*pos, "minecraft:air")
            changed.append((level, name))
            continue
        if level < 2 or (entry and entry[1] is not None):
            raise ValueError(f"{b.name}/{b.theme_name}: waystone landing blocked at level {level} by {name}")
        if level == 2:
            ceiling = state
            b.set(*pos, "minecraft:air", protect=True)
        elif name.endswith("_slab"):
            top = name.join(("minecraft:", "[type=top,waterlogged=false]"))
            if b.name in CANOPY:
                for cx in range(x - 1, x + 2):
                    for cz in range(z - 1, z + 2):
                        if parse_state(b.blocks.get((cx, pos[1], cz), ("minecraft:air",))[0])[0].endswith("_slab"):
                            b.set(cx, pos[1], cz, top)
            b.set(*pos, top, protect=True)
        else:
            slab = cap(state)
            if slab is None:
                raise ValueError(f"{b.name}/{b.theme_name}: no slab for the ceiling {name} over the waystone landing")
            b.set(*pos, slab, protect=True)
        changed.append((level, name))
    check(b, kind)
    return changed


def check(b, kind="surface"):
    """The rule itself: every waystone template must pass this before it is written."""
    (x, y, z), facing = find_stone(b)
    dx, dz = DIRS[facing]
    if kind == "sunken":
        own, floor = b.blocks.get((x + dx, y, z + dz)), b.blocks.get((x + dx, y - 1, z + dz))
        if own is None or collides(own[0], 1) or floor is None or not collides(floor[0], 2):
            raise ValueError(f"{b.name}/{b.theme_name}: the hollow in front of the buried stone does not reach its base")
    for level in (1, 2, 3):
        entry = b.blocks.get((x + dx, y + level, z + dz))
        if entry is None and kind in ("cave", *FILLED):
            raise ValueError(f"{b.name}/{b.theme_name}: waystone landing left to the ground at level {level}")
        if entry and collides(entry[0], level):
            raise ValueError(f"{b.name}/{b.theme_name}: waystone landing still blocked at level {level} by {entry[0]}")
