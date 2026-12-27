/** Original seven IFC4 disciplines -> NBIM v11; each source placement stored once.
 * Reuses source geometry IDs within spatial chunks, preserves file + express ID.
 * Metadata scope: source name, GlobalId, IFC class, source file; not full Psets.
 */
import * as W from 'web-ifc';
import * as T from 'three';
import fs from 'node:fs';
import path from 'node:path';
import {encodeChunkPayloadV11} from '../../../src/utils/scene-core/nbimChunk';
import {frameChunkV11} from '../../../src/utils/scene-manager/nbimExportChunks';
import {buildNbim11File} from '../../../src/utils/scene-core/nbimIO';
import {encodeNbip} from '../../../src/utils/scene-core/nbip';
import {compressInBlocks} from '../../../src/utils/scene-core/nbimBlock';
const [folder,out,...selection]=process.argv.slice(2);
const allDiscs=['arc','str','mech','plumb','elec','fire','sprinkle'];
if(!folder||!out||selection.some(d=>!allDiscs.includes(d))||new Set(selection).size!==selection.length)throw Error('Usage: convert-hospital <IFC folder> <output.nbim> [arc str mech plumb elec fire sprinkle]');
const discs=selection.length?selection:allDiscs;
const api=new W.IfcAPI();await api.Init();
const tree:any={id:'hospital',name:'West Riverside Hospital',type:'Group',children:[],visible:true,userData:{originalUuid:'hospital'}};
const ids=[''];const docs:any={};const entries:any[]=[];const blobs:Uint8Array[]=[];const total=new T.Box3();
let placements=0,faces=0,products=0,mem=0,ug=0; const rotate=new T.Matrix4().makeRotationX(Math.PI/2);
const boundsJson=(box:T.Box3)=>({min:{x:box.min.x,y:box.min.y,z:box.min.z},max:{x:box.max.x,y:box.max.y,z:box.max.z}});
for(const d of discs){
 const fname=d+'_ifc4.ifc';const model=api.OpenModel(new Uint8Array(fs.readFileSync(path.join(folder,fname))),{COORDINATE_TO_ORIGIN:false,CIRCLE_SEGMENTS:12,MEMORY_LIMIT:1073741824});
 const group={id:d,name:d.toUpperCase()+' / '+fname,type:'Group',visible:true,children:[] as any[],userData:{originalUuid:'hospital'}};tree.children.push(group);
 const cache=new Map<number,any>(),cells=new Map<string,any[]>();let count=0,pp=0;
 api.StreamAllMeshes(model,(flat:any)=>{
  if(!flat.geometries.size())return;
  const e=flat.expressID;const raw=api.GetLine(model,e);const id=d+':'+e;const name=String(raw?.Name?.value||id);const type=api.GetNameFromTypeCode(raw.type)||'IfcProduct';const bi=ids.length;ids.push(id);products++;pp++;
  const node:any={id,name:type+': '+name,bimId:id,type:'Mesh',visible:true,children:[],userData:{originalUuid:'hospital',expressID:e}};group.children.push(node);
  docs['hospital::'+id]={owner:'hospital',bimId:id,uuid:id,name:node.name,rows:[{group:'IFC',key:'Source file',value:fname},{group:'IFC',key:'Express ID',value:String(e)},{group:'IFC',key:'GlobalId',value:String(raw?.GlobalId?.value||'')},{group:'IFC',key:'IFC class',value:type},{group:'IFC',key:'Name',value:name}]};
  for(let i=0;i<flat.geometries.size();i++){
   const placed=flat.geometries.get(i),gid=placed.geometryExpressID;let g=cache.get(gid);
   if(!g){const geom=api.GetGeometry(model,gid);const v=api.GetVertexArray(geom.GetVertexData(),geom.GetVertexDataSize());const ix=new Uint32Array(api.GetIndexArray(geom.GetIndexData(),geom.GetIndexDataSize()));const pos=new Float32Array(v.length/2),normal=new Float32Array(v.length/2);
    for(let k=0;k<v.length;k+=6){for(let z=0;z<3;z++){pos[k/2+z]=v[k+z];normal[k/2+z]=v[k+3+z];}}
    const bb=new T.Box3().setFromBufferAttribute(new T.BufferAttribute(pos,3));g={position:pos,normal,index:ix,bb};cache.set(gid,g);geom.delete();mem+=(pos.byteLength+normal.byteLength+ix.byteLength)/1048576;ug++;
   }
   if(!g.index.length||g.bb.isEmpty())continue;
   const matrix=rotate.clone().multiply(new T.Matrix4().fromArray(placed.flatTransformation));const bb=g.bb.clone().applyMatrix4(matrix);
   if(!Number.isFinite(bb.min.x+bb.min.y+bb.min.z+bb.max.x+bb.max.y+bb.max.z))throw Error('nonfinite placement');
   total.union(bb);const c=bb.getCenter(new T.Vector3());const key=[Math.floor(c.x/12),Math.floor(c.y/12),Math.floor(c.z/12)].join(':');
   const color=new T.Color(placed.color.x,placed.color.y,placed.color.z).getHex();const item={g,gid,matrix:matrix.elements,bb,bi,color,node};if(!cells.has(key))cells.set(key,[]);cells.get(key)!.push(item);
   placements++;count++;faces+=g.index.length/3;
  }
 });
 for(const [key,items] of cells){
  for(let off=0;off<items.length;off+=2000){
   const batch=items.slice(off,off+2000),box=new T.Box3(),geos:any[]=[],gmap=new Map<number,number>(),inst:any[]=[];
   const chunkId=d+'_'+key+'_'+off;
   for(const item of batch){box.union(item.bb);if(!gmap.has(item.gid)){gmap.set(item.gid,geos.length);geos.push(item.g);} item.node.chunkId??=chunkId;inst.push({bimIdIndex:item.bi,typeIndex:0,color:item.color,matrix:item.matrix,geoIdx:gmap.get(item.gid)});}
   const payload=encodeChunkPayloadV11(geos,inst);const framed=await frameChunkV11(payload,1);entries.push({id:chunkId,bounds:boundsJson(box),originalUuid:'hospital',byteOffset:0,byteLength:framed.byteLength,decodedLength:payload.byteLength,encoding:11});blobs.push(framed);
  }
 }
 console.log(JSON.stringify({discipline:d,products:pp,placements:count,uniqueGeometry:cache.size,chunks:entries.length,bounds:boundsJson(total)}));api.CloseModel(model);
}
const db=encodeNbip(docs,'hospital');const prop=await compressInBlocks(db.bytes,undefined,1);
const result=await buildNbim11File({chunkBlobs:blobs,chunkEntries:entries,propertySection:prop,propertyInfo:{length:prop.byteLength,components:db.stats.components,rows:db.stats.rows,encoding:'block-gzip'},manifest:{globalBounds:boundsJson(total),chunks:entries,stats:{meshes:placements,faces,memory:mem},structureTree:tree,bimIdTable:ids},manifestCodec:1});
fs.writeFileSync(out,result.file);console.log(JSON.stringify({bytes:result.file.length,products,placements,faces,uniqueGeometries:ug,chunks:entries.length,propertyStats:db.stats,bounds:boundsJson(total)}));
