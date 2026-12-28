## Bons Voyage 1.22.1

A polish update. Nothing new to find, but the ruins themselves look and hold together better.

### Fixed

- **No more pits around snowy ruins.** Ruins in snowy land dug one-block holes into the ground around them, with snow at the bottom. The ground now stays whole.
- **Walls join up.** Low stone walls stood as rows of loose posts until you placed a block next to them. They now connect from the start, and so do the corners of some stairs.
- **No more bare dirt squares.** Ferns and grass around many ruins stood on a square of plain dirt. They grow on grass now, and dead bushes in the desert stand in sand.
- **Loose stones are gone.** A few ruins had a stone, a beam or a roof corner floating in the air after weathering.
- **Nothing falls apart when you touch it.** Snow, vines, dripstone, moss, sand and hanging plants that could not hold where they were have been removed or given something to hold on to. Lanterns no longer stand on a path that cannot carry them, and paths no longer turn to dirt under a chest or a step.
- **Chests open towards you.** In four ruins a chest faced the wall. The optional waystone chests got the same fix.
- **The falling water at the Mouth of the Underworld falls.** It was a single block of water hanging in the air.
- **Buried pools stay in their basin.** In two ruins a corridor cut through a basin, and the water would have run down the corridor.

### Changed

- Comments in `config/bons_voyage-common.toml` now use the names of the five schools. Your settings stay as they are.

### Updating

Replace the file. Ruins you have already found stay as they are, and new ones appear in newly generated chunks. Rarity, loot and locations have not changed. Back up your world before changing mods.

### Choose one file

| Minecraft | Loader | Waystones | Balm | Lithostitched |
|---|---|---|---|---|
| 1.20.1 | Forge 47.4.16+ | 14.1.21+ | 7.3.44+ | 1.4.11+ |
| 1.21.1 | NeoForge 21.1.252+ | 21.1.48+ | 21.0.68+ | 1.4.11+ |

Install the matching file and all three dependencies on the client and server.

Developed with AI assistance. See NOTICE.md for attribution.

## Bons Voyage 1.21.0

More to find in the Nether, in the End, underground and on the surface. Charts can lead you to ruins nobody has seen yet, you can switch off the ruins you don't like, and there is a build for Minecraft 1.21.1.

### New ruins

- **A ruin for each Nether land.** Ember kilns in the nether wastes, a lodge in the crimson forest, a grove in the warped forest, a nave of ribs in the soul sand valley and a court of columns in the basalt deltas. Five older Nether ruins now keep to the land that suits them.
- **Modded End biomes.** End ruins can now appear in End biomes added by other mods.
- **Eleven new underground layouts.** A walled garden and an overgrown conservatory in lush caves, a hall of stone organ pipes in dripstone caves, a silent hall in the deep dark, and several cisterns, vaults and crypts.
- **Three new ruins on the river bed.** Stepping piers, a broken bridge and half a round chapel, all under water.
- **Nine ruins with new layouts.** The Heartlands and Frostlands barrows, five courtyard sanctums, the Court of the Common Exchange and the Belfry of the Lost Signal.
- **Toll offices.** Small sealed rooms beside some of the larger ruins, with the same kind of loot as the other hidden rooms.
- **More variety on the surface.** Most ruins that came in one shape now have a mirrored copy, weathered differently.

### On the road

- **Charts.** Use a Chart of the Lost Roads on the waystone of a ruin and it becomes a map to the nearest one you haven't activated, even in land that hasn't been generated yet, up to 6,000 blocks away. The search runs in the background for a few seconds. You keep the chart if it finds nothing.
- **Expedition books.** Five short accounts that turn up in chests. A few mention where to look for a hidden room.
- **Knock on the floor.** Inside a ruin, sneak and use a brush on the paving. You hear it when there is a ladder, chest or barrel below.
- **Safer arrivals.** Blocked spots in front of waystones have been cleared. If something still stands in the way, you land on clear ground beside it.

### Better placement

