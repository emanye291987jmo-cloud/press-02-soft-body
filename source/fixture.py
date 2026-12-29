"""Parametric display hardware. All geometry, labels and materials are local."""
import bpy,math
from mathutils import Vector
from mechanics import *
from math import pi,cos,sin
def put(obj,col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj

def group(name):
    c=bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c

def paint(name,h,metal=0,r=.36):
    m=bpy.data.materials.new(name)
    c=[(int(h[i:i+2],16)/255)**2.2 for i in (0,2,4)]+[1.]
    m.diffuse_color=c
    m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=c
    b.inputs['Metallic'].default_value=metal
    b.inputs['Roughness'].default_value=r
    return m

def finish(o,name,m,bev=.02):
    o.name=name
    o.data.materials.append(m)
    if bev:
        b=o.modifiers.new('Edge radius','BEVEL')
        b.width=bev
        b.segments=3
        o.modifiers.new('Face normals','WEIGHTED_NORMAL')
    put(o,shelf)
    return o

def block(name,p,d,m,b=.02):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p)
    o=bpy.context.object
    for v in o.data.vertices:
        v.co.x*=d[0]
        v.co.y*=d[1]
        v.co.z*=d[2]
    return finish(o,name,m,b)

def drum(name,p,r,h,m,b=.012):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=h,location=p)
    o=bpy.context.object
    for poly in o.data.polygons:
        poly.use_smooth=len(poly.vertices)==4
    return finish(o,name,m,b)

def ink(text,p,size,m,front=False):
    data=bpy.data.curves.new('Marking','FONT')
    data.body=text
    data.size=size
    data.space_character=1.1
    data.align_x='CENTER'
    data.align_y='CENTER'
    data.extrude=.001
    data.resolution_u=6
    o=bpy.data.objects.new(text,data)
    shelf.objects.link(o)
    data.materials.append(m)
    o.location=p
    if front: o.rotation_euler.x=pi/2
    return o

def optics(scene):
    global shelf
    shelf=group('05   /   Stage')
    block('Infinity',(0,0,-1.84),(200,200,.12),ground,0)
    def aim(ob,at):
        ob.rotation_euler=(Vector(at)-ob.location).to_track_quat('-Z','Y').to_euler()
    def camera(name,eye,at,scale):
        data=bpy.data.cameras.new(name)
        data.type='ORTHO'
        data.ortho_scale=scale
        o=bpy.data.objects.new(name,data)
        shelf.objects.link(o)
        o.location=eye
        aim(o,at)
        return o
    scene.camera=camera('Compare',(3.2,-15,6.7),(0,0,.39),9.5)
    camera('Profile',(0,-14,.40),(0,0,.62),8.85)
    camera('Detail',(-4.8,-6.7,4.45),(-span,0,-.03),4.48)
    def lamp(name,p,watts,w,color):
        data=bpy.data.lights.new(name,'AREA')
        data.energy=watts
        data.shape='DISK'
        data.size=w
        data.color=color
        ob=bpy.data.objects.new(name,data)
        shelf.objects.link(ob)
        ob.location=p
        aim(ob,(0,0,0))
    scene.world=bpy.data.worlds.new('Softbox')
    scene.world.color=(.27,.32,.39)
    lamp('Key',(-4,-5,7),1050,5,(1,.95,.88))
    lamp('Rim',(2,4,5),1250,4,(.77,.88,1))
    lamp('Fill',(5,-3,3),460,4,(1,.93,.82))
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=5
    scene.cycles.max_bounces=3
    scene.cycles.use_denoising=True
    scene.render.resolution_x=1280
    scene.render.resolution_y=800
    scene.render.resolution_percentage=100
    scene.render.fps=24
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.filepath='//render/press_'
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                s=area.spaces.active
                s.overlay.show_overlays=False
                s.shading.color_type='MATERIAL'
                s.shading.show_cavity=True
                s.shading.cavity_type='BOTH'
                s.region_3d.view_perspective='CAMERA'
                s.region_3d.view_camera_zoom=12

