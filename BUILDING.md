# Building Bons Voyage 1.22.1

Build the Forge jar first. On Windows, use JDK 21 and Python 3.11 or newer. The dependency
versions used are listed in README.md. Both targets share the same structure
generator. The change list in decisions.json selects the nine revised sites by exact ID.
The remove list names the four retired sites. The generation exclusions are defined in
gen/build.py.

## NeoForge 1.21.1

After building Forge, place the three NeoForge files listed in deps/lock.json beside
that file. Use a separate NeoForge 21.1.252 server installation and a fresh output folder.
Run this from the repository root, replacing the example paths with your own.

```text
py build_port.py --server "C:/Minecraft/NeoForge" --jdk "C:/Java/jdk-21"
```

The result is in dist-neo. The port script verifies the dependency hashes, translates the
shared Java sources, and converts the resources for Minecraft 1.21.1. The source archive
contains no game files or dependency jars.

`port/extra/` holds the one class only this build needs. Lithostitched wraps every structure with a spawn
condition, and the wrapper has no number in the structure registry. Minecraft 1.21.1 looks structures up by
that number, so its own location check never finds a ruin. The advancements ask `waystone_ruins:in_ruin` instead.

## Forge 1.20.1

Use Python 3.11 or newer and JDK 17 or newer. The recorded reproducibility checks
use JDK 21 with Java 17 bytecode output. Install Forge 1.20.1-47.4.16 in a separate
server directory, then put Waystones 14.1.21, Balm 7.3.44 and Lithostitched 1.4.11 in
that directory's `mods` folder. These dependencies and Minecraft's libraries are not
included here.

```text
python build_release.py --server "/path/to/forge-server" --jdk "/path/to/jdk"
```

The output is `dist/waystone_ruins-1.22.1.jar`. The generator's intermediate
`waystone_ruins-1.22.1-data.jar` contains data only; ship the combined jar.
Compilation uses the Forge server's installed SRG libraries. Use the combined file for the port.

```text
python -m unittest discover -s gen -p "test*.py"
python gen/audit_access.py --seeds 5 --pristine
```

`gen/selected_sources/` holds the authored structure templates the generator
starts from. `gen/culture_names.py` holds the curated name lists. The Java source
carries the ruin-name pools and never changes the player's global Waystones name
settings.

The naming integration looks a stone's ruin up by structure tag first, then unwraps
Lithostitched's delegating structure wrappers; it always requires the stone to lie
inside a structure piece, and existing names are preserved.

Placement claims (1.19.1): every school and tier keeps its own structure set and grid, but each set's
placement is `waystone_ruins:claimed_spread`. A candidate is refused when a higher-ranked set of the same
realm (overworld, underground, nether, end) generates within the claim radius, so ruins of different sets
never share a site. Ranks and radii: `gen/claims_data.py`; rule: `src/main/java/dev/agentcraft/waystoneruins/claims`.

Retired designs (1.19.2): the Waybuilder Workshop joins wine_villa, drakkar_shed and the badlands
step_pyramid. Each stays registered, so worlds that already contain one load cleanly, but
`exclude_from_set` in `gen/build.py` keeps it out of every structure set, so it never generates.

Coarser site grid (1.19.3): every surface and End ruin's Lithostitched site check keeps its
radius and both height filters; grids of radius 12 and more sample every 5 to 8 blocks instead of
every 4 (the divisor of the radius nearest to 6, at most radius / 2, `site_step` in `gen/build.py`),
so each site costs fewer terrain-height queries; radius-8 grids keep 4. Every grid still covers its
corners, edge midpoints, centre and a ring inside the footprint.

Content polish (1.19.4): school-specific pottery keepsakes in existing curiosity,
hidden treasury and record caches; three existing books gain cross-site hints; six existing brushable
positions use archive, storehouse, ceremonial or shelter finds. Common entries are
exchanged at equal weights, preserving valuable-find probabilities. Ordinary task
and goal discoveries retain toasts without chat announcements; challenges retain
both. No blocks, placement settings, structure IDs or runtime classes change.

Settings, waystone chests and protected stones (1.20.0):

- `config/bons_voyage-common.toml` (read before a world loads; new chunks only):
  `worldgen.spacing_multiplier` (default 1.0, range 0.25 to 4.0) scales every ruin set's spacing, separation and
  claim radius when the structure sets are decoded, so Structurify and datapacks still act on top;
  `waystone_chests.enabled` (default false) and one loot-table list per realm (`surface`, `underground`, `water`,
  `nether`, `end`; vanilla chest tables by default, so items other mods add to them can appear; an empty list uses
  the mod's own `waystone_ruins:chests/waystone_chest/<realm>` table).
- `serverconfig/bons_voyage-server.toml` (per world, synced to clients): `waystones.unbreakable` (default true).
- The default spacing of every set is now the spacing the author's own pack runs (small 17/8, grand 27/14, sunken
  20/10, crypts and Nether 22/11, End 29/14, river 15/7, great dungeons 55/28, origin 103/51, undercroft 34/17).
