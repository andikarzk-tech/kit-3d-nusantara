"""papan pose Doni: python doni_pose.py OUT W H SPP [nama,nama]"""
import sys,os;from kit import *;import doni,rset
OUT,W,H,SPP=sys.argv[1],*map(int,sys.argv[2:5]);os.makedirs(OUT,exist_ok=True);sc=reset();doni.studio();b=doni.Doni()
cam=bpy.data.cameras.new('c');co=link(bpy.data.objects.new('c',cam));sc.camera=co;cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.lens=70;rset.setup(sc,W,H,SPP);tg=V((0,0,.90));co.location=(0,-2.15,1.0);co.rotation_euler=(tg-co.location).to_track_quat('-Z','Y').to_euler()
for n in (sys.argv[5].split(',') if len(sys.argv)>5 else doni.POSE): doni.pose(b,n);sc.render.filepath=f'{OUT}/{n}.png';bpy.ops.render.render(write_still=True)