def build(scene,rigs):
    global shelf,ground
    blue=paint('Midnight enamel','152F42',.22)
    edge=paint('Ocean trim','34576D',.35,.29)
    pearl=paint('Ceramic','E9E7D9',.12)
    steel=paint('Brushed alloy','A3B9C6',.78,.26)
    black=paint('Graphite','0D1C2A',.3)
    brass=paint('Brass','E7A254',.54)
    white=paint('Legends','F9F2D9')
    ground=paint('Backdrop','82989F')
    orange=paint('A / Vermilion','FF542C',.20,.24)
    lime=paint('B / Turquoise','10BDAE',.15,.22)
    silk=paint('Ice weave','9BC8D3')
    check=paint('Warp','7AADB9')
    stripe=paint('Crosshair','275877')
    shelf=group('04   /   Plinth')
    block('Footing',(0,0,-1.51),(6.87,3.64,.39),blue,.115)
    block('Parting line',(0,0,-1.33),(6.81,3.55,.052),brass,.025)
    block('Upper shell',(0,0,-1.26),(6.86,3.60,.145),pearl,.063)
    for x in (-2.94,2.94):
        for y in (-1.26,1.26): drum('Foot',(x,y,-1.718),.235,.124,black)
    ink('P R E S S    /    02',(0,-1.822,-1.51),.18,white,True)
    for x in (-2.60,2.60):
        for j in range(7): block('Grille',(x+(j-3)*.105,-1.822,-1.51),(.049,.009,.13),black,.004)
    deck=group('03   /   Frame')
    mats=group('01   /   Elastic sheets')
    probes=group('02   /   Indenters')
    for (mem,ball),x,col,tag,label in zip(rigs,(-span,span),(orange,lime),'AB',('100 %','90 %')):
        put(mem,mats)
        put(ball,probes)
        ball.data.materials.append(col)
        gauge=ball.modifiers.new('Visible skin inside contact margin','DISPLACE')
        gauge.mid_level=0
        gauge.strength=-.036
        smooth=ball.modifiers.new('Polish','SUBSURF')
        smooth.levels=smooth.render_levels=1
        for m in (silk,check,stripe,white): mem.data.materials.append(m)
        for p in mem.data.polygons:
            i,j=p.index%N,p.index//N
            dist=(i+.5-N/2)**2+(j+.5-N/2)**2
            p.material_index=2 if (19<dist<23 or min(i,j,N-1-i,N-1-j)==0) else (3 if (i in [9,10] or j in [9,10]) else ((i//2+j//2)%2))
        sub=mem.modifiers.new('02   /   Smooth weave','SUBSURF')
        sub.levels=sub.render_levels=2
        s=mem.modifiers.new('03   /   Membrane gauge','SOLIDIFY')
        s.thickness=.026
        s.offset=-1
        shelf=probes
        for z,r,h,m in [(.433,.167,.083,brass),(.535,.142,.128,black),(.607,.142,.036,col),(1.32,.085,1.4,steel)]:
            a=drum('Moving collet',(0,0,z),r,h,m,.008)
            a.parent=ball
        shelf=deck
        block('Catch tray',(x,0,-1.164),(2.94,2.98,.102),edge,.05)
        block('Recess',(x,0,-1.108),(2.55,2.58,.032),blue,.013)
        for side in (-1,1):
            xx=x+side*1.31
            for y in (-1.31,1.31):
                for z,r,h,m in [(-1.033,.122,.17,black),(-.97,.124,.05,col),(-.555,.061,.9,steel),(-.118,.101,.18,blue),(.064,.049,.032,brass)]:
                    drum('Standoff',(xx,y,z),r,h,m,.008)
            block('Rim X',(xx,0,-.018),(.16,2.48,.128),blue,.023)
            block('Rim Y',(x,side*1.31,-.018),(2.78,.16,.128),blue,.024)
            block('Edge guide',(xx,0,.048),(.037,2.34,.009),col,.003)
        for j in range(-10,11):
            block('Gauge',(x+j*.107,-1.31,.048),(.011,.087 if j%5==0 else .041,.006),white,.001)
        block('Riser',(x,1.54,.402),(.38,.20,3.16),blue,.046)
        block('Beam',(x,.636,1.938),(.43,2.034,.23),pearl,.064)
        block('Spine',(x,1.432,.93),(.17,.019,1.33),edge,.008)
        for z,r,h,m in [(1.96,.299,.41,blue),(1.753,.25,.068,col),(2.17,.225,.08,brass),(2.375,.184,.39,edge),(2.81,.215,.542,blue),(3.12,.163,.092,col)]:
            drum('Cylinder housing',(x,0,z),r,h,m)
        for j in range(5):
            drum('Cooling ring',(x,0,2.272+j*.058),.209,.024,steel,.004)
        block('ID plate',(x,-1.595,-1.177),(1.97,.291,.04),blue,.018)
        block('Unit colour',(x-.823,-1.595,-1.151),(.2,.195,.016),col,.008)
        ink(tag+'    /    REST    '+label,(x+.111,-1.595,-1.154),.136,white)
        ink(tag+'     '+label,(x,-1.392,-.018),.095,white,True)
    optics(scene)
    for frame,name in [(1,'Rest'),(18,'Approach'),(33,'Stroke'),(42,'Hold'),(59,'Release'),(96,'Return')]:
        scene.timeline_markers.new(name,frame=frame)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=rigs[0][0]
    rigs[0][0].select_set(True)
