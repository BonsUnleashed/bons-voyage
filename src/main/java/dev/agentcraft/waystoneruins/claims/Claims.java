package dev.agentcraft.waystoneruins.claims;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import net.minecraft.core.RegistryAccess;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.biome.BiomeSource;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.chunk.ChunkGeneratorStructureState;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureSet;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplateManager;

/**
 * The claim rule of {@link ClaimedSpread}, evaluated per dimension.
 *
 * blocked(S, c): some set T of S's claim group outranks S and generates at one of its own candidate chunks within
 * S's radius of c. generates(T, t) = T's vanilla placement accepts t, one of T's structures fits there (biome
 * check, then Lithostitched's site condition: Structure#findValidGenerationPoint, as ChunkGenerator does) and T is
 * not blocked at t itself (recursively; the recursion only climbs to strictly higher-ranked sets, so it ends).
 * Everything is a pure function of seed and terrain noise: no chunk is loaded, nothing depends on generation order
 * or thread timing, and the cache only memoises. Structurify's own checks inside tryGenerateStructure (flatness,
 * overlap claims) are not consulted, so a higher-ranked candidate that only Structurify rejects still claims its
 * area (rare; measured 2 of 21 in the 1.19.1 rig's real-generation box).
 *
 * 1.20.1: the same rule, worked out with less work. The answers are those of 1.20.0 for every set and chunk; only
 * the order in which the parts are looked at changed, and each part is a pure function, so the order cannot show:
 *   - generates() runs the trial placement (the expensive part: ground-height queries) BEFORE it asks whether the
 *     candidate is blocked itself. Nine candidates in ten do not fit, and for those the question about their own
 *     neighbours is never asked. 1.20.0 asked it first and so walked from neighbour to neighbour (up to twelve
 *     levels deep in the measurements), running trial placements for candidates nobody needed.
 *   - blocked() first looks for a neighbour that is already known to generate (one is enough), then works out
 *     the unknown ones, strongest set first.
 *   - A candidate that one thread is working out is not worked out by a second thread at the same time: the
 *     second waits for the first one's answer (for at most {@link #waitMillis}; then it works it out itself, as
 *     1.20.0 always did). With 1.20.0 a fifth to a half of the trial placements of a pre-generation were repeats.
 *     A thread only ever waits for another thread's work on a candidate of a set that outranks every candidate
 *     it is working out itself, so two threads can never wait for each other, and the work it waits for is
 *     always already running on that other thread, never queued behind anything.
 *
 * SRG: m_7726_ getChunkSource, m_255415_ getGeneratorState, m_8481_ getGenerator, m_62218_ getBiomeSource,
 * m_214994_ randomState, m_9598_ registryAccess, m_7654_ getServer, m_236738_ getStructureManager, m_7328_ getSeed,
 * m_175515_ registryOrThrow, m_6579_ entrySet, m_135782_ location, f_210004_/f_210003_ StructureSet placement/
 * structures, f_210026_ entry structure, m_203334_ value, m_227008_ getPotentialStructureChunk, m_226559_ biomes,
 * m_203333_ HolderSet.contains, m_262864_ findValidGenerationPoint, f_45578_/f_45579_ ChunkPos x/z.
 */
public final class Claims {
    private Claims() {
    }

    /** Entries of a dimension's cache before it is emptied. It only memoises, so emptying it changes no answer. */
    static int cacheMax = 200_000;

    /**
     * Longest wait for another thread's answer about the same candidate, in milliseconds. Long enough for every answer
     * measured on the full pack (the slowest took 0.31 s, during the first seconds of a new world), short enough that
     * a thread never loses more than this to a stalled or starved thread before it works the answer out itself.
     * A field, like cacheMax, only so that the test fixture can shorten it; nothing in the mod writes either.
     */
    static long waitMillis = 500L;

    private record Member(int index, ClaimedSpread placement, String id, ClaimedSpread.Claim claim,
                          List<Structure> structures) {
    }

    private record Key(int member, int x, int z) {
    }

    /** A candidate one thread is working out: other threads asking about it wait here. */
    private static final class Pending {
        final Thread owner = Thread.currentThread();
        final CountDownLatch done = new CountDownLatch(1);
        volatile Boolean answer;                           // stays null when the work ended with an exception
    }

    private static final class Ctx {
        final ServerLevel level;
        final ChunkGenerator generator;
        final BiomeSource biomes;
        final RandomState randomState;
        final RegistryAccess registries;
        final StructureTemplateManager templates;
        final long seed;
        final ChunkGeneratorStructureState state;
        final List<Member> members = new ArrayList<>();
        final Map<ClaimedSpread, Member> byPlacement = new HashMap<>();
        /** Per member: the members of its claim group that outrank it, strongest first. */
        final List<Member[]> stronger = new ArrayList<>();
        /** generates(member, chunk): a Boolean once known, a Pending while a thread works it out. */
        final ConcurrentHashMap<Key, Object> cache = new ConcurrentHashMap<>();

