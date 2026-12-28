const readline=require('readline'), fs=require('fs'), R=require('./vendor/R19/engine/contract.js');
let c=null;
readline.createInterface({input:process.stdin,crlfDelay:Infinity}).on('line',l=>{
 try {const x=JSON.parse(l);
 if(x.action==='init'){c=R.create(x.memory||{});console.log(JSON.stringify({ok:true}));}
 else if(x.action==='request'&&c) console.log(JSON.stringify({ok:true,result:c.request(x.q)}));
 else if(x.action==='feedback'&&c) {c.feedback(x.ticket,x.items);console.log(JSON.stringify({ok:true,memory:c.memory()}));}
 else throw Error('unknown action');
 }catch(e){console.log(JSON.stringify({ok:false,error:String(e.message)}));}
});