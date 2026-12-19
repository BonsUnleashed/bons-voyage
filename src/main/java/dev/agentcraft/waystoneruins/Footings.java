package dev.agentcraft.waystoneruins;

import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructurePlaceSettings;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate.StructureBlockInfo;

/** Only work inside the current placement clip, after gravity. Never issue world writes. */
public final class Footings {
    private static final Set<Block> BASE = Set.of(Blocks.f_50222_,Blocks.f_50652_,
        Blocks.f_50079_,Blocks.f_50223_,Blocks.f_50069_,Blocks.f_50334_,
        Blocks.f_50062_,Blocks.f_50394_,Blocks.f_50064_,Blocks.f_50396_,
        Blocks.f_220844_,Blocks.f_220843_,Blocks.f_50493_,Blocks.f_50352_,Blocks.f_152589_,
        Blocks.f_50259_,Blocks.f_50443_,Blocks.f_50730_,Blocks.f_50735_);
    private static boolean reserved(BlockState old) {
        Block b=old.m_60734_();
        return old.m_155947_() || b==Blocks.f_50752_ || b==Blocks.f_50142_ ||
            b==Blocks.f_50257_ || b==Blocks.f_50258_ || b==Blocks.f_50375_;
    }

    public static List<StructureBlockInfo> fit(ServerLevelAccessor l,List<StructureBlockInfo> raw,
            List<StructureBlockInfo> placed,StructurePlaceSettings settings) {
        var clip=settings.m_74409_();
        if (clip==null) return placed;
        // A previous processor can change list lengths. Only extend a proven bottom layer.
        boolean paired=raw.size()==placed.size();
        List<StructureBlockInfo> kept=null;
        for (int i=0;i<placed.size();i++) {
            var cell=placed.get(i);
            var p=cell.f_74675_();
            if (!clip.m_71051_(p)) {
                if (kept!=null) kept.add(cell);
                continue;
            }
            var old=l.m_8055_(p);
            if (reserved(old)) {
                if (kept==null) kept=new ArrayList<>(placed.subList(0,i));
                continue;
            }
            if (kept!=null) kept.add(cell);
            if (!paired || raw.get(i).f_74675_().m_123342_()!=0 || !BASE.contains(cell.f_74676_().m_60734_())
                    || !old.m_60819_().m_76178_()) continue;
            // Do not bridge ravines, fill water, or extend through another structure.
            for (int depth=1;depth<=4;depth++) {
                BlockPos end=p.m_7918_(0,-depth,0);
                if (!clip.m_71051_(end)) break;
                var floor=l.m_8055_(end);
                if (floor.m_60795_()) continue;
                if (depth>1 && !reserved(floor) && floor.m_60819_().m_76178_()
                        && floor.m_60783_(l,end,Direction.UP) &&
                        (floor.m_60734_()==Blocks.f_50069_ || floor.m_60734_()==Blocks.f_50334_ ||
                         floor.m_60734_()==Blocks.f_50493_ || floor.m_60734_()==Blocks.f_50440_ ||
                         floor.m_60734_()==Blocks.f_152550_ || floor.m_60734_()==Blocks.f_50062_ ||
                         floor.m_60734_()==Blocks.f_50134_ || floor.m_60734_()==Blocks.f_50259_)) {
                    if (kept==null) kept=new ArrayList<>(placed.subList(0,i+1));
                    for (int j=1;j<depth;j++)
                        kept.add(new StructureBlockInfo(p.m_7918_(0,-j,0),cell.f_74676_(),null));
                }
                break;
            }
        }
        return kept==null ? placed : kept;
    }
}