        Ctx(ServerLevel level) {
            var source = level.m_7726_();
            this.level = level;
            this.state = source.m_255415_();
            this.generator = source.m_8481_();
            this.biomes = generator.m_62218_();
            this.randomState = source.m_214994_();
            this.registries = level.m_9598_();
            this.templates = level.m_7654_().m_236738_();
            this.seed = level.m_7328_();
        }
    }

    private static final Map<ChunkGeneratorStructureState, Ctx> CONTEXTS = new ConcurrentHashMap<>();

    static void attach(ServerLevel level) {
        if (level.m_46472_() == net.minecraft.world.level.Level.f_46428_) {
            dev.agentcraft.waystoneruins.ruins.RuinSwitches.freeze();
        }
        Ctx ctx = new Ctx(level);
        var sets = new ArrayList<>(ctx.registries.m_175515_(Registries.f_256998_).m_6579_());
        sets.sort(Comparator.comparing(e -> e.getKey().m_135782_().toString()));
        for (var e : sets) {
            StructureSet set = e.getValue();
            if (set.f_210004_() instanceof ClaimedSpread placement) {
                List<Structure> structures = new ArrayList<>();
                for (var entry : set.f_210003_()) structures.add(entry.f_210026_().m_203334_());
                Member m = new Member(ctx.members.size(), placement, e.getKey().m_135782_().toString(),
                        placement.claim(), List.copyOf(structures));
                ctx.members.add(m);
                ctx.byPlacement.put(placement, m);
            }
        }
        for (Member me : ctx.members) {
            List<Member> above = new ArrayList<>();
            for (Member m : ctx.members) {
                if (m != me && m.claim().group().equals(me.claim().group()) && outranks(m, me)) above.add(m);
            }
            above.sort((a, b) -> outranks(a, b) ? -1 : outranks(b, a) ? 1 : 0);
            ctx.stronger.add(above.toArray(new Member[0]));
        }
        CONTEXTS.put(ctx.state, ctx);
        if (!ctx.members.isEmpty() && level.m_46472_() == net.minecraft.world.level.Level.f_46428_) {
            Map<String, Integer> sizes = new java.util.TreeMap<>(groupSizes(ctx.state));
            org.apache.logging.log4j.LogManager.getLogger("Bons Voyage").info(
                    "Bons Voyage placement claims active: {} claimed structure sets, groups {}", ctx.members.size(), sizes);
            double scale = dev.agentcraft.waystoneruins.VoyageConfig.spacingMultiplier();
            if (scale != 1.0) {
                org.apache.logging.log4j.LogManager.getLogger("Bons Voyage").info(
                        "Bons Voyage spacing multiplier {}: spacing, separation and claim radius scaled", scale);
            }
        }
    }

    static void detach(ServerLevel level) {
        CONTEXTS.remove(level.m_7726_().m_255415_());
    }

    /** Members of each claim group in this dimension, for diagnostics. */
    public static Map<String, Integer> groupSizes(ChunkGeneratorStructureState state) {
        Map<String, Integer> out = new HashMap<>();
        Ctx ctx = CONTEXTS.get(state);
        if (ctx != null) for (Member m : ctx.members) out.merge(m.claim().group(), 1, Integer::sum);
        return out;
    }

    /** 1.21.0, for charts: one placement candidate, (x, z) in chunks. */
    public record Candidate(int member, int x, int z, long distance) {
    }

    /** Every candidate of a claim group within radius chunks of (x, z), nearest first. Positions only: cheap. */
    public static List<Candidate> around(ServerLevel level, String group, int x, int z, int radius) {
        Ctx ctx = CONTEXTS.get(level.m_7726_().m_255415_());
        List<Candidate> out = new ArrayList<>();
        if (ctx == null) return out;
        for (Member m : ctx.members) {
            if (!m.claim().group().equals(group)) continue;
            int s = m.placement().m_205003_();
            for (int i = Math.floorDiv(x - radius, s); i <= Math.floorDiv(x + radius, s); i++) {
                for (int j = Math.floorDiv(z - radius, s); j <= Math.floorDiv(z + radius, s); j++) {
                    ChunkPos c = m.placement().m_227008_(ctx.seed, i * s, j * s);
                    long dx = c.f_45578_ - x, dz = c.f_45579_ - z, d = dx * dx + dz * dz;
                    if (d <= (long) radius * radius) out.add(new Candidate(m.index(), c.f_45578_, c.f_45579_, d));
                }
            }
        }
        out.sort(Comparator.comparingLong(Candidate::distance));
        return out;
    }

    /** Does this candidate generate? The question world generation asks, from the same cache; any thread may ask. */
    public static boolean generates(ServerLevel level, Candidate c) {
        Ctx ctx = CONTEXTS.get(level.m_7726_().m_255415_());
        return ctx != null && generates(ctx, ctx.members.get(c.member()), new Key(c.member(), c.x(), c.z()));
    }