- Every waystone template carries one chest cell beside its stone, chosen by `gen/waystone_chest.py` (never in the
  column a teleporting player lands in, never in a redesigned stone's clear dais, never cutting a route; 361 of 362
  templates, the sacbe gate excepted). The processor `waystone_ruins:waystone_chest`, first in each of those
  templates' processor lists, returns the cell exactly as it was before while the chests are off (air, the recorded
  decor block, or no block at all), and otherwise picks the chest's loot table from the configured list.
- Stones generate with `origin=dungeon` (still "generated" for Waystones, so naming on first use is unchanged). That
  block state reaches the client, so client and server both refuse a survival player's dig. Stones of ruins
  generated before 1.20.0 (`origin=wilderness`) are protected on the server when they stand inside a ruin. Creative
  players can still break them; player-placed stones are never protected.

Cheaper placement claims (1.20.1): the claim rule gives the same answer for every set and chunk as 1.20.0, with
less work. Only `src/main/java/dev/agentcraft/waystoneruins/claims` and the version changed; every data file is
byte-identical.

- A neighbouring candidate's trial placement (the expensive part: ground-height queries) now runs before the
  question whether that neighbour is blocked itself. Most candidates do not fit, and for those the walk to their own
  neighbours is skipped.
- A neighbour that is already known to generate decides at once; unknown neighbours are worked out strongest set
  first.
- Two world-generation threads no longer work out the same candidate at the same time: the second waits for the
  first one's answer (for at most half a second, then it works it out itself as before).
- Every part of the rule is a pure function of the seed and the terrain, so the order in which the parts are looked
  at cannot change an answer. `ClaimedSpread.baseAccepts` is the vanilla random_spread answer without the claim.

More ruins, charts and switches (1.21.0):

- `gen/arrivals.py` works out where Waystones sets a traveller down beside each stone and opens that spot. The build
  fails when a template with a stone has a solid block there.
- `gen/designs6.py` holds the underground and river layouts, `gen/designs7.py` the five Nether ruins. `gen/mirror.py` makes
  a mirrored copy of ruins that had a single shape; the copy is weathered again with its own seed, and its waystone and doors
  are turned with it. Every template of beta 2 is still in the jar under its old name. Apart from the opened arrival spots
  they are byte for byte the same, so ruins that were half generated when the mod was updated still finish.
- The structure type `waystone_ruins:nether_floor` stands a ruin on a real Nether floor. It reads the noise columns under
  up to 81 positions within 32 blocks, nearest first, takes the first with enough headroom, and gives up when none has. Every Nether
  ruin is placed in the step `fluid_springs`, after basalt columns, bastions and fortresses, whose supports would fill it. `misses` is the share of columns that may
  be off.
- Each ruin has a Lithostitched modifier `<ruin>_enabled.json` with the condition `waystone_ruins:enabled`. The condition reads
  the `[ruins]` section of the config when a world loads. The claim rule asks the same question, so a ruin that is switched
  off does not keep its neighbours away.
- `Charts.java` asks the claim rule, on a thread of its own, which candidates near the player generate. It loads no chunks. It reads
  at most 375 chunks around the player and stops after 20 seconds.

Finish pass (1.22.1):

- A jigsaw piece is placed with every block state exactly as stored, and nothing recomputes it. `gen/states.py` holds the
  game's own rules for states that depend on neighbours: walls, fences, stairs, vines, dripstone, plants, snow, falling
  blocks. `gen/finish.py` runs last on every ruin and settles it by those rules. It draws no random numbers.
- The build ends with an error when any template still holds a block the game would change, drop or let fall at the first
  touch. Gravel plugs in shafts are the one exception: they are meant to fall.
- `dress_tops` puts snow on what stands above the ground only. It used to cover buried footings too, and those cells dug
  pits around the ruins in snowy land.
- The random swap from cobblestone walls to mossy ones is now made in the generator, because a swapped wall lost its sides.
- No ruin, structure ID, size, chest or placement setting changed. All 589 templates keep their names.

## License and attribution

See LICENSE for the MIT terms and NOTICE.md for provenance, the substantial AI
assistance and third-party credits. Required mods and Minecraft assets are not
bundled or relicensed. The separate worker fixtures stay out of both builds.
