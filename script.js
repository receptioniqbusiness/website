async function toDataUrls(files){
  return Promise.all([...files].map(f=>new Promise(r=>{const fr=new FileReader();fr.onload=()=>r(fr.result);fr.readAsDataURL(f)})))
}
quoteForm.onsubmit = async (e)=>{
  e.preventDefault();
  const fd = new FormData(quoteForm); const payload = Object.fromEntries(fd.entries());
  payload.images = await toDataUrls(files.files);
  const res = await fetch('/api/quotes',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
  alert(res.ok?'Quote sent!':'Error');
}
async function refresh(){
  const data = await (await fetch('/api/quotes')).json();
  list.innerHTML = data.map(q=>`<div class='card'><b>${q.businessName||'Untitled'}</b><br>Status: ${q.status}<br><button onclick="gen('${q.id}')">Generate Website</button></div>`).join('');
}
async function gen(id){
  const r = await fetch('/api/generate/'+id,{method:'POST'}); const j = await r.json();
  alert(j.path?`Generated: ${j.path}`:'Failed'); refresh();
}
refresh.onclick = refresh; refresh();
