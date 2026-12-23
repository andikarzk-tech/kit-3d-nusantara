import bpy,bmesh,math,random,sys,warnings
import numpy as np
from mathutils import Vector as V,Matrix as M,Quaternion as Q,Euler
from mathutils.bvhtree import BVHTree
warnings.filterwarnings('ignore')
rng=np.random.default_rng(7);random.seed(7)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    return s
def link(o,parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent=parent
    return o
def empty(n,parent=None,loc=(0,0,0)):
    o=link(bpy.data.objects.new(n,None),parent);o.location=loc;return o
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple(x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c)+(1,)
def mat(name,col='#888888',rough=.6,**k):
    m=bpy.data.materials.new(name);m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=lin(col);b.inputs['Roughness'].default_value=rough
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m
class NT:
    def __init__(s,m): s.t=m.node_tree;s.b=s.t.nodes.get('Principled BSDF')
    def n(s,ty,ins={},**k):
        x=s.t.nodes.new('ShaderNode'+ty)
        for a,v in k.items(): setattr(x,a,v)
        for a,v in ins.items(): s.set(x.inputs[a],v)
        return x
    def set(s,i,v):
        if hasattr(v,'is_output'): s.t.links.new(v,i)
        else: i.default_value=v
    def ramp(s,f,stops,interp='LINEAR'):
        r=s.n('ValToRGB');r.color_ramp.interpolation=interp;e=r.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for q,(p,c) in zip(e,stops): q.position=p;q.color=lin(c) if isinstance(c,str) else (c,c,c,1)
        s.set(r.inputs[0],f);return r.outputs[0]
    def math(s,op,a,b=0.):
        x=s.n('Math',operation=op);s.set(x.inputs[0],a);s.set(x.inputs[1],b);return x.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        x=s.n('MixRGB',blend_type=mode);s.set(x.inputs[0],f);s.set(x.inputs[1],a);s.set(x.inputs[2],b);return x.outputs[0]
    def bump(s,h,st=.3,d=.01):
        x=s.n('Bump',{'Height':h,'Strength':st,'Distance':d});s.set(s.b.inputs['Normal'],x.outputs[0])
    def col(s,c): s.set(s.b.inputs['Base Color'],c)
    def obj(s): return s.n('TexCoord').outputs['Object']
    def noise(s,co,sc,det=3.): return s.n('TexNoise',{'Vector':co,'Scale':sc,'Detail':det}).outputs[0]
def mesh(name,vs,fs,m=None,parent=None,smooth=True):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(v) for v in vs],[],fs);me.update()
    if smooth: me.shade_smooth()
    if m: me.materials.append(m)
    return link(bpy.data.objects.new(name,me),parent)
_ico=None
def ico():
    global _ico
    if _ico is None:
        b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=3,radius=1);b.verts.ensure_lookup_table()
        _ico=(np.array([v.co for v in b.verts]),[[v.index for v in f.verts] for f in b.faces]);b.free()
    return _ico
def blob(name,prims,voxel,it,m,parent=None,sub=0):
    """prims: ('s',c,r[,euler]) ellipsoid | ('c',p0,p1,r0,r1) capsule -> one organic smooth mesh"""
    P,F=ico();vs=[];fs=[];n=0
    def add(c,r,e=None):
        nonlocal n
        q=P*np.array(r)
        if e: q=q@np.array(Euler(e).to_matrix()).T
        vs.append(q+np.array(c));fs.extend([[i+n for i in f] for f in F]);n+=len(P)
    for p in prims:
        if p[0]=='k':  # kepala: satu permukaan mulus. (lebar, dalam, tinggi, penuh_pipi, tirus_dagu)
            w,dp,h,pip,tir=p[1];B=bmesh.new();bmesh.ops.create_icosphere(B,subdivisions=5,radius=1);B.verts.ensure_lookup_table();S=np.array([v.co for v in B.verts]);z=S[:,2]
            g=np.exp(-((z+.42)/.42)**2);u=np.clip((-z-.15)/.85,0,1);u=u*u*(3-2*u);kx=1+pip*g-tir*u;ky=1+pip*.55*g*(S[:,1]<0)-tir*.35*u
            vs.append(np.stack([S[:,0]*w*kx,S[:,1]*dp*ky,z*h+.02],1));fs.extend([[v.index+n for v in f.verts] for f in B.faces]);n+=len(S);B.free()
        elif p[0]=='m': vs.append(np.asarray(p[1],float));fs.extend([[i+n for i in f] for f in p[2]]);n+=len(p[1])
        elif p[0]=='s': add(p[1],p[2] if hasattr(p[2],'__len__') else(p[2],)*3,p[3] if len(p)>3 else None)
        else:
            a,b=np.array(p[1],float),np.array(p[2],float);k=max(3,int(np.linalg.norm(b-a)/min(p[3],p[4])*2.5))
            for i in range(k+1):
                u=i/k;add(a+(b-a)*u,(p[3]+(p[4]-p[3])*u,)*3)
    o=mesh(name,np.vstack(vs),fs,m,parent)
    r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=voxel;r.use_smooth_shade=True
    s=o.modifiers.new('s','SMOOTH');s.iterations=it;s.factor=.5
    if sub: q=o.modifiers.new('q','SUBSURF');q.levels=q.render_levels=sub
    dg=bpy.context.evaluated_depsgraph_get();dg.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=me
    me.shade_smooth()
    if not me.materials: me.materials.append(m)
    return o
def tube(name,m,n,parent=None,res=5):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=1;c.bevel_resolution=res;c.use_fill_caps=True;c.resolution_u=1
    s=c.splines.new('NURBS');s.points.add(n-1);s.use_endpoint_u=True;s.order_u=3;c.resolution_u=3;s.use_smooth=True
    c.materials.append(m);return link(bpy.data.objects.new(name,c),parent)
def settube(o,pts,rad):
    for p,q,r in zip(o.data.splines[0].points,pts,rad): p.co=(*q,1);p.radius=r
    o.data.update_tag()
def strands(name,P,R,m,parent=None):
    """P (n,k,3) points, R (n,k) radius"""
    n,k,_=P.shape;h=bpy.data.hair_curves.new(name);h.add_curves([k]*n)
    h.attributes['position'].data.foreach_set('vector',P.astype('f').ravel())
    a=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT');a.data.foreach_set('value',R.astype('f').ravel())
    h.materials.append(m);return link(bpy.data.objects.new(name,h),parent)
def box(vs,fs,c,s,rot=None):
    n=len(vs);b=.12*min(s)
    for z in(-1,1):
        for x,y in((-1,-1),(1,-1),(1,1),(-1,1)):
            p=V((x*s[0]/2,y*s[1]/2,z*s[2]/2))
            if rot: p=Euler(rot).to_matrix()@p
            vs.append(p+V(c))
    fs+= [[n+i for i in f] for f in([3,2,1,0],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7])]
def boxes(name,items,m,parent=None,bev=.012):
    vs,fs=[],[]
    for i in items: box(vs,fs,*i)
    o=mesh(name,vs,fs,m,parent,False);b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=2
    return o
sm=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
lerp=lambda a,b,u:a+(b-a)*u
