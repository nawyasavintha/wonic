const {chromium}=require('playwright');
(async()=>{const [html,out,dsf,pdf]=process.argv.slice(2);const b=await chromium.launch();
const p=await b.newPage({viewport:{width:900,height:1200},deviceScaleFactor:Number(dsf)});
await p.goto('file://'+html);await p.waitForTimeout(800);
const els=await p.$$('.page');for(let i=0;i<els.length;i++)await els[i].screenshot({path:`${out}/page${i+1}.png`});
if(pdf){await p.emulateMedia({media:'print'});
 await p.addStyleTag({content:'@page{size:794px 1123px;margin:0} html,body{background:#FBF6EA;margin:0} .page{margin:0!important;break-after:page;width:797px!important;height:1123px!important;box-shadow:4px 0 0 #FBF6EA} .page:last-child{break-after:auto}'});
 await p.pdf({path:pdf,width:'794px',height:'1123px',printBackground:true,preferCSSPageSize:true,margin:{top:0,bottom:0,left:0,right:0}});}
await b.close();})();
