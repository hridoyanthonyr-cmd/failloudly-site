"""Render a 12-frame mechanical movement for each secondary page family."""
import math
from pathlib import Path
import sys
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio_geometry import (
    area, block, cylinder, group, lettering, set_position, red, dark, rubber,
    steel, paper, ink, pale, floor_mat, gold
)

output=Path(sys.argv[sys.argv.index('--')+1])
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=16
scene.cycles.max_bounces=4
scene.cycles.use_denoising=False
scene.render.resolution_x=900
scene.render.resolution_y=600
scene.render.resolution_percentage=100
scene.world.color=(.52,.52,.52)
scene.view_settings.view_transform='AgX'

def screw(x,y,z):
    cylinder('Recessed fastener',(x,y,z),.065,.024,steel)
    block('Driver slot',(x,y,z+.014),(.055,.014,.006),dark,.003)

def connect():
    block('Socket housing',(1.0,0,.68),(2.21,2.25,1.30),pale,.18)
    block('Socket flange',(-.13,0,.69),(.18,1.75,1.03),dark,.075)
    block('Receptacle',(-.235,0,.68),(.07,1.35,.67),rubber,.06)
    block('Identification plate',(1.05,0,1.35),(1.60,1.16,.045),dark,.055)
    lettering('API',(0.49,-.13,1.379),.42,paper)
    for y in [-.83,.83]:
        for x in [.2,1.8]: screw(x,y,1.34)
    plug=group('Moving connector')
    parts=[block('Connector grip',(-1.06,0,.69),(1.55,1.47,.90),red,.15),
           block('Insert',(-.19,0,.69),(.43,1.20,.57),dark,.05)]
    for y in [-.36,0,.36]:
        parts.append(cylinder('Brass contact',(.24,y,.69),.082,.46,gold,'x'))
    for i in range(4):
        parts.append(block('Finger rib',(-1.50+i*.17,0,1.138),(.052,1.10,.032),dark,.015))
    for obj in parts: obj.parent=plug
    set_position(plug,[(1,(-1.25,0,0)),(12,(-.30,0,0))])

def archive():
    block('Filing tray',(0,0,.19),(3.8,2.75,.34),dark,.15)
    for y in [-1.25,1.25]:
        block('Folded rim',(0,y,.49),(3.60,.14,.53),steel,.065)
    for i in range(3):
        file=group('Project file')
        z=.45+.21*i
        items=[block('Folder',(0,0,z),(3.19,2.14,.12),red,.057),
               block('Paper stack',(0,0,z+.073),(3.03,1.97,.05),paper,.034),
               block('Index tab',(.62,.94,z+.094),(.80,.41,.054),red,.05)]
        if i==2:
            items.extend([lettering('PROJECT',(-1.14,.18,z+.11),.33,ink),
                          lettering('CASE FILE',(-1.13,-.09,z+.11),.15,ink)])
            for j in range(3):
                items.append(block('Record line',(-.33,-.33-j*.15,z+.109),(1.55-j*.18,.025,.012),steel,.004))
        for obj in items: obj.parent=file
        set_position(file,[(1,(-.22*i,-.12*i,.37*i)),(12,(0,0,0))])

def measure():
    block('Gauge rail',(0,0,.32),(5.05,.48,.30),steel,.047)
    for k in range(39):
        block('Scale division',(-2.01+k*.107,.135,.479),(.018,.19 if k%5==0 else .10,.009),ink,.002)
    block('Fixed jaw',(-2.09,-.46,.45),(.34,1.46,.49),dark,.064)
    block('Sample',(-.57,-.77,.35),(2.64,.72,.68),red,.08)
    carriage=group('Sliding gauge')
    parts=[block('Moving jaw',(.87,-.43,.49),(.31,1.43,.42),dark,.06),
           block('Readout case',(1.24,.02,.68),(1.36,.91,.45),pale,.09),
           block('Readout glass',(1.22,.02,.922),(1.04,.56,.05),dark,.04),
           cylinder('Thumb wheel',(1.37,-.49,.62),.19,.25,steel,'x')]
    for j in range(3):
        parts.append(block('Readout bar',(.96+j*.21,-.01,.954),(.13,.25,.012),paper,.01))
    for obj in parts: obj.parent=carriage
    set_position(carriage,[(1,(.74,0,0)),(12,(.035,0,0))])

def intercom():
    block('Desk station',(0,0,.38),(3.92,2.54,.70),dark,.18)
    block('Faceplate',(0,0,.77),(3.78,2.40,.19),pale,.14)
    block('Speaker panel',(-.86,0,.885),(1.65,1.81,.065),dark,.11)
    for j in range(8):
        block('Speaker slot',(-.87,-.62+j*.17,.925),(1.14,.055,.025),steel,.024)
    block('Talk key socket',(.88,-.28,.9),(1.22,1.10,.14),dark,.095)
    key=group('Talk key')
    for obj in [block('Push key',(0,0,0),(1.04,.91,.27),red,.10),
                lettering('TALK',(-.35,-.11,.141),.26,paper)]:
        obj.parent=key
    set_position(key,[(1,(.88,-.28,1.06)),(8,(.88,-.28,.990)),(12,(.88,-.28,1.015))])
    for j in range(4):
        cylinder('Level lamp',(.57+j*.18,.64,.89),.061,.045,red if j<3 else dark)
    for x in [-1.65,1.65]:
        for y in [-.99,.99]: screw(x,y,.875)

for name,build,camera in [
    ('connector',connect,(-5.3,-7.3,5.6)),('archive',archive,(-4.3,-6.8,6.6)),
    ('gauge',measure,(-3.2,-6.6,6.9)),('talk',intercom,(-3.4,-5.7,6.45))]:
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    block('Studio floor',(0,0,-.17),(150,150,.25),floor_mat,0)
    build()
    area('Softbox',(-4,-5,8),900,5,(0,0,0))
    area('Strip reflection',(5,2,6),750,4,(0,0,.6))
    area('Fill',(-3,6,5),430,6,(0,0,.4))
    bpy.ops.object.camera_add(location=camera)
    cam=bpy.context.object
    scene.camera=cam
    target=Vector((-.20 if name=='connector' else 0,0,.64))
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO'
    cam.data.ortho_scale={'connector':6.4,'archive':5.65,'gauge':6.4,'talk':5.60}[name]
    folder=output/name
    folder.mkdir(parents=True,exist_ok=True)
    scene.frame_start,scene.frame_end=1,12
    scene.render.filepath=str(folder/'frame-')
    bpy.ops.render.render(animation=True)
