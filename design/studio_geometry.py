"""Geometry, materials and lighting shared by the portfolio renders."""
import math
import bpy
from mathutils import Vector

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
ink = mat('Carbon ink', (.009,.012,.014), 0, .54)
pale = mat('Porcelain housing', (.78,.79,.74), .22, .36)
floor_mat = mat('Studio floor', (.33,.37,.38), 0, .84)
gold = mat('Signal lamp', (1,.45,.04), .2)
green = mat('Confirmation lamp', (.04,.46,.24), .24)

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
    bpy.context.scene.collection.objects.link(obj)
    return obj

bold = bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
def lettering(words,pos,size,material,rotation=(0,0,0)):
    bpy.ops.object.text_add(location=pos, rotation=rotation)
    obj=bpy.context.object
    obj.data.body=words
    obj.data.font=bold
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
