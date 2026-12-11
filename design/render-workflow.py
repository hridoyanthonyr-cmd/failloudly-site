"""Render the scroll sequence with Blender 4.3: blender -b -P design/render-workflow.py -- /tmp/workflow-frames"""
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector

dest = Path(sys.argv[sys.argv.index('--') + 1])
dest.mkdir(parents=True, exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 12
scene.cycles.use_denoising = False
scene.world.color = (.55, .55, .55)
scene.render.resolution_x = 960
scene.render.resolution_y = 600
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.frame_start, scene.frame_end = 1, 84
scene.view_settings.view_transform = 'AgX'

def mat(name, rgb, metal=0, rough=.35):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    return m

red = mat('Vermilion enamel', (.78,.035,.012), .26, .28)
dark = mat('Graphite powder coat', (.036,.044,.048), .48, .29)
rubber = mat('Rubber', (.018,.021,.022), 0, .66)
steel = mat('Satin aluminum', (.62,.65,.66), .86, .26)
paper = mat('Ivory paper', (.97,.95,.85), 0, .77)
ink = mat('Carbon ink', (.026,.032,.035), 0, .54)
pale = mat('Porcelain housing', (.78,.79,.74), .22, .36)
floor_mat = mat('Studio floor', (.70,.69,.65), 0, .84)
gold = mat('Signal lamp', (1,.45,.04), .2)
green = mat('Confirmation lamp', (.3,.85,.46), .24)

def finish(obj, material, name, bevel=0):
    obj.name = name
    obj.data.materials.append(material)
    if bevel:
        edge = obj.modifiers.new('Machined edges','BEVEL')
        edge.width, edge.segments = bevel, 3
        obj.modifiers.new('Flat faces','WEIGHTED_NORMAL')
    return obj

def block(name, pos, size, material, bevel=.04):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
    obj=bpy.context.object
    obj.dimensions=size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(obj,material,name,bevel)

def cylinder(name,pos,radius,length,material,axis='z'):
    rotation={'z':(0,0,0),'x':(0,math.pi/2,0),'y':(math.pi/2,0,0)}[axis]
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=radius,depth=length, location=pos, rotation=rotation)
    return finish(bpy.context.object,material,name,min(.025,radius*.14))

def group(name):
    obj=bpy.data.objects.new(name,None)
    scene.collection.objects.link(obj)
    return obj

def lettering(words,pos,size,material,rotation=(0,0,0)):
    bpy.ops.object.text_add(location=pos, rotation=rotation)
    obj=bpy.context.object
    obj.data.body=words
    obj.data.size=size
    obj.data.extrude=.001
    return finish(obj,material,words)

def set_position(obj, keys):
    for frame,position in keys:
        obj.location = position
        obj.keyframe_insert(data_path='location',frame=frame)

def area(name, pos, power, size, target):
    bpy.ops.object.light_add(type='AREA',location=pos)
    obj=bpy.context.object
    obj.name=name
    obj.data.energy=power
    obj.data.shape='DISK'
    obj.data.size=size
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()

block('Cyclorama',(0,0,-.17),(200,200,.25),floor_mat,0)
# Conveyor chassis, exposed steel rollers, rubber feet and side-panel fasteners.
block('Chassis',(0,0,.50),(8.2,2.38,.47),dark,.13)
for x in [-3.45,3.45]:
    for y in [-.88,.88]:
        cylinder('Foot',(x,y,.17),.20,.35,rubber)
for n in range(32):
    cylinder('Drive roller',(-3.82+n*.246,0,.83),.124,2.13,steel if n%4 else dark,'y')
for y in [-1.12,1.12]:
    block('Side frame',(0,y,.76),(8.27,.14,.36),pale,.06)
    for x in [-3.78,-2.38,-.98,.42,1.82,3.72]:
        cylinder('Hex fastener',(x,y*1.07,.77),.047,.028,dark,'y')
lettering('FAIL LOUDLY   /   AUTOMATION ENGINEERING',(-3.62,-1.207,.697),.118,ink,(math.pi/2,0,0))

# Red gantry with a traveling vacuum head and twin guide shafts.
for y in [-1.19,1.19]:
    block('Gantry foot',(-.35,y,.96),(.66,.38,.16),dark)
    block('Gantry upright',(-.35,y,1.77),(.35,.25,1.65),red,.085)
