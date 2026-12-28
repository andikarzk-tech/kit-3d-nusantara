"""papan latar: python doni_latar.py OUT W H SPP [nama,...]"""
import sys,os,math;from kit import *;import doni,rset,latar_de
OUT,W,H,SPP=sys.argv[1],*map(int,sys.argv[2:5]);os.makedirs(OUT,exist_ok=True)
for n in sys.argv[5].split(','):
    sc=reset();latar_de.LATAR[n]();b=doni.Doni();cam=bpy.data.cameras.new('c');co=link(bpy.data.objects.new('c',cam));sc.camera=co;cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.lens=70;rset.setup(sc,W,H,SPP)
    h=2.36;d=h/2/math.tan(math.atan(18/70));z=1.30-.045*h;co.location=(-.045*h,-d,z+.05);co.rotation_euler=(V((-.045*h,0,z))-co.location).to_track_quat('-Z','Y').to_euler();latar_de.kamera(co,n,d);doni.pose(b,'tunjuk',yaw=.05);sc.render.filepath=f'{OUT}/{n}.png';bpy.ops.render.render(write_still=True)
