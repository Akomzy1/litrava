// Print the same active sources as enterprise_documents.py using installed local Chrome.
import { chromium } from "@playwright/test";
import {readFileSync as read} from "node:fs";
const logo = "data:image/png;base64,"+read("brand/logos/horizontal-navy.png").toString("base64");
const escape = value=>value.replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replace(/\*\*(.+?)\*\*/g,"<b>$1</b>").replace(/\[([^\]]+)\]\(([^)]+)\)/g,"$1 ($2)").replaceAll("`","");
const browser = await chromium.launch({channel:"chrome"});
try {
 for(const [src,name,title] of [["customer/Profile_v5","customer/Profile_v5","Company profile"],["PRD","docs/LitravaEnergies_PRD_v0_22","Product requirements"]]){
  const profile=src!=="PRD";
  let html="<h1>"+title+"</h1>",table=false;
  for(const line of read(src+".md","utf8").split(/\r?\n/)){
    if(line.startsWith("|")){
      if(/^[- |:]+$/.test(line))continue;
      const fields=line.slice(1,-1).split("|").map(t=>escape(t.trim()));
      html+=table?"<tr><td>"+fields.join("</td><td>")+"</td></tr>":"<table><thead><tr><th>"+fields.join("</th><th>")+"</th></tr></thead><tbody>";
      table=true;
    } else {
      if(table){html+="</tbody></table>";table=false;}
      if(line.startsWith("# ")||!line)continue;
      const tag=line.startsWith("###")?"h3":line.startsWith("##")?"h2":"p";
      html+="<"+tag+">"+escape(line.replace(/^#+ /,"")).replace(/^([A-Z]+\d{2})   /,"<strong>$1</strong> &nbsp; ")+"</"+tag+">";
    }
  }
  const page=await browser.newPage();
  await page.route("**/*",r=>r.abort());
  await page.setContent('<meta charset=utf-8><style>body{font: '+(profile?'13pt/1.46':'10.5pt/1.42')+' "Segoe UI",sans-serif;color:#04122a}h1,h2,h3{page-break-after:avoid;line-height:1.13;margin:20pt 0 10pt}h1{font-size:30pt;border-left:6pt solid #97da2f;padding-left:14pt}h2{font-size:19pt}h3{font-size:14pt;color:#116150}p{orphans:3;widows:3;margin:0 0 9pt}strong{color:#075356}table{width:100%;font-size:9pt;line-height:1.35;border-collapse:collapse;margin:10pt 0}td:first-child,th:first-child{min-width:39pt}th,td{padding:6pt 7pt;text-align:left;vertical-align:top}th{color:#c1fe55;background:#04122a}tr{break-inside:avoid}tr:nth-child(odd){background:#eef3f3}*{overflow-wrap:anywhere}</style>'+html);
  await page.pdf({path:name+".pdf",format:"A4",margin:{top:"27mm",bottom:"21mm",left:"21mm",right:"21mm"},printBackground:true,displayHeaderFooter:true,headerTemplate:'<div style="margin:8mm 21mm;width:100%"><img width="170" src="'+logo+'"/></div>',footerTemplate:'<div style="width:100%;padding:0 21mm;font-size:10px;color:#334660;display:flex;justify-content:space-between"><span>'+(profile?'LAGOS STATE    /    COMPANY PROFILE     05':'INTERNAL    /    PRD   0.22     •     SIMULATION')+'</span><span class="pageNumber"></span></div>'});
  await page.close();
 }
}finally{await browser.close();}
