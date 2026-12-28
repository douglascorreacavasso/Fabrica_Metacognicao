"use strict";
const G=require("./cain24/R17/motores/grafo_aprendizado.js"),lab=require("./cain24/R17/motores/laboratory.js"),{ReceiverNeural}=require("./receiver-neural.cjs");
const features=["coverage_a","coverage_b","method_a_first","training_utility_a","training_utility_b","training_count_a","training_count_b","baseline_miss"];
let s="";process.stdin.setEncoding("utf8");process.stdin.on("data",x=>{s+=x;if(s.length>4000000)process.exit(2)});
process.stdin.on("end",()=>{const rows=JSON.parse(s),map=new Map(rows.map(e=>[e.receipt,e]));
if(map.size!==rows.length)throw Error("duplicate");
const verify=e=>{const r=map.get(e.receipt);return !!r&&r.required===6&&e.y===Number(r.covered===6&&r.covered>r.baseline)&&e.y===r.y&&e.cycle===r.cycle&&JSON.stringify(e.x)===JSON.stringify(r.x)};
const schema={receiver:"mmc-software-method-lab",project:"synthetic-checks",features,verify,seed:17},n=new ReceiverNeural(lab,schema),g=new G(schema.receiver,{armazenamento:null,tarefa:"coverage"});
for(const e of rows){if(!["method_a,then_b","method_b,then_a"].includes(e.path.join(",")))throw Error("path");
n.observe({receiver:schema.receiver,project:schema.project,schema:n.schema,cycle:e.cycle,x:e.x,y:e.y,receipt:e.receipt});g.registrar("baseline-miss",e.path[0],"first-check-set",!!e.y,1,null,e.receipt+"-0");g.registrar("first-check-set",e.path[1],"coverage-checked",!!e.y,1,null,e.receipt+"-1")}
const z=n.export(),restored=new ReceiverNeural(lab,{...schema,saved:z});if(restored.export().sha!==z.sha)throw Error("restore");
console.log(JSON.stringify({graph:g.exportarJson(),neural:z,summary:{status:"cold_start_no_training",samples:rows.length,positive:rows.filter(e=>e.y===1).length,negative:rows.filter(e=>e.y===0).length,initial_sha:z.initial_sha,profile_sha:z.sha,restored:true}}))});