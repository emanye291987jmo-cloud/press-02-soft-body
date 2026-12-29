"""Twin membrane indentation rig. All dimensions in Blender units."""
import bpy, math
from mathutils import Vector
N=20
half=1.24
rad=.47
span=1.61
end=96
keys=[(1,1.06),(6,1.06),(33,-.20),(42,-.20),(59,1.06),(end,1.06)]
def mechanics(tag,x,rest):
    mesh=bpy.data.meshes.new(tag+' warp & weft')
    verts=[(half*(2*i/N-1),half*(2*j/N-1),0.) for j in range(N+1) for i in range(N+1)]
    faces=[(p,p+1,p+N+2,p+N+1) for j in range(N) for i in range(N) for p in [i+j*(N+1)]]
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    mat=bpy.data.objects.new(tag+' / Diaphragm',mesh)
    bpy.context.scene.collection.objects.link(mat)
    mat.location.x=x
    pins=mat.vertex_groups.new(name='Rim support')
    pins.add([i for i,(u,v,w) in enumerate(verts) if max(abs(u),abs(v))>half-.001],1.0,'REPLACE')
    bpy.context.view_layer.objects.active=mat
    bpy.context.view_layer.update()
    sb=mat.modifiers.new('01   /   Elastic lattice','SOFT_BODY')
    sb.point_cache.frame_start=1
    sb.point_cache.frame_end=end
    s=sb.settings
    s.use_goal=True
    s.vertex_group_goal=pins.name
    s.goal_default=1
    s.goal_min=0
    s.goal_max=1
    s.mass=.55
    s.friction=.6
    s.use_edges=s.use_stiff_quads=True
    s.shear=.55
    s.pull=.80
    s.push=.70
    s.damping=.5
    s.spring_length=rest
    s.step_min=6
    s.step_max=28
    s.error_threshold=.05
    print(tag,s.vertex_group_goal,s.use_goal,mat.vertex_groups[0].weight(0),s.goal_max,flush=True)
    s.use_edge_collision=False
    s.effector_weights.gravity=0.04
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=rad,location=(x,0,0))
    ball=bpy.context.object
    ball.name=tag+' / Probe'
    for f,h in keys:
        ball.location.z=h
        ball.keyframe_insert(data_path='location',index=2,frame=f)
    ball.modifiers.new('Contact surface','COLLISION')
    ball.collision.thickness_outer=.066
    ball.collision.thickness_inner=.18
    ball.collision.damping=.25
    for ob in (mat,ball):
        for p in ob.data.polygons: p.use_smooth=True
    return mat,ball
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    sc=bpy.context.scene
    sc.frame_end=end
    sc.render.fps=24
    return sc
if __name__=='__main__':
    sc=reset()
    rigs=[mechanics('A',-span,100),mechanics('B',span,90)]
    for f in range(1,end+1):
        sc.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        if f%4==1 or f==end:
            a=[]
            for m,b in rigs:
                v=m.evaluated_get(dg).data.vertices
                h=[p.co.z for p in v]
                gap=min((p.co-Vector((0,0,b.location.z))).length for p in v)-rad
                a.append([round(i,4) for i in [b.location.z,h[len(v)//2],min(h),max(h),gap,h[0]]])
            print(f,a,flush=True)