block('Gantry crossbeam',(-.35,0,2.62),(.56,2.73,.41),red,.11)
lettering('CONTRACT',(-.58,-1.382,2.56),.115,paper,(math.pi/2,0,0))
for y in [-.20,.20]:
    cylinder('Guide post',(-.34,y,2.12),.065,1.12,steel)
head=group('Moving head')
for obj in [block('Head shroud',(0,0,0),(.72,.90,.30),pale,.08),
            block('Gasket',(0,0,-.18),(.65,.78,.09),rubber,.035)]:
    obj.parent=head
set_position(head,[(1,(-.35,0,2.14)),(28,(-.35,0,2.14)),(34,(-.35,0,1.25)),(40,(-.35,0,1.25)),(46,(-.35,0,2.14))])

# Output station with an open, high-contrast document slot.
block('Printer base',(2.74,0,1.06),(1.72,2.17,.23),dark,.08)
for y in [-.94,.94]:
    block('Printer shoulder',(2.74,y,1.42),(1.65,.27,.68),pale,.09)
block('Output cowl',(2.72,0,1.81),(1.73,2.21,.34),pale,.10)
block('Service hatch',(2.74,0,2.001),(1.31,1.76,.055),dark,.07)
for k in range(9):
    block('Vent',(2.39+k*.083,.40,2.038),(.029,.55,.013),steel,.005)
cylinder('Status lamp',(2.35,-.49,2.04),.079,.04,green)
lettering('OUTPUT',(2.38,-.79,2.036),.155,paper)
block('Drop tray',(4.16,0,1.12),(1.48,1.77,.10),dark,.07)

def record(name, title, sub, accent):
    sheet=group(name)
    objects=[block('Paper stock',(0,0,0),(1.39,1.64,.055),paper,.036),
             block('Color tab',(-.47,.53,.031),(.21,.17,.011),accent,.018),
             lettering(title,(-.57,.14,.03),.184,ink),
             lettering(sub,(-.57,-.09,.03),.094,ink)]
    for i,w in enumerate([.91,.73,.81]):
        objects.append(block('Form line',(-.55+w/2,-.26-i*.16,.033),(w,.029,.008),steel,.003))
    for obj in objects: obj.parent=sheet
    return sheet

intake=record('Client intake record','INTAKE','CLIENT RECORD',red)
set_position(intake,[(1,(-3.30,0,1.00)),(9,(-3.30,0,1.00)),(29,(-.35,0,1.00)),(41,(-.35,0,1.00)),(58,(2.75,0,1.09)),(60,(2.75,0,1.09))])
invoice=record('Draft invoice','INVOICE','DRAFT  /  QUICKBOOKS',green)
set_position(invoice,[(1,(2.70,0,.39)),(57,(2.70,0,.39)),(59,(2.70,0,1.19)),(74,(4.10,0,1.22)),(84,(4.10,0,1.22))])
# Hide the intake as it passes fully inside the output housing.
intake.scale=(1,1,1)
intake.keyframe_insert(data_path='scale',frame=56)
intake.scale=(.001,.001,.001)
intake.keyframe_insert(data_path='scale',frame=58)

area('Softbox',(-4,-5,9),1350,7,(0,0,0))
area('Strip reflection',(5,2,7),1100,5,(1,0,1))
area('Front fill',(-3,6,5),700,6,(-1,0,1))
bpy.ops.object.camera_add()
cam=bpy.context.object
scene.camera=cam
cam.data.lens=48
targets=[
    (1,(-7.3,-10.0,7.3),(-.50,0,1.15)),
    (10,(-7.3,-10.0,7.3),(-.50,0,1.15)),
    (30,(-4.6,-7.0,5.1),(-.25,0,1.30)),
    (42,(-2.8,-6.8,4.5),(-.25,0,1.30)),
    (59,(5.6,-7.0,5.3),(2.18,0,1.26)),
    (73,(7.1,-4.7,5.0),(3.4,0,1.3)),
    (84,(4.10,-.66,3.60),(4.1,0,1.25))]
for frame, pos, target in targets:
    cam.location=pos
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.keyframe_insert(data_path='location',frame=frame)
    cam.keyframe_insert(data_path='rotation_euler',frame=frame)
scene.render.filepath=str(dest/'frame-')
if 'poster' in sys.argv:
    scene.frame_set(1)
    scene.render.filepath=str(dest/'poster.png')
    bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
