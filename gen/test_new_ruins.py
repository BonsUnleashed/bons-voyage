"""1.21.0-beta.3: free arrivals, mirrored copies, extra layouts, Nether and End biomes, and the config switches."""
import json
import re
import tempfile
import unittest
from pathlib import Path

import arrivals
import build as release
import designs6 as d6
import designs7 as d7
from audit_access import design_cases
from core import NETHER_THEMES, Build, parse_state
from mirror import apply as mirror_build

JAVA = Path(release.ROOT) / "src/main/java/dev/agentcraft/waystoneruins/ruins/RuinSwitches.java"


def case(name, fn, theme, kind, folder, **kw):
    """The finished Build, not only the emitted file."""
    kept = {}
    emit = Build.emit

    def keep(b, path):
        kept["b"] = b
        return emit(b, path)
    Build.emit = keep
    try:
        sid, root, _ = release.build_template(name, fn, theme, kind, folder, **kw)
    finally:
        Build.emit = emit
    return kept["b"], root


class ArrivalTests(unittest.TestCase):
    def test_every_waystone_has_a_free_landing(self):
        checked = 0
        with tempfile.TemporaryDirectory() as folder:
            for name, fn, theme, kind in design_cases():
                with self.subTest(design=name, theme=theme):
                    b, _ = case(name, fn, theme, kind, folder)
                    arrivals.check(b, kind)
                    checked += 1
        self.assertGreater(checked, 180)

    def test_a_wall_in_front_of_the_stone_is_refused(self):
        b = Build("walled_in", "default")
        b.fill(0, 2, 0, 4, 2, 4, "floor")
        b.waystone(2, 3, 2, facing="south")
        b.set(2, 4, 3, "brick")
        with self.assertRaisesRegex(ValueError, "landing blocked"):
            arrivals.apply(b)

    def test_a_ceiling_becomes_a_top_slab(self):
        b = Build("low_ceiling", "default")
        b.fill(0, 2, 0, 4, 2, 4, "floor")
        b.waystone(2, 3, 2, facing="south")
        b.fill(0, 6, 0, 4, 6, 4, "minecraft:stone_bricks")
        arrivals.apply(b)
        self.assertEqual(parse_state(b.blocks[(2, 6, 3)][0])[1]["type"], "top")


    def test_a_buried_stone_has_a_hollow_in_front(self):
        for name, fn in release.SUNKEN.items():
            with self.subTest(design=name), tempfile.TemporaryDirectory() as folder:
                b, _ = case(name, fn, "default", "sunken", folder)
                (x, y, z), facing = arrivals.find_stone(b)
                dx, dz = arrivals.DIRS[facing]
                for level in (0, 1, 2, 3):          # Waystones asks for levels 0 and 1, the body needs 1 to 3
                    self.assertEqual(b.blocks[(x + dx, y + level, z + dz)][0], "minecraft:air")
                self.assertTrue(arrivals.collides(b.blocks[(x + dx, y - 1, z + dz)][0], 2), "something to stand on")
                self.assertLess(y + 3, 8, "the hollow stays below the surface")


class NetherLandingTests(unittest.TestCase):
    def test_a_ruin_on_the_nether_floor_leaves_no_landing_cell_to_the_basalt(self):
        for theme, designs in d7.NETHER_FLOOR.items():
            for name, fn in designs.items():
                with self.subTest(design=name), tempfile.TemporaryDirectory() as folder:
                    b, _ = case(name, fn, theme, "surface", folder)
                    (x, y, z), facing = arrivals.find_stone(b)
                    dx, dz = arrivals.DIRS[facing]
                    for level in (1, 2, 3):
                        entry = b.blocks.get((x + dx, y + level, z + dz))
                        self.assertIsNotNone(entry, level)
                        self.assertFalse(arrivals.collides(entry[0], level), entry[0])


class EndLandTests(unittest.TestCase):
    def test_the_void_is_no_level_ground(self):
        plain = release.site_modifier("x", 4, [15, 12, 15])["spawn_condition"]
        end = release.site_modifier("x", 4, [15, 12, 15], release.END_LAND)["spawn_condition"]
        self.assertEqual(end["offset"], plain["offset"])
        height, grid = end["condition"]["conditions"]
        self.assertEqual(grid, plain["condition"])
        self.assertEqual((height["range_type"], height["permitted_range"][0]), ("absolute", release.END_LAND))
        self.assertNotIn("heightmap", height)          # without one the filter looks at the site's own height

    def test_mountain_and_lake_biomes_are_left_out(self):
        gone = {b if isinstance(b, str) else b["id"] for b in release.BIOME_TAG_REMOVALS["end"]}
        self.assertLessEqual({"betterend:crystal_mountains", "betterend:painted_mountains", "betterend:megalake",
                              "betterend:megalake_grove", "minecraft:the_end"}, gone)


