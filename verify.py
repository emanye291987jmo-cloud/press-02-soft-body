"""Read-only Blender comparison, run with -- model.blend output.json"""
from pathlib import Path
import bpy,sys,json,math
from mathutils.bvhtree import BVHTree
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
file,out=map(lambda name:Path(name).resolve(),args)
assert file.suffix=='.blend' and out.suffix=='.json'
bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
scene=bpy.context.scene
objects=bpy.data.objects
assert (scene.frame_start,scene.frame_end,scene.render.fps)==(1,96,24)
assert not bpy.data.libraries and not [a for a in bpy.data.images if a.filepath]
assert len([o for o in scene.objects if o.type=='CAMERA'])==3
rigs=[]
for tag,rest in zip('AB',[100,90]):
    m,b=objects[tag+' / Diaphragm'],objects[tag+' / Probe']
    assert [a.type for a in m.modifiers]==['SOFT_BODY','SUBSURF','SOLIDIFY']
    assert [a.type for a in b.modifiers]==['COLLISION','DISPLACE','SUBSURF']
    sb=m.modifiers[0]
    assert sb.point_cache.is_baked and not sb.point_cache.use_disk_cache
    assert len(m.data.vertices)==441 and len(m.data.polygons)==400
    assert not m.animation_data and not m.data.shape_keys
    assert b.animation_data.action and b.collision.use
    assert sb.settings.spring_length==rest
    assert sb.settings.vertex_group_goal=='Rim support'
    rigs.append((m,b))
dg=bpy.context.evaluated_depsgraph_get()
rows=[]
for f in range(1,97):
    scene.frame_set(f)
    row={'frame':f}
    for m,b in rigs:
        sheet=m.evaluated_get(dg)
        probe=b.evaluated_get(dg)
        pos=sheet.matrix_world.inverted() @ probe.matrix_world.translation
        radius=max(v.co.length for v in probe.data.vertices)
        surface=BVHTree.FromObject(m,dg)
        gap=surface.find_nearest(pos)[3]-radius
        row[m.name[0]]={'visible_gap':round(gap,6),'z_probe':round(pos.z,6)}
    rows.append(row)
for m,b in rigs:
    for post in list(m.modifiers)[1:]: post.show_viewport=False
    pin=[v.index for v in m.data.vertices if v.groups]
    assert len(pin)==80
    for row in rows:
        scene.frame_set(row['frame'])
        v=m.evaluated_get(dg).data.vertices
        assert len(v)==441
        r=row[m.name[0]]
        r['center']=round(v[220].co.z,6)
        r['pin_error']=round(max((v[i].co-m.data.vertices[i].co).length for i in pin),7)
        assert all(math.isfinite(p.co.z) and abs(p.co.z)<1 for p in v)
for tag in 'AB':
    g=[v[tag]['visible_gap'] for v in rows]
    p=[v[tag]['pin_error'] for v in rows]
    print(tag,'minimum clearance',min(g),'worst rim',max(p),flush=True)
for i in (1,17,33,37,42,53,57,73,96): print(rows[i-1],flush=True)
out.write_text(json.dumps(rows,indent=2),encoding='utf8')
for tag in 'AB':
    assert max(v[tag]['pin_error'] for v in rows)<.00005
    assert min(v[tag]['visible_gap'] for v in rows)>0
    assert max(v[tag]['center'] for v in rows[32:42])<-.60
    assert abs(rows[0][tag]['center'])<.0001
assert all(row['A']['z_probe']==row['B']['z_probe'] for row in rows)
assert rows[56]['A']['center']>.09 and rows[56]['B']['center']<-.01
print('PASS: two baked caches, contact, recovery and rim constraints checked for 96 frames.')
