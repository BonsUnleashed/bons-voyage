"""Convert the shared source and game resources for the 1.21.1 NeoForge build."""
from pathlib import Path
import re, json, zipfile, shutil, subprocess, hashlib, sys, os
P=Path(__file__).absolute().parent.parent
NAMES=json.loads((P/'port/names.json').read_text())
def convert(s):
    s=s.replace('var bus = FMLJavaModLoadingContext.get().getModEventBus();','')
    s=re.sub(r'[mf]_\d+_',lambda m:NAMES[m[0]],s)
    for a,b in [
        ('net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext','net.neoforged.bus.api.IEventBus'),
        ('net.minecraftforge.fml.ModLoadingContext','net.neoforged.fml.ModContainer'),
        ('net.minecraftforge.fml.common.Mod;', 'net.neoforged.fml.common.Mod;\nimport net.neoforged.fml.common.EventBusSubscriber;'),
        ('net.minecraftforge.fml.', 'net.neoforged.fml.'),
        ('net.minecraftforge.eventbus.api','net.neoforged.bus.api'),
        ('net.minecraftforge.', 'net.neoforged.neoforge.'),
        ('Mod.EventBusSubscriber','EventBusSubscriber'),('Bus.FORGE','Bus.GAME'),
        ('ForgeConfigSpec','ModConfigSpec'),('ModLoadingContext.get().','container.'),
        ('static void register()','static void register(ModContainer container, IEventBus bus)'),
        ('var bus = FMLJavaModLoadingContext.get().getModEventBus();',''),
        ('public WaystoneRuinsNames()', 'public WaystoneRuinsNames(net.neoforged.fml.ModContainer container, net.neoforged.bus.api.IEventBus bus)'),
        ('VoyageConfig.register();','VoyageConfig.register(container,bus);'),
        ('new ResourceLocation(', 'ResourceLocation.fromNamespaceAndPath('),
        ('waystones.api.GenerateWaystoneNameEvent','waystones.api.event.GenerateWaystoneNameEvent'),
        ('waystones.api.WaystoneTeleportEvent','waystones.api.event.WaystoneTeleportEvent'),
        ('MapDecoration.Type.RED_X','net.minecraft.world.level.saveddata.maps.MapDecorationTypes.RED_X'),
        ('result.setHoverName(', 'result.set(net.minecraft.core.component.DataComponents.CUSTOM_NAME,'),
        ('stack.getTag()!=null && "chart".equals(stack.getTag().getString("Voyage"))', '"chart".equals(stack.getOrDefault(net.minecraft.core.component.DataComponents.CUSTOM_DATA,net.minecraft.world.item.component.CustomData.EMPTY).copyTag().getString("Voyage"))'),
        ('Codec<NetherFloor> CODEC','com.mojang.serialization.MapCodec<NetherFloor> CODEC'),
        ('NetherFloor::new)).codec();','NetherFloor::new));'),
        ('Optional.empty(), REACH);','Optional.empty(), REACH, net.minecraft.world.level.levelgen.structure.pools.alias.PoolAliasLookup.EMPTY,\n                net.minecraft.world.level.levelgen.structure.pools.DimensionPadding.ZERO, net.minecraft.world.level.levelgen.structure.templatesystem.LiquidSettings.APPLY_WATERLOGGING);'),
        ('net.minecraft.world.level.chunk.ChunkStatus','net.minecraft.world.level.chunk.status.ChunkStatus'),
        ('.get(left, TimeUnit.NANOSECONDS).left().orElse(null)','.get(left, TimeUnit.NANOSECONDS).orElse(null)'),
        ('IWaystone','Waystone'),('event.setName(pick(e.getValue()));','event.setName(net.minecraft.network.chat.Component.literal(pick(e.getValue())));'),
        ('Codec<ClaimedSpread> CODEC','com.mojang.serialization.MapCodec<ClaimedSpread> CODEC'),
        ('DataResult::success)\n            .codec();','DataResult::success);'),
        ('Codec<WaystoneChestProcessor> CODEC = Codec.unit','com.mojang.serialization.MapCodec<WaystoneChestProcessor> CODEC = com.mojang.serialization.MapCodec.unit'),
        ('net.neoforged.neoforge.event.level.ExplosionEvent','net.neoforged.neoforge.event.level.ExplosionEvent'),
        ('defaults,\n','defaults,\n'),
        ('SRG name (production mappings, Forge 1.20.1)','official name (NeoForge 1.21.1)')]:
        s=s.replace(a,b)
    return re.sub(r', bus = EventBusSubscriber.Bus.(GAME|MOD)', '',s)
def metadata(s):
    for a,b in [('loaderVersion="[47,)"','loaderVersion="[4,)"'),('mandatory=true','type="required"'),('modId="forge"','modId="neoforge"'),('[47.4.16,)','[21.1.252,)'),('[1.20.1]','[1.21.1]'),('[14.1.21,)','[21.1.48,)'),('[7.3.44,)','[21.0.68,)'),('version="1.21.0"','version="1.21.0+mc1.21.1"')]:
        s=s.replace(a,b)
    return s

