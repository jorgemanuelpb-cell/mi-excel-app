const {HyperFormula}=require(__dirname+'/node_modules/hyperformula');
const fs=require('fs');const d=JSON.parse(fs.readFileSync(process.env.W+'/fx2.json'));
const build=d=>{const sh={};for(const s of d){const a=[];for(const [r,c,v] of s.cells)(a[r]=a[r]||[])[c]=v;for(let i=0;i<a.length;i++)a[i]=a[i]||[];sh[s.name]=a}return HyperFormula.buildFromSheets(sh,{licenseKey:'gpl-v3'})};
let stat=0;
for(let it=0;it<6;it++){
 const hf=build(d);let bad=0;
 for(const s of d){const id=hf.getSheetId(s.name);
  for(const cell of s.cells){const [r,c,f]=cell;if(typeof f!=='string'||!f.startsWith('='))continue;
   const cv=s.cached[r+','+c];let v=hf.getCellValue({sheet:id,row:r,col:c});const isErr=v&&typeof v==='object';let ok;
   if(typeof cv==='number')ok=(cv===0&&(v===null||v===''))||(typeof v==='number'&&Math.abs(v-cv)<=Math.max(0.01,Math.abs(cv)*1e-9));
   else if(cv===null||cv==='')ok=(v===null||v===''||v===0);
   else if(typeof cv==='string'&&cv.startsWith('#'))ok=isErr;
   else ok=String(v)===String(cv);
   if(!ok){cell[2]=(typeof cv==='string'&&cv.startsWith('='))?"'"+cv:(cv??'');s.fixed=(s.fixed||0)+1;bad++;stat++}
 }}
 console.log('iter',it,'bad',bad); if(!bad)break;
}
const out=d.map(s=>({name:s.name,cells:s.cells,dates:s.dates,fixed:s.fixed||0}));
fs.writeFileSync(process.env.W+'/wb.json',JSON.stringify(out));
console.log('static total',stat, out.filter(s=>s.fixed).map(s=>s.name+':'+s.fixed).join(', '));