class MirrorTests(unittest.TestCase):
    def test_a_mirrored_copy_is_the_reflection_of_its_original(self):
        for name, fn, theme in (("tholos", release.GREEK_GRAND["tholos"], "greek"), ("rib_nave", d7.rib_nave, "soul")):
            with self.subTest(design=name), tempfile.TemporaryDirectory() as folder:
                plain, _ = case(name, fn, theme, "surface", folder)
                blocks = {p: parse_state(s)[0] for p, (s, _) in plain.blocks.items()}
                mirror_build(plain)
                turned = {p: parse_state(s)[0] for p, (s, _) in plain.blocks.items()}
                axis = min(p[0] for p in blocks) + max(p[0] for p in blocks)
                offset = {axis - x for x, _, _ in blocks}
                self.assertEqual(offset, {x for x, _, _ in turned})
                self.assertEqual({(axis - x, y, z): n for (x, y, z), n in blocks.items()}, turned)

    def test_mirroring_never_needs_a_wider_site(self):
        for cfg_name, cfg in release.SETS.items():
            for designs, theme, kind in release.set_groups(cfg):
                for name in designs:
                    if release.wants_mirror(cfg_name, name, theme, cfg, kind):
                        self.assertNotIn((theme, name), d6.LAYOUTS)


class LayoutTests(unittest.TestCase):
    def test_every_cave_type_has_ten_rooms(self):
        for theme in ("deep", "lush", "dripstone", "sculk"):
            rooms = set(release.UNDER) | {fn.__name__ for (t, _), fns in d6.LAYOUTS.items() if t == theme for fn in fns}
            self.assertEqual(len(rooms), 10, (theme, sorted(rooms)))

    def test_layouts_only_join_pools_that_exist(self):
        pools = {(theme, name) for cfg in release.SETS.values() for designs, theme, _ in release.set_groups(cfg) for name in designs}
        self.assertFalse(set(d6.LAYOUTS) - pools)


class LandTests(unittest.TestCase):
    def names(self, tag):
        return {v["id"] if isinstance(v, dict) else v for v in release.BIOME_TAGS[tag]}

    def test_the_kinds_of_nether_land_do_not_overlap(self):
        seen = {}
        for tag in sorted(NETHER_THEMES - {"nether"}):
            for biome in self.names(tag):
                self.assertNotIn(biome, seen, f"{biome} in {tag} and {seen.get(biome)}")
                seen[biome] = tag
        self.assertEqual({b for b in seen if b.startswith("minecraft:")},
                         {"minecraft:nether_wastes", "minecraft:crimson_forest", "minecraft:warped_forest",
                          "minecraft:soul_sand_valley", "minecraft:basalt_deltas"})

    def test_modded_biomes_are_optional(self):
        for tag, values in list(release.BIOME_TAGS.items()) + list(release.BIOME_TAG_REMOVALS.items()):
            for v in values:
                name = v["id"] if isinstance(v, dict) else v
                if not name.lstrip("#").startswith("minecraft:"):
                    self.assertEqual(v, release.opt(name), tag)

    def test_every_kind_of_land_has_its_own_ruin_on_the_floor(self):
        self.assertEqual(set(d7.NETHER_FLOOR), NETHER_THEMES - {"nether"})
        homes = set(release.NETHER_HOME.values())
        self.assertTrue(homes <= NETHER_THEMES)
        spec = release.structure_json("x", "soul", "nether_floor", ground=2, height=14)
        self.assertEqual(spec["type"], "waystone_ruins:nether_floor")
        self.assertEqual(set(spec), {"type", "biomes", "spawn_overrides", "start_pool", "step", "terrain_adaptation",
                                     "ground", "headroom", "misses"})
        old = release.structure_json("x", "nether", "cave", heights=(32, 90), theme="nether")
        steps = ["raw_generation", "lakes", "local_modifications", "underground_structures", "surface_structures", "strongholds",
                 "underground_ores", "underground_decoration", "fluid_springs", "vegetal_decoration", "top_layer_modification"]
        for s in (spec, old):
            self.assertGreater(steps.index(s["step"]), steps.index("underground_decoration"), "after the fortress")
            self.assertLess(steps.index(s["step"]), steps.index("vegetal_decoration"), "before the plants")
        self.assertTrue(2 <= spec["headroom"] <= 32 and 0 <= spec["misses"] <= 0.5)


class SwitchTests(unittest.TestCase):
    def test_every_group_in_the_data_is_a_config_switch_and_back(self):
        source = JAVA.read_text(encoding="utf-8")
        keys = set(re.findall(r'GROUPS\.put\("(\w+)"', source))
        used = set()
        for set_name, cfg in release.SETS.items():
            for _, theme, _ in release.set_groups(cfg):
                used |= set(release.switch_groups(set_name, theme))
        self.assertEqual(keys, used)

    def test_a_great_dungeon_answers_to_two_switches(self):
        self.assertEqual(release.switch_groups("mega_red", "babylon"), ["babylonian", "great_dungeons"])
        self.assertEqual(release.switch_groups("small_cherry", "cherry"), ["greek"])
        self.assertEqual(release.switch_groups("undercroft", "default"), ["waybuilder"])
        self.assertEqual(json.loads(json.dumps(release.switch_modifier("tholos_cherry", "tholos", ["greek"])))["spawn_condition"],
                         {"type": "waystone_ruins:enabled", "ruin": "tholos", "id": "tholos_cherry", "groups": ["greek"]})


if __name__ == "__main__":
    unittest.main(verbosity=2)
