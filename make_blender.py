"""Generate assembled and exploded views from the actual FreeCAD mesh exports."""
import bpy, math, sys
from pathlib import Path
from mathutils import Vector
p=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
a=bpy.context.scene
a.name='01 | Assembled • AeroBox 200'
def material(name,rgb,metal,rough):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    nd=m.node_tree.nodes.get('Principled BSDF');nd.inputs['Base Color'].default_value=(*rgb,1);nd.inputs['Metallic'].default_value=metal;nd.inputs['Roughness'].default_value=rough
    return m
palette=[material('01 | Graphite aluminium, satin',(.099,.136,.161),.76,.31),
material('02 | Petrol-blue anodised aluminium',(.034,.136,.21),.73,.26),
material('03 | Dark silicone concept',(.035,.045,.045),.04,.61),
material('04 | Vermilion cartridge frame',(.61,.115,.041),.08,.32),
material('05 | Amber pleated fibre',(.73,.51,.22),0,.68),
material('06 | Satin steel hardware',(.54,.57,.60),.87,.29),
material('07 | Brass insert reference',(.55,.28,.078),.83,.33)]
parts=[]
for f in sorted((p/'models').glob('*.stl')):
    bpy.ops.wm.stl_import(filepath=str(f))
    o=bpy.context.object;o.name=f.stem
    o.data.materials.append(palette[int(f.name[:2])-1])
    for face in o.data.polygons:face.use_smooth=True
    mod=o.modifiers.new('Preserve hard machined breaks','EDGE_SPLIT');mod.split_angle=math.radians(26)
    parts.append(o)
assert len(parts)==13, len(parts)
b=bpy.data.scenes.new('02 | Exploded • AeroBox 200')
for o in parts:
    cl=o.copy();cl.data=o.data;b.collection.objects.link(cl)
    level=int(cl.name[:2]); cl.location.z={1:0,2:116,3:28,4:58,5:58,6:179,7:0}[level]
    if level==7:
        x=sum(v.co.x for v in cl.data.vertices)/len(cl.data.vertices)
        cl.location.x=19 if x>0 else -19
        cl.location.z=13
def point(obj,xyz):obj.rotation_euler=(Vector(xyz)-obj.location).to_track_quat('-Z','Y').to_euler()
def studio(scene,expl):
    bpy.context.window.scene=scene
    scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=.001;scene.unit_settings.length_unit='MILLIMETERS'
    scene.world=bpy.data.worlds.new('Studio | '+scene.name);scene.world.use_nodes=True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.24,.32,.43,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.32
    scene.view_settings.view_transform='AgX'
    bpy.ops.mesh.primitive_plane_add(size=2200,location=(0,0,-.8));floor=bpy.context.object;floor.name='Studio baseline (presentation only)';floor.data.materials.append(material('Studio | charcoal',(.023,.037,.052),.08,.38))
    z=99 if expl else 48
    def light(name,pos,power,color,u,v):
        d=bpy.data.lights.new(name,'AREA');d.shape='RECTANGLE';d.energy=power;d.color=color;d.size=u;d.size_y=v
        l=bpy.data.objects.new(name,d);scene.collection.objects.link(l);l.location=pos;point(l,(0,0,z))
    light('Large front silk',(-180,-310,400),2150000,(.88,.94,1),410,290)
    light('Warm rim',(180,260,400),3200000,(1,.82,.62),310,110)
    light('Cyan strip',(-260,185,160),1950000,(.63,.83,1),250,95)
    light('Soft right',(380,-120,160),970000,(.84,.91,1),195,220)
    d=bpy.data.cameras.new('Portfolio camera');c=bpy.data.objects.new('Portfolio camera',d);scene.collection.objects.link(c);scene.camera=c
    c.location=(424,-522,365 if expl else 343); point(c,(0,0,z+8 if expl else z))
    d.type='ORTHO';d.ortho_scale=430 if expl else 366;d.clip_end=3500
    scene.render.engine='CYCLES';scene.cycles.samples=30;scene.cycles.use_denoising=False
    scene.render.resolution_x=1180 if expl else 1320;scene.render.resolution_y=1180 if expl else 930;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=93
    scene.render.filepath='//aerobox-exploded.jpg' if expl else '//aerobox-assembled.jpg'
    return c
ca=studio(a,False);cb=studio(b,True)
bpy.context.window.scene=b
for w in bpy.data.workspaces:
    for sc in w.screens:
        for ar in sc.areas:
            if ar.type=='VIEW_3D':
                sp=ar.spaces.active;sp.clip_start=.1;sp.clip_end=3500
                sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL'
                sp.region_3d.view_distance=560;sp.region_3d.view_location=(0,0,100);sp.region_3d.view_rotation=cb.rotation_euler.to_quaternion()
bpy.ops.wm.save_as_mainfile(filepath=str(p/'AeroBox-200.blend'),compress=True)
for sc in (b,a):
    bpy.context.window.scene=sc;bpy.ops.render.render(write_still=True)
