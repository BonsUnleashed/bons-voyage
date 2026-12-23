package dev.agentcraft.waystoneruins;

import dev.agentcraft.waystoneruins.claims.Claims;
import dev.agentcraft.waystoneruins.protect.WaystoneProtection;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import net.blay09.mods.waystones.api.WaystoneOrigin;
import net.blay09.mods.waystones.api.WaystonesAPI;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.MapItem;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.ChunkStatus;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import net.minecraft.world.level.saveddata.maps.MapDecoration;
import net.minecraft.world.level.saveddata.maps.MapItemSavedData;
import org.apache.logging.log4j.LogManager;

/**
 * Bons Voyage 1.21.0: a chart used on a ruin's waystone leads to the nearest ruin the player has not used yet, in
 * explored land or not.
 *
 * The search runs on one thread of its own, never on the server's. It goes through the placement candidates nearest
 * first, asks Claims which of them generate (the same question world generation asks, answered from the seed), and
 * has the game work out the structure starts of the chosen chunk, exactly as the locate command does, before it
 * believes the answer: land that was generated before a ruin was added holds none, and other mods may refuse a site.
 * The chart is used up only when there is something to show for it.
 *
 * SRG: m_20148_ getUUID, m_20194_ getServer, m_130010_ isRunning, m_6846_ getPlayerList, m_11259_ getPlayer,
 * m_7726_ getChunkSource, m_8431_ getChunkFuture, f_62315_ STRUCTURE_STARTS, m_6633_ getAllStarts, m_73602_ getPieces,
 * m_73547_ StructurePiece.getBoundingBox, m_162394_ getCenter, m_191961_ inflatedBy, m_71051_ isInside.
 */
public final class Charts {
    private Charts() {
    }

    /** Search radius in chunks, time limit, and how near a ruin may be to count as the one the player stands in. */
    static int radius = 375;
    static long limitMillis = 20_000L;
    private static final int NEAR = 96;

    private static final Set<UUID> RUNNING = ConcurrentHashMap.newKeySet();
    private static ExecutorService worker;

    private static synchronized ExecutorService worker() {
        if (worker == null) {
            worker = Executors.newSingleThreadExecutor(r -> {
                Thread t = new Thread(r, "Bons Voyage charts");
                t.setDaemon(true);
                return t;
            });
        }
        return worker;
    }

    static void survey(ServerPlayer player, ServerLevel level, BlockPos here) {
        UUID id = player.m_20148_();
        if (!RUNNING.add(id)) {
            say(player, "The ink is still moving.");
            return;
        }
        List<BlockPos> known = new ArrayList<>();
        for (var w : WaystonesAPI.getActivatedWaystones(player)) {
            if (w.getPos() != null && level.m_46472_().equals(w.getDimension())) known.add(w.getPos());
        }
        String group = Claims.groupAt(level, here);
        say(player, "The ink begins to move.");
        var server = level.m_7654_();
        worker().execute(() -> {
            BlockPos found = null;
            try {
                found = search(level, group, here, known);
            } catch (Throwable t) {
                LogManager.getLogger("Bons Voyage").warn("Bons Voyage chart search failed", t);
            } finally {
                BlockPos dest = found;
                if (server.m_130010_()) server.execute(() -> deliver(id, level, here, dest));
                RUNNING.remove(id);
            }
        });
    }

    static BlockPos search(ServerLevel level, String group, BlockPos here, List<BlockPos> known) throws Exception {
        long end = System.nanoTime() + TimeUnit.MILLISECONDS.toNanos(limitMillis);
        for (Claims.Candidate c : Claims.around(level, group, here.m_123341_() >> 4, here.m_123343_() >> 4, radius)) {
            long left = end - System.nanoTime();
            if (left <= 0 || !level.m_7654_().m_130010_()) return null;
            if (!Claims.generates(level, c)) continue;
            ChunkAccess chunk = level.m_7726_().m_8431_(c.x(), c.z(), ChunkStatus.f_62315_, true)
                    .get(left, TimeUnit.NANOSECONDS).left().orElse(null);
            if (chunk == null) continue;
            for (StructureStart start : new ArrayList<>(chunk.m_6633_().values())) {
                if (!start.m_73603_() || !WaystoneProtection.isRuin(level, start.m_226861_())) continue;
                var box = start.m_73602_().get(0).m_73547_();
                BlockPos centre = box.m_162394_();
                var around = box.m_191961_(4);
                if (flat(centre, here) > (long) NEAR * NEAR && known.stream().noneMatch(around::m_71051_)) return centre;
            }
        }
        return null;
    }

    private static long flat(BlockPos a, BlockPos b) {
        long dx = a.m_123341_() - b.m_123341_(), dz = a.m_123343_() - b.m_123343_();
        return dx * dx + dz * dz;
    }

    private static void deliver(UUID id, ServerLevel level, BlockPos here, BlockPos dest) {
        ServerPlayer player = level.m_7654_().m_6846_().m_11259_(id);
        if (player == null) return;
        if (dest == null) dest = registered(player, level, here);
        if (dest == null) {
            say(player, "The ink stays pale. There is no ruin left to find within reach of this one.");
            return;
        }
        var bag = player.m_150109_();
        for (int i = 0; i < bag.m_6643_(); i++) {
            ItemStack stack = bag.m_8020_(i);
            if (!Roads.chart(stack)) continue;
            stack.m_41774_(1);
            ItemStack map = map(level, dest);
            if (!player.m_36356_(map)) player.m_36176_(map, false);
            say(player, "The chart shows a ruin about " + Math.round(Math.sqrt(flat(dest, here)) / 10) * 10 + " blocks to the "
                    + direction(dest.m_123341_() - here.m_123341_(), dest.m_123343_() - here.m_123343_()) + ".");
            return;
        }
    }

    /** The nearest ruin stone somebody has already found: the answer when the search ran out of time or land. */
    private static BlockPos registered(ServerPlayer player, ServerLevel level, BlockPos here) {
        Set<UUID> known = new HashSet<>();
        for (var w : WaystonesAPI.getActivatedWaystones(player)) known.add(w.getWaystoneUid());
        return WaystonesAPI.getAllWaystones(player.m_20194_())
                .filter(w -> w.isValid() && w.getOrigin() == WaystoneOrigin.DUNGEON && level.m_46472_().equals(w.getDimension()))
                .filter(w -> !known.contains(w.getWaystoneUid()) && w.getPos() != null && flat(w.getPos(), here) > (long) NEAR * NEAR)
                .min(Comparator.comparingLong(w -> flat(w.getPos(), here))).map(w -> w.getPos()).orElse(null);
    }

    static ItemStack map(ServerLevel level, BlockPos dest) {
        ItemStack result = MapItem.m_42886_(level, dest.m_123341_(), dest.m_123343_(), (byte) 2, true, true);
        MapItemSavedData.m_77925_(result, dest, "+", MapDecoration.Type.RED_X);
        result.m_41714_(Component.m_237113_("Lost Road  /  X " + dest.m_123341_() + "  Z " + dest.m_123343_()));
        return result;
    }

    static String direction(int dx, int dz) {
        String[] names = {"east", "south-east", "south", "south-west", "west", "north-west", "north", "north-east"};
        return names[Math.floorMod(Math.round((float) (Math.atan2(dz, dx) / (Math.PI / 4))), 8)];
    }

    private static void say(ServerPlayer player, String text) {
        player.m_5661_(Component.m_237113_(text), false);
    }
}
