// Local stand-in for Netlify: static files, the registration API, Netlify Forms (POST /),
// submission-created, and the team roster. Emails are captured, never sent.
import http from "node:http"; import fs from "node:fs"; import path from "node:path";
import { memoryStore } from "../../netlify/lib/registration-core.mjs";
globalThis.__REG_STORE__ = memoryStore();
const ROOT="../..", OUTBOX=[], SUBMISSIONS=[];
const realFetch=globalThis.fetch;
globalThis.fetch=async(u,o)=>{ if(String(u).startsWith("https://api.resend.com")){ OUTBOX.push(JSON.parse(o.body)); return {ok:true,text:async()=>""}; } return realFetch(u,o); };
process.env.RESEND_API_KEY="dummy-test-key"; process.env.URL="http://localhost:8811";
const api=(await import(ROOT+"/netlify/functions/registration-api.mjs")).default;
const sub=(await import(ROOT+"/netlify/functions/submission-created.mjs")).handler;
const types={".html":"text/html",".css":"text/css",".js":"text/javascript",".svg":"image/svg+xml",".webp":"image/webp",".jpg":"image/jpeg",".png":"image/png",".woff2":"font/woff2",".json":"application/json"};
http.createServer(async(req,res)=>{
  const url=new URL(req.url,"http://localhost:8811"); const chunks=[]; for await(const c of req) chunks.push(c); const body=Buffer.concat(chunks);
  if(url.pathname.startsWith("/api/registration")||url.pathname.startsWith("/team/api/registrations")){
    const r=await api(new Request(url,{method:req.method,headers:req.headers,body:req.method==="GET"?undefined:body}));
    res.writeHead(r.status,Object.fromEntries(r.headers)); res.end(Buffer.from(await r.arrayBuffer())); return; }
  if(url.pathname==="/__outbox"){res.writeHead(200,{"content-type":"application/json"});res.end(JSON.stringify({OUTBOX,SUBMISSIONS}));return;}
  if(req.method==="POST"&&url.pathname==="/"){ // Netlify Forms
    const fd=await new Request(url,{method:"POST",headers:req.headers,body}).formData(); const data={};
    for(const [k,v] of fd) data[k]=typeof v==="string"?v:{filename:v.name,size:v.size,url:`https://netlify-forms.example/${encodeURIComponent(v.name)}`};
    SUBMISSIONS.push(data);
    const out=await sub({body:JSON.stringify({payload:{form_name:data["form-name"],data}})});
    res.writeHead(200,{"content-type":"text/plain"}); res.end(out.body); return; }
  let p=path.join(ROOT,decodeURIComponent(url.pathname)); if(fs.existsSync(p)&&fs.statSync(p).isDirectory()) p=path.join(p,"index.html"); if(!fs.existsSync(p)&&fs.existsSync(p+".html")) p+=".html";
  if(!fs.existsSync(p)){res.writeHead(404);res.end("nf");return;}
  res.writeHead(200,{"content-type":types[path.extname(p)]||"application/octet-stream"}); fs.createReadStream(p).pipe(res);
}).listen(8811,()=>console.log("listening"));
