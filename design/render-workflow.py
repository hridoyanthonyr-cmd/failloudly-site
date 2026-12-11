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
scene.cycles.samples = 18
scene.cycles.max_bounces = 4
scene.cycles.diffuse_bounces = 2
scene.cycles.use_denoising = False
scene.world.color = (.55, .55, .55)
scene.render.resolution_x = 1440
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.frame_start, scene.frame_end = 1, 84
scene.view_settings.view_transform = 'AgX'

sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio_geometry import (
    area, block, cylinder, group, lettering, set_position,
    red, dark, rubber, steel, paper, ink, pale, floor_mat, green
)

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
lettering('DOCS',(-.58,-1.382,2.56),.132,paper,(math.pi/2,0,0))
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
             block('Record stripe',(-.643,0,.032),(.068,1.51,.012),accent,.008),
             block('Color tab',(-.38,.54,.035),(.34,.155,.014),accent,.018),
             lettering(title,(-.55,.13,.039),.24,ink),
             lettering(sub,(-.55,-.09,.039),.103,ink)]
    for i,w in enumerate([.91,.73,.81]):
        objects.append(block('Form line',(-.55+w/2,-.26-i*.16,.033),(w,.029,.008),steel,.003))
    for obj in objects: obj.parent=sheet
    return sheet

intake=record('Client intake record','INTAKE','CLIENT RECORD',red)
set_position(intake,[(1,(-3.30,0,1.00)),(9,(-3.30,0,1.00)),(29,(-.35,0,1.00)),(41,(-.35,0,1.00)),(58,(2.75,0,1.09)),(60,(2.75,0,1.09))])
# The press releases a contract. A signature appears when the client signs.
contract=record('Prepared contract','CONTRACT','GOOGLE DOCS', red)
contract.parent=intake
def visible_from(obj,frame):
    obj.scale=(.001,.001,.001)
    obj.keyframe_insert(data_path='scale',frame=frame-1)
    obj.scale=(1,1,1)
    obj.keyframe_insert(data_path='scale',frame=frame)
contract.location.z=.077
visible_from(contract,39)
signature=group('Client signature')
signature.parent=contract
signature.location=(-.26,-.48,.055)
curve=bpy.data.curves.new('Signature stroke','CURVE')
curve.dimensions='3D'
curve.bevel_depth=.016
curve.bevel_resolution=3
points=[(-.18,-.03),(-.08,.12),(.02,.17),(-.09,-.07),(.06,.027),(.11,-.04),(.22,.038),(.25,-.016),(.43,.025)]
stroke=curve.splines.new('BEZIER')
stroke.bezier_points.add(len(points)-1)
for node, xy in zip(stroke.bezier_points, points):
    node.co=(*xy,0)
    node.handle_left_type=node.handle_right_type='AUTO'
signed=bpy.data.objects.new('Signed',curve)
scene.collection.objects.link(signed)
signed.data.materials.append(ink)
signed.parent=signature
visible_from(signature,48)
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
cam.data.lens=45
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
