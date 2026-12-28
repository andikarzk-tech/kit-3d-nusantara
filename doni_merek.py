"""foto profil dan banner: python doni_merek.py OUT"""
import sys,os,math;from kit import *;import doni,rset,latar_de
OUT=sys.argv[1];os.makedirs(OUT,exist_ok=True)
def kam(sc,W,H,tg,d,dx=0,fit='VERTICAL'):
    cam=bpy.data.cameras.new('c');co=link(bpy.data.objects.new('c',cam));sc.camera=co;cam.sensor_fit=fit;cam.sensor_height=36;cam.lens=70;rset.setup(sc,W,H,32);tg=V(tg);co.location=tg+V((dx,-d,.06));co.rotation_euler=(tg-co.location).to_track_quat('-Z','Y').to_euler();return co
if 'avatar' in sys.argv:
    sc=reset();latar_de.studio();b=doni.Doni();kam(sc,1000,1000,(.0,0,1.0),1.75);doni.pose(b,'jempol2',yaw=.0);sc.render.filepath=OUT+'/avatar.png';bpy.ops.render.render(write_still=True)
sc=reset();latar_de.kota();b=doni.Doni();co=kam(sc,2048,1152,(-.80,0,.985),4.2);latar_de.kamera(co,'kota',4.2);doni.pose(b,'lambai',yaw=-.10);sc.render.filepath=OUT+'/banner.png';bpy.ops.render.render(write_still=True)