def convert_json(v):
    if isinstance(v,list):return [convert_json(e) for e in v]
    if not isinstance(v,dict):return v
    v={k:convert_json(e) for k,e in v.items()}
    if v.get('condition')=='minecraft:entity_properties' and list(v['predicate'].get('location',()))==['structures']:
        # the game's own check cannot see a ruin that Lithostitched has wrapped: port/extra/.../InRuin.java
        assert list(v['predicate'])==['location'] and v['entity']=='this',v
        return {'condition':'waystone_ruins:in_ruin','ruin':v['predicate']['location']['structures']}
    if v.get('condition')=='minecraft:location_check' and 'structures' in v['predicate']:
        return {'condition':'minecraft:all_of','terms':[{'condition':'waystone_ruins:in_ruin','ruin':v['predicate'].pop('structures')},v]}
    if v.get('trigger')=='minecraft:item_used_on_block':v['trigger']='minecraft:any_block_use'    # 1.21.1 no longer counts a plain click as an item use
    if v.get('type')=='player' and 'advancements' in v:v['type']='minecraft:player'
    if v.get('type')=='minecraft:loot_table' and 'name' in v:v['value']=v.pop('name')
    if 'icon' in v and 'item' in v['icon']:v['icon']['id']=v['icon'].pop('item')
    if 'structure' in v and isinstance(v['structure'],str) and ('weight' not in v and 'type' not in v):
        v['structures']=v.pop('structure')
    if v.get('function')=='minecraft:enchant_randomly' and 'enchantments' in v:v['options']=v.pop('enchantments')
    if v.get('function')=='minecraft:enchant_with_levels':
        if not v.pop('treasure',False):v['options']='#minecraft:in_enchanting_table'
    if v.get('function')=='minecraft:set_nbt':
        tag=v['tag']
        if tag.startswith('{title:'):
            book=json.loads(re.sub(r'([,{])(title|author|pages):',r'\1"\2":',tag))
            return {'function':'minecraft:set_components','components':{'minecraft:written_book_content':book}}
        if tag.startswith('{Voyage:'):return {'function':'minecraft:set_custom_data','tag':tag}
        raise ValueError(tag)
    if v.get('function')=='minecraft:set_lore':v['mode']='replace_all'
    if 'items' in v and 'nbt' in v:v['predicates']={'minecraft:custom_data':v.pop('nbt')}
    return v
def entries(z):
    result={}
    for n in z.namelist():
        if not (n.startswith('data/') or n in ('LICENSE','NOTICE.md','pack.mcmeta','pack.png')):continue
        blob=z.read(n)
        if n=='pack.mcmeta':
            blob=json.dumps({'pack':{'description':'Bons Voyage','pack_format':48}}).encode()
        elif n.endswith('.json'):
            v=json.loads(blob)
            if '/advancements/' in n or '/loot_tables/' in n:
                v=convert_json(v)
                assert '"structures":' not in json.dumps(v),n
            if '/lithostitched/worldgen_modifier/' in n and 'structure' in v:
                v['structures']=v.pop('structure')
            if '/tags/worldgen/biome/' in n:
                for t in v['values']:
                    if isinstance(t,dict) and t['id'].startswith('#forge:'):
                        t['id']=t['id'].replace('#forge:','#c:')
            blob=json.dumps(v,ensure_ascii=False,indent=2).encode()
        for a,b in [('structures','structure'),('advancements','advancement'),('loot_tables','loot_table'),('functions','function'),('recipes','recipe')]:
            n=n.replace('/'+a+'/','/'+b+'/')
        result[n]=blob
    return result

def build(src,forge,libs,binpath,out):
    dst=out/'neo'
    files=[]
    for f in (src/'src/main/java').rglob('*.java'):
        t=dst/'src'/f.relative_to(src/'src/main/java'); t.parent.mkdir(exist_ok=True,parents=True)
        s=convert(f.read_text(encoding='utf8'))
        t.write_text(s,encoding='utf8')
        files.append(str(t))
    for f in (P/'port/extra').rglob('*.java'):
        t=dst/'src'/f.relative_to(P/'port/extra'); t.parent.mkdir(exist_ok=True,parents=True)
        assert not t.exists(),t
        shutil.copyfile(f,t)
        files.append(str(t))
    mods=metadata((src/'mods.toml').read_text(encoding='utf8'))
    jars=sorted(libs.rglob('*.jar'),key=lambda p:(0 if p.name.endswith('-server.jar') else 1 if p.name.endswith('-universal.jar') else 2,str(p)))
    assert len(jars)>60, libs
    dependencies=[]
    for d in json.loads((P/'deps/lock.json').read_text()):
        f=P/'deps'/d['filename']
        assert hashlib.sha1(f.read_bytes()).hexdigest()==d['hashes']['sha1']
        dependencies.append(f)
    classes=dst/'classes';classes.mkdir(exist_ok=True)
    arg=['-proc:none','-encoding','UTF-8','--release','21','-classpath',os.pathsep.join(map(str,jars+dependencies)),'-d',str(classes),*files]
    argfile=dst/'javac.args'
    argfile.write_text('\n'.join('"'+s.replace('\\','/')+'"' for s in arg),encoding='utf-8')
    run=subprocess.run([str(binpath/'javac.exe'),'@'+str(argfile)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    (out/'neojavac.log').write_bytes(run.stdout)
    print(run.stdout.decode('utf8','replace')[:5400],flush=True)
    run.check_returncode()
    with zipfile.ZipFile(forge) as z: allfiles=entries(z)
    allfiles['META-INF/neoforge.mods.toml']=mods.encode()
    for f in classes.rglob('*.class'):allfiles[f.relative_to(classes).as_posix()]=f.read_bytes()
    target=out/'waystone_ruins-neoforge-1.21.0+mc1.21.1.jar'
    with zipfile.ZipFile(target,'w') as z:
        for n,b in sorted(allfiles.items()):z.writestr(zipfile.ZipInfo(n,(2026,12,19,0,0,0)),b,zipfile.ZIP_DEFLATED)
    print('NEO',hashlib.sha256(target.read_bytes()).hexdigest(),flush=True)
    return target,dependencies
