const el=id=>document.getElementById(id), val=id=>el(id).value.trim()
const notice=(s,w=false)=>{el('notice').textContent=s;el('notice').className=w?'warn':''}
const check=(ok,msg)=>{if(!ok)throw Error(msg)}
const num=(x,min,max)=>{check(x!==''&&Number.isInteger(+x)&&+x>=min&&+x<=max,'Enter a whole number from '+min+' to '+max);return +x}
const nameOK=x=>/^[a-zA-Z0-9][a-zA-Z0-9 ._-]{0,29}$/.test(x)
const unique=a=>a.every(nameOK)&&new Set(a.map(x=>x.toLowerCase())).size===a.length
const key='wintershift-v1',fmt=x=>(x/100).toFixed(2)
let plan,historyData={points:{},used:[]},locked=0,away=[],dirty=false
try{historyData=JSON.parse(localStorage.getItem(key))||historyData}catch{}
function buttons(disabled){for(let id of ['save','cancel','undo'])el(id).disabled=disabled}
function roster(p,prev=[],n=0,abs=[]){
 const totals=new Map(p.ids.map(g=>[g,new Map(Object.entries(historyData.points)).get(g.toLowerCase())||0]))
 const rows=[]
 for(let [i,h] of p.weather.entries()){
  const eligible=p.ids.filter(g=>!abs.includes(g)&&!rows[i-1]?.includes(g))
  eligible.sort((a,b)=>totals.get(a)-totals.get(b)||a.localeCompare(b))
  if(i>=n)check(eligible.length>=p.slots.length,'Coverage gap at '+h.time+' · short by '+(p.slots.length-eligible.length)+' guard(s). Old draft shown. Reset or add relief staff.')
  let row=i<n?prev[i]:eligible.slice(0,p.slots.length)
  rows.push(row)
  row.forEach((g,j)=>totals.set(g,totals.get(g)+Math.round(h.points*p.slots[j].weight*100)))
 }
 return {rows,totals}
}
function paint(old=[]){
 const {rows,weather,slots,totals,ids}=plan,values=[...totals.values()],peak=Math.max(...values)
 el('stats').innerHTML=[['Covered posts',rows.length*slots.length],['Locked hours',locked],['Point spread',fmt(peak-Math.min(...values))]].map(([a,b])=>'<article><small>'+a+'</small><b>'+b+'</b></article>').join('')
 const cells=a=>a.map(x=>'<td>'+x+'</td>').join('')
 el('title').textContent=plan.label+' · '+rows.length+' hours'
 el('grid').innerHTML='<table><tr>'+['Time','°C','km/h',...slots.map(s=>s.name)].map(x=>'<th>'+x+'</th>').join('')+'</tr>'+rows.map((r,i)=>'<tr>'+cells([(i<locked?'🔒 ':'')+weather[i].time,weather[i].t,weather[i].w,...r.map((g,j)=>old[i]&&old[i][j]!=g?'<mark>'+g+'</mark>':g)])+'</tr>').join('')+'</table>'
 el('bars').innerHTML=ids.map(g=>'<div style="display:grid;grid-template-columns:26% 1fr 65px;align-items:center;gap:8px;padding:5px"><span style="overflow-wrap:anywhere">'+g+'</span><i style="width:'+100*totals.get(g)/(peak||1)+'%"></i><em>'+fmt(totals.get(g))+'</em></div>').join('')
 el('absent').replaceChildren(...ids.filter(g=>!away.includes(g)).map(g=>new Option(g,g)))
 el('away').textContent=away.length?'Unavailable: '+away.join(', '):''
 el('done').max=rows.length-1
 el('done').value=""+Math.max(locked,Math.min(+val('done'),rows.length-1))
 buttons(false)
}
async function generate(){
 buttons(true);el('generate').disabled=true;notice('Preparing roster…')
 const fields=document.querySelectorAll('aside article:first-child input,textarea,#mode')
 fields.forEach(x=>x.disabled=true)
 try{
 const ids=val('guards').split(',').map(x=>x.trim())
 check(unique(ids)&&ids.length<=100,'Use 1–100 unique short guard IDs with English letters or numbers.')
 let names=[],slots=[]
 for(let line of val('posts').split('\n')){
  let [name,c,m,...extra]=line.split(',').map(x=>x.trim())
  names.push(name);check(!extra.length&&+m>=0.1&&+m<=5,'Enter each post as Main Gate, 1, 1.2 (weight 0.1–5).')
  for(let i=0;i<num(c,1,100);i++)slots.push({name,weight:+m})
 }
 check(unique(names),'Use unique short location names.')
 slots.sort((a,b)=>b.weight-a.weight)
 const start=num(val('start'),0,23),len=num(val('hours'),1,24),min=slots.length*(len>1?2:1)
 check(ids.length>=min,'Need '+min+' guards. Short by '+(min-ids.length)+'. Add relief staff.')
 const sample=val('mode')==='sample'
 let hourly
 if(!sample){
 let response=await fetch('https://api.open-meteo.com/v1/forecast?latitude=30.97&longitude=76.47&hourly=temperature_2m,wind_speed_10m&timezone=Asia%2FKolkata&forecast_days=2&wind_speed_unit=kmh',{signal:AbortSignal.timeout(9000)})
 check(response.ok,'Forecast unavailable');hourly=(await response.json()).hourly
 }
 let weather=Array.from({length:len},(_,i)=>{
 const j=start+i,t=sample?[8.6,8.6,9.1,8.9,9.9,10,9.7,9.5][i%8]:hourly.temperature_2m[j],w=sample?[6.7,5.9,7,7.2,6.4,6.8,8.2,9.4][i%8]:hourly.wind_speed_10m[j]
 check(Number.isFinite(t)&&Number.isFinite(w),'Incomplete forecast')
 return {time:(j>=24?'+1d ':'')+String(j%24).padStart(2,'0')+':00',t,w,points:Math.round((1+Math.max(0,15-t)*.5+w*.1)*100)/100}
 })
 const reply=await fetch('/scores',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(weather)})
 check(reply.ok,'Scoring request failed')
 const scores=await reply.json()
 weather.forEach((h,i)=>h.points=scores[i])
 const day=sample?'Sample':hourly.time[0].slice(0,10)
 plan={ids,slots,weather,label:sample?'Sample forecast':day+' · Ropar forecast',used:weather.map((h,i)=>sample?'sample-'+(start+i):hourly.time[start+i])}
 Object.assign(plan,roster(plan));locked=0;away=[];dirty=false;paint()
 notice('Python scores loaded · All posts covered. No consecutive outdoor hours within this shift.')
 }catch(e){notice(e.message+' Check setup or try sample weather. Any previous roster is stale.',true)}
 finally{el('generate').disabled=false;fields.forEach(x=>x.disabled=false)}
}
el('cancel').onclick=()=>{
 try{
 let n=num(val('done'),locked,plan.rows.length-1),abs=[...away,val('absent')],old=plan.rows
 Object.assign(plan,roster(plan,old,n,abs));locked=n;away=abs;paint(old);notice('Reassigned remaining hours. Completed duties preserved.')
 }catch(e){notice(e.message,true);el('save').disabled=true}
}
el('undo').onclick=()=>{Object.assign(plan,roster(plan));locked=0;away=[];paint();notice('Original draft restored.')}
el('save').onclick=()=>{
 if(plan.used.some(t=>historyData.used.includes(t)))return notice('Overlapping hours already approved. Choose another shift or clear demo history.',true)
 let next={points:{...historyData.points},used:[...historyData.used,...plan.used]}
 for(let [g,w] of plan.totals)next.points[g.toLowerCase()]=w
 try{localStorage.setItem(key,JSON.stringify(next));historyData=next;buttons(true);notice('Approved. Workload saved on this device.')}catch{notice('Browser storage unavailable. Nothing saved.',true)}
}
el('reset').onclick=()=>{if(confirm('Clear all approved totals and saved hours on this device?')){localStorage.removeItem(key);location.reload()}}
el('generate').onclick=generate
document.querySelector('aside article').oninput=()=>{buttons(true);notice('Settings changed. Generate a new roster before approval.',true)}
generate()