    /** The claim group a chart used at pos searches: that of the ruin there; from a crypt it leads to the surface. */
    public static String groupAt(ServerLevel level, net.minecraft.core.BlockPos pos) {
        Ctx ctx = CONTEXTS.get(level.m_7726_().m_255415_());
        Structure here = dev.agentcraft.waystoneruins.protect.WaystoneProtection.ruinAt(level, pos);
        if (ctx != null && here != null) {
            for (Member m : ctx.members) {
                for (Structure s : m.structures()) {
                    for (Structure t = s; ; t = ((dev.worldgen.lithostitched.worldgen.structure.DelegatingStructure) t).delegate()) {
                        if (t == here && !m.claim().group().equals("underground")) return m.claim().group();
                        if (!(t instanceof dev.worldgen.lithostitched.worldgen.structure.DelegatingStructure)) break;
                    }
                }
            }
        }
        return level.m_46472_() == net.minecraft.world.level.Level.f_46429_ ? "nether"
                : level.m_46472_() == net.minecraft.world.level.Level.f_46430_ ? "end" : "overworld";
    }

    static boolean blocked(ClaimedSpread self, ChunkGeneratorStructureState state, int x, int z) {
        Ctx ctx = CONTEXTS.get(state);
        if (ctx == null) return false;                       // not a server level's own generator state
        Member me = ctx.byPlacement.get(self);
        return me != null && blocked(ctx, me, x, z, false);
    }

    /**
     * Does a stronger set of me's group generate within me's radius of (x, z)? The candidates are those 1.20.0
     * looked at (every grid cell of every stronger set that can reach the radius). knownOnly: answer true only
     * from candidates the cache already knows to generate, and work nothing out.
     */
    private static boolean blocked(Ctx ctx, Member me, int x, int z, boolean knownOnly) {
        int r = me.placement().claimRadius();
        if (r <= 0) return false;
        long r2 = (long) r * r;
        List<Key> open = null;                               // candidates without a known answer, strongest set first
        for (Member m : ctx.stronger.get(me.index())) {
            int s = m.placement().m_205003_();
            for (int i = Math.floorDiv(x - r, s); i <= Math.floorDiv(x + r, s); i++) {
                for (int j = Math.floorDiv(z - r, s); j <= Math.floorDiv(z + r, s); j++) {
                    ChunkPos c = m.placement().m_227008_(ctx.seed, i * s, j * s);
                    long dx = c.f_45578_ - x, dz = c.f_45579_ - z;
                    if (dx * dx + dz * dz > r2) continue;
                    Key key = new Key(m.index(), c.f_45578_, c.f_45579_);
                    Object known = ctx.cache.get(key);
                    if (Boolean.TRUE.equals(known)) return true;
                    if (!knownOnly && !Boolean.FALSE.equals(known)) {
                        if (open == null) open = new ArrayList<>();
                        open.add(key);
                    }
                }
            }
        }
        if (open != null) {
            for (Key key : open) {
                if (generates(ctx, ctx.members.get(key.member()), key)) return true;
            }
        }
        return false;
    }

    private static boolean outranks(Member a, Member b) {
        int ra = a.claim().rank(), rb = b.claim().rank();
        return ra != rb ? ra > rb : a.id().compareTo(b.id()) < 0;
    }

    private static boolean generates(Ctx ctx, Member m, Key key) {
        Object seen = ctx.cache.get(key);
        if (seen == null) {
            Pending mine = new Pending();
            seen = ctx.cache.putIfAbsent(key, mine);
            if (seen == null) {                              // this thread works the candidate out
                try {
                    boolean answer = compute(ctx, m, key.x(), key.z());
                    mine.answer = answer;
                    if (ctx.cache.size() > cacheMax) ctx.cache.clear();
                    ctx.cache.put(key, answer);
                    return answer;
                } finally {
                    if (mine.answer == null) ctx.cache.remove(key, mine);
                    mine.done.countDown();
                }
            }
        }
        if (seen instanceof Boolean known) return known;
        Pending theirs = (Pending) seen;                     // another thread is working it out: wait for its answer
        if (theirs.owner != Thread.currentThread()) {        // (never for this thread's own unfinished work)
            try {
                if (theirs.done.await(waitMillis, TimeUnit.MILLISECONDS)) {
                    Boolean answer = theirs.answer;
                    if (answer != null) return answer;
                }
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
        }
        boolean answer = compute(ctx, m, key.x(), key.z());  // no answer in time: work it out here, as 1.20.0 did
        ctx.cache.put(key, answer);
        return answer;
    }

    /** generates(m, chunk) from its three parts, cheapest first; fits() is the trial placement. */
    private static boolean compute(Ctx ctx, Member m, int x, int z) {
        return m.placement().baseAccepts(ctx.state, x, z)
                && !blocked(ctx, m, x, z, true)
                && fits(ctx, m, x, z)
                && !blocked(ctx, m, x, z, false);
    }

    private static boolean fits(Ctx ctx, Member m, int x, int z) {
        ChunkPos pos = new ChunkPos(x, z);
        for (Structure s : m.structures()) {
            var context = new Structure.GenerationContext(ctx.registries, ctx.generator, ctx.biomes, ctx.randomState,
                    ctx.templates, ctx.seed, pos, ctx.level, s.m_226559_()::m_203333_);
            if (s.m_262864_(context).isPresent()) return true;
        }
        return false;
    }
}
