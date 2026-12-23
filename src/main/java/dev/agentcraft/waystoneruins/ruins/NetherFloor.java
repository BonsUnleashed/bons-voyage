package dev.agentcraft.waystoneruins.ruins;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.world.level.NoiseColumn;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureType;
import net.minecraft.world.level.levelgen.structure.pools.JigsawPlacement;
import net.minecraft.world.level.levelgen.structure.pools.StructureTemplatePool;

/**
 * Bons Voyage 1.21.0: a one-piece ruin that stands on the floor of the Nether.
 *
 * Heightmaps return the Nether's roof, and a random height almost never meets a floor. This type first lets the jigsaw
 * placement pick the template and its rotation, then reads the terrain noise under that footprint (getBaseColumn, the
 * same source vanilla's Nether fossils use) for a height where it can stand, and places the same piece there. The
 * positions up to 32 blocks around the start chunk are tried, nearest first. No chunk is loaded, and the result
 * depends on the seed and the chunk only, so Claims may ask for it at any time from any thread.
 *
 * ground    the template layer that becomes the floor
 * headroom  free blocks wanted above the floor
 * misses    the part of the sampled columns that may be unsuitable (0 = none)
 *
 * SRG: m_214086_ findGenerationPoint, m_213658_ type, m_226567_ settingsCodec, f_226621_.. GenerationContext parts,
 * m_227238_ JigsawPlacement.addPieces, m_226677_ getPiecesBuilder, m_192798_ getBoundingBox, m_214184_ getBaseColumn,
 * m_183556_ NoiseColumn.getBlock, m_280555_ blocksMotion, m_60795_ isAir, m_6337_ getSeaLevel, m_142062_ getMinY,
 * m_6331_ getGenDepth, m_203407_ getNoiseBiome, m_224579_ sampler, m_188503_ nextInt.
 */
public final class NetherFloor extends Structure {
    public static final Codec<NetherFloor> CODEC = RecordCodecBuilder.<NetherFloor>mapCodec(i -> i.group(
            m_226567_(i),
            StructureTemplatePool.f_210555_.fieldOf("start_pool").forGetter(s -> s.pool),
            Codec.intRange(0, 64).fieldOf("ground").forGetter(s -> s.ground),
            Codec.intRange(2, 32).fieldOf("headroom").forGetter(s -> s.headroom),
            Codec.doubleRange(0.0, 0.5).fieldOf("misses").forGetter(s -> s.misses)
    ).apply(i, NetherFloor::new)).codec();
    public static final StructureType<NetherFloor> TYPE = () -> CODEC;

    /** How far the ground may lie below and above the floor layer; the footings reach two blocks further down. */
    private static final int DOWN = 2, UP = 3;
    private static final int STEP = 5, REACH = 80;
    /** Shifts of the footprint, nearest first: every 8 blocks, 32 blocks to each side. */
    private static final int[][] TRIES = tries(4, 8);

    private static int[][] tries(int rings, int pace) {
        List<int[]> out = new ArrayList<>();
        for (int i = -rings; i <= rings; i++) {
            for (int j = -rings; j <= rings; j++) out.add(new int[]{i * pace, j * pace});
        }
        out.sort(java.util.Comparator.comparingInt(t -> t[0] * t[0] + t[1] * t[1]));
        return out.toArray(new int[0][]);
    }

    private final Holder<StructureTemplatePool> pool;
    private final int ground, headroom;
    private final double misses;

    public NetherFloor(StructureSettings settings, Holder<StructureTemplatePool> pool, int ground, int headroom, double misses) {
        super(settings);
        this.pool = pool;
        this.ground = ground;
        this.headroom = headroom;
        this.misses = misses;
    }

    @Override
    public StructureType<?> m_213658_() {
        return TYPE;
    }

    @Override
    protected Optional<GenerationStub> m_214086_(GenerationContext ctx) {
        int x = ctx.f_226628_().m_45604_(), z = ctx.f_226628_().m_45605_();
        Optional<GenerationStub> plan = place(ctx, new BlockPos(x, 0, z));
        if (plan.isEmpty()) return plan;
        BoundingBox box = plan.get().m_226677_().m_192798_();
        Terrain terrain = new Terrain(ctx);
        for (int[] shift : TRIES) {
            int floor = floor(ctx, terrain, box, shift[0], shift[1]);
            if (floor != Integer.MIN_VALUE) {
                // A single pool element's origin lands one block below the height it is given.
                return place(ctx, new BlockPos(x + shift[0], floor + 1 - ground, z + shift[1]));
            }
        }
        return Optional.empty();
    }

