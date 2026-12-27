"""Build an explicitly synthetic assembly array from a public Mesh2STEP STEP."""
import json,struct,sys,math
from pathlib import Path
import cadquery as cq
import numpy as np
src=Path(sys.argv[1]);dst=Path(sys.argv[2]);N=int(sys.argv[3]) if len(sys.argv)>3 else 10
shape=cq.importers.importStep(str(src)).val();solids=shape.Solids();assert len(solids)==111
meshbuf=bytearray();views=[];acc=[];meshes=[];nodes=[]
def raw(data,target):
 while len(meshbuf)%4:meshbuf.extend(b'\0')
 pos=len(meshbuf);meshbuf.extend(data);i=len(views);views.append({'buffer':0,'byteOffset':pos,'byteLength':len(data),'target':target});return i
def accessor(a,typ,ct,target,minmax=False):
 i=len(acc);a=np.ascontiguousarray(a);v=raw(a.tobytes(),target);d={'bufferView':v,'componentType':ct,'count':len(a),'type':typ}
 if minmax:d.update(min=np.min(a,axis=0).tolist(),max=np.max(a,axis=0).tolist())
 acc.append(d);return i
# Convert OCCT coordinates z-up to glTF y-up; keep one mesh per actual solid.
for j,s in enumerate(solids):
 v,t=s.tessellate(3.0,0.7)
 a=np.array([(p.x,p.z,-p.y) for p in v],dtype='<f4')
 ti=np.array(t,dtype='<u4').reshape(-1)
 pos=accessor(a,'VEC3',5126,34962,True);ind=accessor(ti,'SCALAR',5125,34963)
 # triangle normals accumulated at vertices (flat across separate source faces).
 ns=np.zeros_like(a);tt=ti.reshape(-1,3);nn=np.cross(a[tt[:,1]]-a[tt[:,0]],a[tt[:,2]]-a[tt[:,0]])
 for k in range(3):np.add.at(ns,tt[:,k],nn)
 ns/=np.maximum(np.linalg.norm(ns,axis=1)[:,None],1e-12)
 nor=accessor(ns,'VEC3',5126,34962)
 bb=s.BoundingBox();dims=sorted([bb.xlen,bb.ylen,bb.zlen]);mat=0 if dims[2]>500 else (1 if dims[2]>100 else 2)
 meshes.append({'name':f'Part {j+1:03d}','primitives':[{'attributes':{'POSITION':pos,'NORMAL':nor},'indices':ind,'material':mat}]})
bb=shape.BoundingBox();pitchx=bb.xlen*1.18;pitchy=bb.ylen*1.18
scene=[]
for x in range(N):
 for y in range(N):
  parent=len(nodes);scene.append(parent);nodes.append({'name':f'Rack {x*N+y+1:03d}','translation':[float(x*pitchx),0.0,float(-y*pitchy)],'children':[],'extras':{'RackIndex':x*N+y+1,'Fixture':'Synthetic repeat of public 111-solid STEP'}})
  for j in range(len(solids)):
   nodes[parent]['children'].append(len(nodes));nodes.append({'name':f'Rack {x*N+y+1:03d} / Part {j+1:03d}','mesh':j,'extras':{'Rack':x*N+y+1,'Part':j+1,'Source':'Mesh2STEP public synthetic assembly'}})
if len(sys.argv)>4 and sys.argv[4]=='--viewer-z-up':
    roots=scene
    scene=[len(nodes)]
    nodes.append({'name':'Z-up test orientation','rotation':[math.sqrt(.5),0,0,math.sqrt(.5)],'children':roots})
doc={'asset':{'version':'2.0','generator':'OCCT reference assembly replay fixture'},'scene':0,'scenes':[{'nodes':scene}],'nodes':nodes,'meshes':meshes,'materials':[{'name':'Structural steel','pbrMetallicRoughness':{'baseColorFactor':[.35,.45,.56,1],'metallicFactor':.1,'roughnessFactor':.7}},{'name':'Process piping','pbrMetallicRoughness':{'baseColorFactor':[.27,.58,.54,1],'metallicFactor':.1,'roughnessFactor':.6}},{'name':'Hardware','pbrMetallicRoughness':{'baseColorFactor':[.65,.67,.69,1],'metallicFactor':.2,'roughnessFactor':.6}}],'buffers':[{'byteLength':len(meshbuf)}],'bufferViews':views,'accessors':acc}
j=json.dumps(doc,separators=(',',':')).encode();j+=b' ' *((-len(j))%4);meshbuf+=b'\0'*((-len(meshbuf))%4)
dst.write_bytes(struct.pack('<III',0x46546c67,2,12+8+len(j)+8+len(meshbuf))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(meshbuf),0x004e4942)+meshbuf)
print('racks',N*N,'parts',N*N*len(solids),'bytes',dst.stat().st_size)
