"""1.21.0-beta.3: a second, mirrored copy of ruins that had only one layout.

Minecraft already turns a ruin in four directions; the mirrored copy adds the four it cannot reach by turning.
Designs that weather at random are also weathered anew (another seed), so the two copies crumble differently.
The mirror is taken along x after every check, and the access check runs again on the result.
"""
import copy

from core import parse_state

SWAP = {"east": "west", "west": "east", "left": "right", "right": "left",
        "inner_left": "inner_right", "inner_right": "inner_left", "outer_left": "outer_right", "outer_right": "outer_left",
        "ascending_east": "ascending_west", "ascending_west": "ascending_east", "north_east": "north_west",
        "north_west": "north_east", "south_east": "south_west", "south_west": "south_east"}

# Block-state properties that do not depend on direction, seen in the templates. A new one stops the build.
NEUTRAL = {"half", "type", "waterlogged", "layers", "origin", "open", "powered", "lit", "signal_fire", "hanging", "cracked",
           "candles", "level", "axis", "up", "down", "north", "south", "vertical_direction", "thickness", "has_book", "snowy",
           "age", "berries", "distance", "persistent", "tilt", "stage", "attachment", "enabled", "pickles", "dusted", "attached",
           "conditional", "eye", "moisture", "bloom", "can_summon", "shrieking", "sculk_sensor_phase", "power", "occupied",
           "flower_amount", "ominous"} | {f"slot_{i}_occupied" for i in range(6)}


def props(name, p):
    out = {}
    for k, v in p.items():
        if k in ("facing", "shape", "hinge"):
            out[k] = SWAP.get(v, v)
        elif k == "orientation":
            out[k] = "_".join(SWAP.get(part, part) for part in v.split("_"))
        elif k == "rotation":
            out[k] = str((16 - int(v)) % 16)
        elif k == "east":
            out["west"] = v
        elif k == "west":
            out["east"] = v
        elif k == "type" and name.endswith("chest"):
            out[k] = SWAP.get(v, v)
        elif k in NEUTRAL:
            out[k] = v
        else:
            raise ValueError(f"mirror: unknown property {k}={v} on {name}")
    return out


def state(s):
    name, p = parse_state(s)
    if not p:
        return s
    q = props(name, p)
    return name + "[" + ",".join(f"{k}={q[k]}" for k in sorted(q)) + "]"


def entity(be):
    if not be:
        return be
    be = copy.deepcopy(be)
    if isinstance(be.get("final_state"), str):
        be["final_state"] = state(be["final_state"])
    was = be.get("WasBlock")
    if isinstance(was, dict) and was.get("Properties"):
        was["Properties"] = props(was["Name"], was["Properties"])
    sherds = be.get("sherds")
    if sherds and len(sherds) == 4:                          # back, left, right, front
        be["sherds"] = [sherds[0], sherds[2], sherds[1], sherds[3]]
    return be


def apply(b):
    """Flip a finished build along x, inside its own bounds; every recorded position moves with it."""
    xs = [p[0] for p in b.blocks]
    total = min(xs) + max(xs)

    def at(p):
        return (total - p[0], *p[1:])

    b.blocks = {at(p): (state(s), entity(be)) for p, (s, be) in b.blocks.items()}
    b.protected = {at(p) for p in b.protected}
    if hasattr(b, "secret_blocks"):
        b.secret_blocks = {at(p) for p in b.secret_blocks}
    if hasattr(b, "rooms"):
        b.rooms = [(total - r[3], r[1], r[2], total - r[0], r[4], r[5]) for r in b.rooms]
    if hasattr(b, "focal_space"):
        b.focal_space = at(b.focal_space)
    if getattr(b, "waystone_chest", None):
        b.waystone_chest = at(b.waystone_chest)
    restore = getattr(b, "waystone_chest_restore", None)
    if restore and "[" in restore:
        b.waystone_chest_restore = state(restore)
    b.mirrored = True
    return b