- **Nether ruins stand on the ground.** The new ones, and the two largest older ones, look for a real floor with enough room above it.
- **Fortresses no longer fill Nether ruins.** A fortress built over a ruin ran its supports down through the rooms and could wall in the waystone. Ruins are now built after it.
- **The Basalt Transfer Citadel can be found.** Its rule for flat ground was so strict that this dungeon never turned up in our tests.
- **End ruins need land.** Ruins could hang in the void between islands, cut off and without a waystone. That no longer happens in newly generated chunks.
- **Better footing.** Foundations reach down over short gaps, and ruins leave existing containers and portals alone.
- **Lighter world generation.** The checks that keep ruins apart do less work.

### Settings

- **Choose your ruins.** The new `[ruins]` section in `config/bons_voyage-common.toml` has a switch for each culture and kind of ruin. Single ruins can go in the `disabled` list.

### Updating

Replace the file. Ruins you have already found stay as they are, and new ones appear in newly generated chunks. Back up your world before changing mods.

If you played one of the betas: on Minecraft 1.21.1, the advancements for finding ruins now work. Nothing else changed since beta 3.

### Choose one file

| Minecraft | Loader | Waystones | Balm | Lithostitched |
|---|---|---|---|---|
| 1.20.1 | Forge 47.4.16+ | 14.1.21+ | 7.3.44+ | 1.4.11+ |
| 1.21.1 | NeoForge 21.1.252+ | 21.1.48+ | 21.0.68+ | 1.4.11+ |

Install the matching file and all three dependencies on the client and server.

Developed with AI assistance. See NOTICE.md for attribution.

# Bons Voyage 1.21.0-beta.3

More to find in the Nether, in the End and underground. Charts can lead you to ruins nobody has seen yet, and you can switch off the ruins you don't like.

### New since beta 2

- **A ruin for each Nether land.** Ember kilns in the nether wastes, a lodge in the crimson forest, a grove in the warped forest, a nave of ribs in the soul sand valley and a court of columns in the basalt deltas. Five older Nether ruins now keep to the land that suits them.
- **Nether ruins stand on the ground.** The new ones, and the two largest older ones, look for a real floor with enough room above it.
- **The Basalt Transfer Citadel can be found.** Its rule for flat ground was so strict that this dungeon never turned up in our tests of beta 2.
- **Fortresses no longer fill Nether ruins.** A fortress built over a ruin ran its supports down through the rooms and could wall in the waystone. Ruins are now built after it.
- **Modded End biomes.** End ruins can now appear in End biomes added by other mods.
- **End ruins need land.** Where a mod leaves large empty stretches between its islands, such as BetterEnd, ruins could hang in the void, cut off and without a waystone. That no longer happens in newly generated chunks.
- **Eleven new underground layouts.** A walled garden and an overgrown conservatory in lush caves, a hall of stone organ pipes in dripstone caves, a silent hall in the deep dark, and several cisterns, vaults and crypts.
- **Three new ruins on the river bed.** Stepping piers, a broken bridge and half a round chapel, all under water.
- **More variety on the surface.** Most ruins that came in one shape now have a mirrored copy, weathered differently.
- **Charts look further.** A Chart of the Lost Roads now also finds ruins in land that hasn't been generated yet, up to 6,000 blocks away. It works in the background for a few seconds. You keep the chart if it finds nothing.
- **Choose your ruins.** The new `[ruins]` section in `config/bons_voyage-common.toml` has a switch for each culture and kind of ruin. Single ruins can go in the `disabled` list.
- **Clear landings.** In 36 ruin templates something solid stood where the waystone sets you down. Those spots are open now. Waystones that lie buried under a sunken ruin have a small hollow in front of them.

### Updating

Replace the file. Ruins you have already found stay as they are, and new ones appear in newly generated chunks.

### Choose one file

| Minecraft | Loader | Waystones | Balm | Lithostitched |
|---|---|---|---|---|
| 1.20.1 | Forge 47.4.16+ | 14.1.21+ | 7.3.44+ | 1.4.11+ |
| 1.21.1 | NeoForge 21.1.252+ | 21.1.48+ | 21.0.68+ | 1.4.11+ |

Install the matching file and all three dependencies on the client and server.

