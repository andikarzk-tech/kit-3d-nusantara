"""papan pilihan Ibel & Abel: python anak_tahap.py OUT W H SPP [ABC] [badan|wajah|samping]"""
import sys,os;from kit import *;import doni,anak,rset
OUT,W,H,SPP=sys.argv[1],*map(int,sys.argv[2:5]);os.makedirs(OUT,exist_ok=True)
for n in sys.argv[5]:
    sc=reset();doni.studio('#d9ecf2');i,a=anak.Ibel(n),anak.Abel(n);cam=bpy.data.cameras.new('c');co=link(bpy.data.objects.new('c',cam));sc.camera=co;cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.lens=70;rset.setup(sc,W,H,SPP)
    for j in sys.argv[6].split(','):
        anak.berdua(i,a,yaw=.9 if j=='samping' else 0.,jarak=.33 if j=='samping' else .235*{'A':1.,'B':1.09,'C':1.2}[n])
        tg,co.location={'badan':(V((0,0,.60)),(0,-2.95,.72)),'samping':(V((0,0,.60)),(0,-2.95,.72)),'wajah':(V((0,0,.87)),(0,-1.75,.90))}[j];co.rotation_euler=(tg-co.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'{OUT}/{n}_{j}.png';bpy.ops.render.render(write_still=True)
