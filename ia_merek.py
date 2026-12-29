"""foto profil dan latar banner: python ia_merek.py OUT"""
import sys,os;from kit import *;import anak,rset,dongeng as d;from anak_pose import set_,G
OUT=sys.argv[1];os.makedirs(OUT,exist_ok=True)
for n,W,H in(('profil',900,900),('banner',1920,1080)):
    sc=reset();d.hutan(*( (1.9,3.9) if n=='banner' else (1.22,3.7)));i,a=anak.Ibel(),anak.Abel();cam=bpy.data.cameras.new('c');co=link(bpy.data.objects.new('c',cam));sc.camera=co;cam.sensor_height=36;cam.sensor_fit='VERTICAL';rset.setup(sc,W,H,24);cam.clip_end=400
    set_(i,'senang',.18,(-.215,0,0));set_(a,'senang',-.16,(.215,-.05,0));a.setmouth(.058,.028,1.)
    if n=='banner': a.setarm(1,*G('lambai',1));a.lids(.95,.4,0,0)
    k,t,cam.lens=((0,-2.0,.93),(0,0,.90),62) if n=='profil' else ((0,-3.1,.86),(0,0,.86),46);co.location=k;co.rotation_euler=(V(t)-V(k)).to_track_quat('-Z','Y').to_euler();cam.dof.use_dof=True;cam.dof.focus_distance=(V(t)-V(k)).length;cam.dof.aperture_fstop=4.5;sc.render.filepath=f'{OUT}/{n}.png';bpy.ops.render.render(write_still=True)