This is a beta. Back up your world first. 1.20.0 is still the stable version.

Developed with AI assistance. See NOTICE.md for attribution.

# Bons Voyage 1.21.0-beta.2

The first beta added a journal, a second advancement tab, tile puzzles by the road and a set of seals to collect. Together they felt like a quest log, and that isn't what this mod is for. They are gone. You find ruins because you went looking.

### Removed since beta 1

- The journal and its 17 advancements. The seven older advancements are unchanged.
- The posts with coloured tiles, and their puzzles.
- The five school seals and the rewards tied to them.

### New compared with 1.20.0

- **Nine ruins with new layouts.** The Heartlands and Frostlands barrows, five courtyard sanctums, the Court of the Common Exchange and the Belfry of the Lost Signal.
- **Toll offices.** Small sealed rooms beside some of the larger ruins, with the same kind of loot as the other hidden rooms.
- **Expedition books.** Five short accounts that turn up in chests. A few mention where to look for a hidden room.
- **Charts.** Use a Chart of the Lost Roads on the waystone of a ruin and it becomes a map to the nearest one you haven't activated. It only knows ruins in terrain that already exists. If there is none, you keep the chart.
- **Knock on the floor.** Inside a ruin, sneak and use a brush on the paving. You hear it when there is a ladder, chest or barrel below.
- **Safer arrivals.** If the spot in front of a ruin's waystone is blocked, you land on clear ground beside it.
- **Better footing.** Foundations reach down over short gaps, and ruins leave existing containers and portals alone.
- **Lighter world generation.** The checks that keep ruins apart do less work.
- **Minecraft 1.21.1.** There is now a NeoForge build.

### Coming from beta 1

Replace the file. The journal tab disappears, tile posts already in your world stay as plain blocks, and items you picked up stay yours. The first time old areas load, the log may show a few lines with 'Exception loading structure piece'. Those are the removed posts, and the ruins themselves are not affected. This version also fixes sneaking with a brush: suspicious sand and gravel above a hidden chest can be brushed normally.

### Choose one file

| Minecraft | Loader | Waystones | Balm | Lithostitched |
|---|---|---|---|---|
| 1.20.1 | Forge 47.4.16+ | 14.1.21+ | 7.3.44+ | 1.4.11+ |
| 1.21.1 | NeoForge 21.1.252+ | 21.1.48+ | 21.0.68+ | 1.4.11+ |

Install the matching file and all three dependencies on the client and server. New buildings appear in newly generated chunks.

This is a beta. It was tested on dedicated servers for both loaders, including a world made with beta 1. Playing with a client still needs more testing, so back up your world first. 1.20.0 is still the stable version.

Developed with AI assistance. See NOTICE.md for attribution.

# Bons Voyage 1.21.0-beta.1

Withdrawn and replaced by beta 2, which lists what stayed and what was removed.

# Bons Voyage 1.20.0

- **A chest at every waystone, if you want one.** Set `enabled = true` under `[waystone_chests]` in `config/bons_voyage-common.toml` and every newly generated ruin gets one chest beside its waystone. The loot comes from vanilla chest tables picked by region (dungeon, mineshaft and ruined portal chests on land, shipwreck chests on river beds, fortress chests in the Nether, End city chests in the End), so items that other mods add to those tables can turn up too. Each list can be edited. Off by default.
- **Waystones in ruins can't be broken.** Survival players, machines, withers and explosions leave them alone; creative players can still break them. This works whatever Waystones' own `generatedWaystonesUnbreakable` setting says, and it covers ruins generated by earlier versions too. Turn it off with `unbreakable = false` in the world's `serverconfig/bons_voyage-server.toml`.
- **New spacing setting.** `spacing_multiplier` in `config/bons_voyage-common.toml` scales the distance between all ruins: 1.5 puts them about 1.5 times as far apart, 0.75 brings them closer. Structurify and datapack settings still apply on top.
- **New default spacing.** The defaults now match the author's own modpack, about 15 percent tighter than before (small ruins 17/8 chunks instead of 20/10, grand temples 27/14 instead of 32/16), so ruins are somewhat more common. Set `spacing_multiplier = 1.2` for about the old spacing.

