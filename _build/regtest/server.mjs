// Local stand-in for Netlify: static files, the registration API, Netlify Forms (POST /),
// submission-created, and the team roster. Emails are captured, never sent.
import http from "node:http"; import fs from "node:fs"; import path from "node:path";
import { memoryStore } from "../../netlify/lib/registration-core.mjs";
globalThis.__REG_STORE__ = memoryStore();
const ROOT="../..", OUTBOX=[], SUBMISSIONS=[];
const realFetch=globalThis.fetch, FILES=new Map(), GOOGLE={uploads:[],sheets:{},calls:[]};
globalThis.fetch=async(u,o)=>{ if(String(u).startsWith("https://api.resend.com")){ OUTBOX.push(JSON.parse(o.body)); return {ok:true,text:async()=>""}; }
  if(FILES.has(String(u))){ const f=FILES.get(String(u)); return new Response(f.bytes,{status:200,headers:{"content-type":f.type}}); }
  return realFetch(u,o); };
// Fake Google Sheets and Drive: records uploads and keeps each sheet's Registrations rows in memory.
globalThis.__GOOGLE_FETCH__=async(u,o={})=>{ u=String(u); GOOGLE.calls.push((o.method||"GET")+" "+u.split("?")[0]);
  const ok=(j)=>new Response(JSON.stringify(j),{status:200,headers:{"content-type":"application/json"}});
  if(u.startsWith("https://www.googleapis.com/upload/drive/v3/files")){ const b=Buffer.from(o.body); const meta=JSON.parse(b.toString("latin1").match(/\r\n\r\n(\{.*?\})\r\n/)[1]);
    const id="f"+GOOGLE.uploads.length; GOOGLE.uploads.push({...meta,bytes:b.length,type:o.headers["content-type"]}); return ok({id,webViewLink:"https://drive.google.com/file/d/"+id+"/view"}); }
  const m=u.match(/spreadsheets\/([^/]+)\/values\/([^?:]+)(:append)?/); if(!m) return new Response("no",{status:404});
  const rows=(GOOGLE.sheets[m[1]]=GOOGLE.sheets[m[1]]||[["header"]]); const range=decodeURIComponent(m[2]);
  if(m[3]){ rows.push(JSON.parse(o.body).values[0]); return ok({updates:{updatedRange:"Registrations!A"+rows.length}}); }
  if(o.method==="PUT"){ const [,col,row]=range.match(/!([A-Z]+)(\d+)/); const r=rows[row-1]; const ci=col.charCodeAt(0)-65; r[ci]=JSON.parse(o.body).values[0][0]; return ok({}); }
  if(/!AE:AE$/.test(range)) return ok({values:rows.map(r=>[r[30]||""])});
  return ok({}); };
process.env.RESEND_API_KEY="dummy-test-key"; process.env.URL="http://localhost:8811";
const api=(await import(ROOT+"/netlify/functions/registration-api.mjs")).default;
const sub=(await import(ROOT+"/netlify/functions/submission-created.mjs")).handler;
const types={".html":"text/html",".css":"text/css",".js":"text/javascript",".svg":"image/svg+xml",".webp":"image/webp",".jpg":"image/jpeg",".png":"image/png",".woff2":"font/woff2",".json":"application/json"};
http.createServer(async(req,res)=>{
  const url=new URL(req.url,"http://localhost:8811"); const chunks=[]; for await(const c of req) chunks.push(c); const body=Buffer.concat(chunks);
  if(url.pathname.startsWith("/api/registration")||url.pathname.startsWith("/team/api/registrations")){
    const r=await api(new Request(url,{method:req.method,headers:req.headers,body:req.method==="GET"?undefined:body}));
    res.writeHead(r.status,Object.fromEntries(r.headers)); res.end(Buffer.from(await r.arrayBuffer())); return; }
  if(url.pathname==="/__outbox"){res.writeHead(200,{"content-type":"application/json"});res.end(JSON.stringify({OUTBOX,SUBMISSIONS,GOOGLE}));return;}
  if(req.method==="POST"&&url.pathname==="/"){ // Netlify Forms
    const fd=await new Request(url,{method:"POST",headers:req.headers,body}).formData(); const data={};
    for(const [k,v] of fd){ if(typeof v==="string"){data[k]=v;continue;} if(!v.size) continue;
      const url=`https://netlify-forms.example/${Date.now()}/${encodeURIComponent(v.name)}`; FILES.set(url,{bytes:Buffer.from(await v.arrayBuffer()),type:v.type}); data[k]={filename:v.name,size:v.size,type:v.type,url}; }
    SUBMISSIONS.push(data);
    const out=await sub({body:JSON.stringify({payload:{form_name:data["form-name"],data}})});
    res.writeHead(200,{"content-type":"text/plain"}); res.end(out.body); return; }
  let p=path.join(ROOT,decodeURIComponent(url.pathname)); if(fs.existsSync(p)&&fs.statSync(p).isDirectory()) p=path.join(p,"index.html"); if(!fs.existsSync(p)&&fs.existsSync(p+".html")) p+=".html";
  if(!fs.existsSync(p)){res.writeHead(404);res.end("nf");return;}
  res.writeHead(200,{"content-type":types[path.extname(p)]||"application/octet-stream"}); fs.createReadStream(p).pipe(res);
}).listen(8811,()=>console.log("listening"));
