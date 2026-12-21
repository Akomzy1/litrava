// Temporary HTTPS boundary for the M7 browser rehearsal. No key or trust-store writes.
import { execFileSync } from "node:child_process";
import { existsSync } from "node:fs";
import { X509Certificate, createHash } from "node:crypto";
import { createServer } from "node:https";
import { request } from "node:http";
import { once } from "node:events";

export async function rehearsalTLS() {
  const git = "C:/Program Files/Git/usr/bin/openssl.exe";
  const openssl = existsSync(git) ? git : "openssl";
  const bundle = execFileSync(openssl,[
    "req","-new","-x509","-nodes","-newkey","rsa:2048","-days","1",
    "-subj","/CN=localhost","-addext","subjectAltName=IP:127.0.0.1,DNS:localhost",
    "-keyout","-","-out","-"
  ],{encoding:"utf8",stdio:["ignore","pipe","ignore"]});
  const cert = bundle.match(/-----BEGIN CERTIFICATE-----[^]*?-----END CERTIFICATE-----/)[0];
  const key = bundle.match(/-----BEGIN (?:RSA )?PRIVATE KEY-----[^]*?-----END (?:RSA )?PRIVATE KEY-----/)[0];
  const pin = createHash("sha256").update(new X509Certificate(cert).publicKey.export({type:"spki",format:"der"})).digest("base64");
  const upstream="127.0.0.1:3000";
  let host;
  const server=createServer({cert,key},(req,res)=>{
    const origin=req.headers.origin;
    if(req.headers.host!==host || (origin && origin!=="https://"+host) ||
       !["GET","HEAD","POST"].includes(req.method) || !/^\/(?!\/)/.test(req.url)){
      res.writeHead(403);res.end();return;
    }
    // Translate only this exact loopback origin. Keep the application's host and CSRF checks intact.
    const headers={host:upstream};
    for(const name of ["accept","cookie","content-type","content-length","x-litrava",
      "x-workspace-scope","if-match","idempotency-key","service-worker","cache-control","user-agent"]){
      if(req.headers[name])headers[name]=req.headers[name];
    }
    if(origin)headers.origin="http://"+upstream;
    const local=request({hostname:"127.0.0.1",port:3000,path:req.url,method:req.method,headers},r=>{
      res.writeHead(r.statusCode,r.headers);r.pipe(res);
    });
    local.on("error",err=>{console.log("upstream",err.code);if(!res.headersSent)res.writeHead(502);res.end();});
    req.pipe(local);
  });
  server.listen(0,"127.0.0.1");
  await once(server,"listening");
  host="127.0.0.1:"+server.address().port;
  return {url:"https://"+host,pin,close(){server.close();server.closeAllConnections();}};
}