Spacing and chests apply to newly generated chunks. Thanks to GohTheCrow for the suggestions.

For Minecraft 1.20.1, Forge 47.4.16+. Requires Waystones 14.1.21+, Balm 7.3.44+ and Lithostitched 1.4.11+ on client and server.

Tested on dedicated servers. With only the required mods: every ruin layout with the chests off and on, seven kinds of ruins generated naturally, waystone names on first use, breaking refused. In a 500-mod pack with the chests off: the same ruins in the same places as 1.19.3.

Developed with AI assistance. See NOTICE.md for attribution.


# Bons Voyage 1.19.4

- School-specific pottery keepsakes in curiosity caches, hidden treasuries and school-affiliated record caches. Existing treasury rewards are preserved, with one pottery keepsake added.
- Three existing lore books now offer subtle clues to discoveries in other ruins.
- Selected archive, storehouse, ceremonial and shelter archaeology sites have more appropriate common finds. Valuable-find probabilities are unchanged.
- Ordinary discovery advancements still show personal notifications but no longer announce in chat. Challenge advancements retain both.

Structure layouts, placement rules, generation frequency and dependencies are unchanged. New template details appear in newly generated ruins. Already-generated books and containers are not rewritten; unopened record caches can use the updated loot tables.

For Minecraft 1.20.1, Forge 47.4.16+. Requires Waystones 14.1.21+, Balm 7.3.44+ and Lithostitched 1.4.11+ on client and server.

Validation: 49 generator tests passed. Release comparison verified unchanged block geometry, placement data and Java classes. No fresh in-game validation is claimed for this content-only update.

Developed with AI assistance. See NOTICE.md for attribution.

# Bons Voyage 1.19.3

First public release. Minecraft 1.20.1, Forge 47.4.16 or newer.

- **Faster world generation.** Ruins check the ground at fewer points while they look
  for a site, about half as many in fresh terrain, and still sit as flat as before.
- **The Waybuilder Workshop no longer generates.** Its id stays registered, so worlds
  that already hold one keep loading.
- **One ruin per site.** Ruins of different kinds no longer land side by side. Each
  structure set keeps its own spacing, and a site now gives way when a larger Bons
  Voyage ruin generates nearby. In the test world no two surface ruins stood closer
  than about 150 blocks, and no spot had more than five within 300 blocks (before: up
  to 14). Grand temples, great dungeons and the First Waystone keep their rarity.
  New chunks only.
- **New school names.** The five schools are now Benben, Herma, Kudurru, Varða and
  Sacbe, each named for a stone its builders raised to mark the world. The Five Schools
  advancement uses the new names. Structure ids are unchanged, so worlds and datapacks
  that refer to them keep working.

## 1.19.0 (private pack build)

- **Surface ruins fit more terrain.** The site check accepts ground from two blocks
  below to three above the reference height. Every ground-contact column of every
  surface template carries two blocks of footing, and the attached pieces of grand
  ruins settle on their own ground instead of hanging at the main building's level.
  Surface ruins pass about 40 percent more candidate sites than before.
- **School names work everywhere.** Ruins wrapped by Lithostitched's structure
  modifiers were getting generic Waystones names. Newly activated stones now draw
  from their school's pool. Existing names are preserved.
- **Atmospheric biomes are covered.** Its rainforests and Kousa Jungle host the
  Sacbe school, Snowy Scrubland the Varða school, and wild
  waystones reach all of its biomes.
- **Two advancements fixed.** The Five Schools now counts every school's great
  dungeon and the Herma school's cherry ruins. What Sleeps Beneath needs the buried
  waystone used, not a walk across the surface.
- **World-generation cost measured.** With only Forge, Waystones, Balm and
  Lithostitched installed, generation ran at the same speed with and without the
  mod in a six-run test.
- **One jar.** Structures and naming ship together, with the MIT license, the
  Python generator, the Java source and the build script.

Earlier versions (1.0 to 1.19.2, August to October 2026) were private pack builds.
Placement changes apply to newly generated chunks; names, tags and advancements
apply after a restart.
