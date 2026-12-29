"""python dongeng_tahap4.py OUT W H SPP [123]"""
import sys,os;from kit import *;import anak,anak_pose as ap,rset,dongeng
OUT,W,H,SPP=sys.argv[1],*map(int,sys.argv[2:5]);os.makedirs(OUT,exist_ok=True)
for n in sys.argv[5]:
    sc=reset();dongeng.DUNIA[n]();i,a=anak.Ibel(),anak.Abel();cam=bpy.data.cameras.new('c');co=link(bpy.data.objects.new('c',cam));sc.camera=co;cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.lens=38;rset.setup(sc,W,H,SPP);cam.clip_end=400
    ap.aksi(i,a,{'1':'tunjuk','2':'lompat','3':'gandeng'}[n])
    tg=V((0,0,1.02));co.location=(0,-3.0,.95);co.rotation_euler=(tg-co.location).to_track_quat('-Z','Y').to_euler();cam.dof.use_dof=True;cam.dof.focus_distance=2.95;cam.dof.aperture_fstop=5.
    sc.render.filepath=f'{OUT}/{n}.png';bpy.ops.render.render(write_still=True)
