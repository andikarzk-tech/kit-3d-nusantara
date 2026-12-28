"""gambar pembuka profil Instagram: python doni_ig.py OUT W H SPP [1,2,3]"""
import sys,os;from kit import *;import doni,rset,latar_de
OUT=sys.argv[1];W,H,SPP=map(int,sys.argv[2:5]);os.makedirs(OUT,exist_ok=True)
# nama: latar, pose, yaw, titik bidik (x,z), jarak
P={'1':('kota','lambai',-.05,(.0,1.16),3.0),'2':('kelas','jelas',-.12,(-.25,1.12),3.1),'3':('kota','jempol2',.10,(-.30,1.12),3.1)}
for n in (sys.argv[5] if len(sys.argv)>5 else '1,2,3').split(','):
    l,p,yw,(x,z),d=P[n];sc=reset();latar_de.LATAR[l]();b=doni.Doni();cam=bpy.data.cameras.new('c');co=link(bpy.data.objects.new('c',cam));sc.camera=co;cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.lens=70;rset.setup(sc,W,H,SPP);tg=V((x,0,z));co.location=(x,-d,z+.06);co.rotation_euler=(tg-co.location).to_track_quat('-Z','Y').to_euler();latar_de.kamera(co,l,d);doni.pose(b,p,yaw=yw);sc.render.filepath=f'{OUT}/{n}.png';bpy.ops.render.render(write_still=True)