    /** The same template and rotation every time: each call starts the chunk's random sequence afresh. */
    private Optional<GenerationStub> place(GenerationContext ctx, BlockPos pos) {
        var fresh = new GenerationContext(ctx.f_226621_(), ctx.f_226622_(), ctx.f_226623_(), ctx.f_226624_(), ctx.f_226625_(),
                ctx.f_226627_(), ctx.f_226628_(), ctx.f_226629_(), ctx.f_226630_());
        return JigsawPlacement.m_227238_(fresh, pool, Optional.empty(), 1, pos, false, Optional.empty(), REACH);
    }

    /** The height of a floor that carries the footprint, or MIN_VALUE. */
    private int floor(GenerationContext ctx, Terrain terrain, BoundingBox box, int dx, int dz) {
        int x0 = box.m_162395_() + dx, x1 = box.m_162399_() + dx, z0 = box.m_162398_() + dz, z1 = box.m_162401_() + dz;
        int cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
        if (!biome(ctx, cx, 48, cz) && !biome(ctx, cx, 96, cz)) return Integer.MIN_VALUE;
        int low = ctx.f_226622_().m_6337_() + 1;
        int high = ctx.f_226622_().m_142062_() + ctx.f_226622_().m_6331_() - headroom - 2;
        List<Integer> floors = new ArrayList<>();
        for (int y = low; y <= high; y++) {
            if (terrain.solid(cx, y, cz) && terrain.free(cx, y + 1, y + headroom, cz)) floors.add(y);
        }
        if (floors.isEmpty()) return Integer.MIN_VALUE;
        int nx = (x1 - x0) / STEP + 1, nz = (z1 - z0) / STEP + 1;
        int first = Math.floorMod(cx * 31 + cz, floors.size());     // no preference for the lowest level
        for (int k = 0; k < floors.size(); k++) {
            int y = floors.get((first + k) % floors.size());
            if (y - ground < ctx.f_226622_().m_142062_() || !biome(ctx, cx, y, cz)) continue;
            int allowed = (int) (misses * (nx + 1) * (nz + 1)), low4 = (nx + 1) * (nz + 1) / 4;
            for (int i = 0; i <= nx && allowed >= 0; i++) {
                for (int j = 0; j <= nz && allowed >= 0; j++) {
                    int x = x0 + (x1 - x0) * i / nx, z = z0 + (z1 - z0) * j / nz;
                    if (!terrain.solid(x, y - DOWN, z) || !terrain.free(x, y + UP + 1, y + UP + 1, z)) allowed--;
                    else if (!terrain.free(x, y + UP + 2, y + headroom, z) && --low4 < 0) allowed = -1;
                }
            }
            if (allowed >= 0) return y;
        }
        return Integer.MIN_VALUE;
    }

    private static boolean biome(GenerationContext ctx, int x, int y, int z) {
        return ctx.f_226630_().test(ctx.f_226623_().m_203407_(x >> 2, y >> 2, z >> 2, ctx.f_226624_().m_224579_()));
    }

    /** Terrain noise columns under one start, each read once. */
    private static final class Terrain {
        private final GenerationContext ctx;
        private final Map<Long, NoiseColumn> columns = new HashMap<>();

        Terrain(GenerationContext ctx) {
            this.ctx = ctx;
        }

        private BlockState at(int x, int y, int z) {
            return columns.computeIfAbsent((long) x << 32 | z & 0xFFFFFFFFL, k ->
                    ctx.f_226622_().m_214184_(x, z, ctx.f_226629_(), ctx.f_226624_())).m_183556_(y);
        }

        boolean solid(int x, int y, int z) {
            return at(x, y, z).m_280555_();
        }

        boolean free(int x, int from, int to, int z) {
            for (int y = from; y <= to; y++) {
                if (!at(x, y, z).m_60795_()) return false;
            }
            return true;
        }
    }
}
