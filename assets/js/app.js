const DOCS = [
  {id:'overview',name:'Brief Overview',cat:'overview',tip:'High-level summary'},
  {id:'applicability',name:'Applicability of Service',cat:'overview',tip:'Who it applies to'},
  {id:'proscons',name:"Pros and Cons",cat:'overview',tip:'Balanced decision analysis'},
  {id:'tableofcontent',name:'Table of Contents',cat:'overview',tip:'Index of the selected documents'},
  {id:'casestudy',name:'Case Study',cat:'overview',tip:'Illustrative case study'},
  {id:'dashboard',name:'Dashboard Template',cat:'overview',tip:'KPI tracking dashboard'},
  {id:'charter',name:'Project Charter',cat:'planning',tip:'Project authorization'},
  {id:'sow',name:'Scope of Work',cat:'planning',tip:'Deliverables & boundaries'},
  {id:'wbs',name:'Project Plan / WBS',cat:'planning',tip:'Work breakdown structure'},
  {id:'gantt',name:'Timeline / Gantt Chart',cat:'planning',tip:'Week-by-week timeline'},
  {id:'resource',name:'Resource Allocation Plan',cat:'planning',tip:'Team & roles'},
  {id:'assumption',name:'Assumption & Constraint Log',cat:'planning',tip:'Dependencies & impact'},
  {id:'risk',name:'Risk Register & Mitigation',cat:'planning',tip:'Risk identification & plan'},
  {id:'sop',name:'SOP for Service Preparation',cat:'operations',tip:'Standard operating procedure'},
  {id:'methodology',name:'Methodology of Work',cat:'operations',tip:'Approach & framework'},
  {id:'tor',name:'Terms of Reference',cat:'operations',tip:'Roles & governance'},
  {id:'stakeholder',name:'Stakeholder Register',cat:'operations',tip:'Stakeholder mapping'},
  {id:'comms',name:'Communication Plan',cat:'operations',tip:'Communication matrix'},
  {id:'flow',name:'Process Flow Diagram',cat:'operations',tip:'Process flow'},
  {id:'gap',name:'Gap Analysis Template',cat:'operations',tip:'Current vs required state'},
  {id:'compliance',name:'Compliance Check',cat:'operations',tip:'Compliance matrix'},
  {id:'toolsequip',name:'Tools & Equipment List',cat:'operations',tip:'Required tools'},
  {id:'softwares',name:'Software Requirements',cat:'operations',tip:'Software requirements'},
  {id:'peoplerequired',name:'People & Expertise Required',cat:'operations',tip:'Qualifications needed'},
  {id:'dosdonts',name:"Do's & Don'ts",cat:'operations',tip:'Critical considerations'},
  {id:'checklist',name:'Data & Documents Checklist',cat:'data',tip:'Required data checklist'},
  {id:'datacollection',name:'Data Collection Template',cat:'data',tip:'Data collection forms'},
  {id:'tracker',name:'Document Submission Tracker',cat:'data',tip:'Submission tracking'},
  {id:'sitevisit',name:'Site Visit / Field Observation',cat:'data',tip:'Field observation form'},
  {id:'interview',name:'Interview / Questionnaire',cat:'data',tip:'Interview guide'},
  {id:'secondary',name:'Secondary Data Review Sheet',cat:'data',tip:'Secondary data review'},
  {id:'sample',name:'Sample Format for Service',cat:'data',tip:'Sample report format'},
  {id:'draft',name:'Draft Report',cat:'data',tip:'Full draft report'},
  {id:'pricing',name:'Pricing Calculation Reference',cat:'business',tip:'Fee structure & pricing'},
  {id:'techquote',name:'Techno-Commercial Quotation',cat:'business',tip:'Professional quotation'},
  {id:'bizplan',name:'Complete Business Plan',cat:'business',tip:'Full business plan'},
  {id:'excel',name:'Project Tracker',cat:'business',tip:'Word table for spreadsheet import'},
  {id:'pitch',name:'Client Pitch',cat:'marketing',tip:'Client pitch deck'},
  {id:'pitchdeck',name:'Pitch Deck (VC / Investor)',cat:'marketing',tip:'Investor pitch deck'},
  {id:'clientpresentation',name:'Client Presentation',cat:'marketing',tip:'Client presentation'},
  {id:'marketing',name:'Marketing & Sales Plan',cat:'marketing',tip:'Marketing strategy'},
  {id:'emailmarketing',name:'Email Marketing Content',cat:'marketing',tip:'Email sequences'},
  {id:'whatsapp',name:'WhatsApp Marketing Content',cat:'marketing',tip:'WhatsApp scripts'},
  {id:'pharmasample',name:'Sample Copy \u2014 Pharma',cat:'marketing',tip:'Pharma industry sample'},
];

const $ = id => document.getElementById(id);
const paths = {
  edit:'M12 4H5a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2h13a2 2 0 0 0 2-2v-7M16 5l3 3m-10 7 4-1 9-9-3-3-9 9-1 4Z',
  moon:'M21 14A9 9 0 0 1 10 3a9.2 9.2 0 1 0 11 11Z',
  sun:'M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0M12 1v2m0 18v2M1 12h2m18 0h2M4 4l1.5 1.5m13 13L20 20M4 20l1.5-1.5m13-13L20 4',
  plus:'M5 3h14q2 0 2 2v14q0 2-2 2H5q-2 0-2-2V5q0-2 2-2M7 12h10M12 7v10',
  history:'M3 11a9 9 0 1 1 2 7M3 5v6h6M12 7v6l3 2',
  sliders:'M3 6h4m4 0h10M3 17h10m4 0h4M7 4h4v4H7zM13 15h4v4h-4z',
  help:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M9 9a3 3 0 1 1 5 2l-2 2v1m0 3h.01',
  monitor:'M4 4h16q2 0 2 2v9q0 2-2 2H4q-2 0-2-2V6q0-2 2-2M12 17v4m-4 0h8',
  panel:'M5 4h14q2 0 2 2v12q0 2-2 2H5q-2 0-2-2V6q0-2 2-2M9 4v16',
  undo:'M4 5v6h6M4 11a8 8 0 1 1 1 6',
  briefcase:'M4 7h16q2 0 2 2v10q0 2-2 2H4q-2 0-2-2V9q0-2 2-2M8 7V5q0-2 2-2h4q2 0 2 2v2M2 12q10 4 20 0M12 13v3',
  file:'M6 2h8l6 6v12q0 2-2 2H6q-2 0-2-2V4q0-2 2-2M14 2v6h6M8 12h8M8 16h6',
  files:'M8 18V3h9l4 4v11H8ZM4 7v15h13M12 10h5m-5 4h4',
  arrow:'M4 12h16m-7-7 7 7-7 7',
  search:'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0M15 15l6 6',
  close:'M6 6l12 12M6 18 18 6',check:'M4 12l5 5L20 6',
  download:'M12 3v12M7 10l5 5 5-5M3 16v4h18v-4',
  up:'M5 15l7-7 7 7',down:'M5 9l7 7 7-7',
  trash:'M3 6h18M9 6V3h6v3M6 6l1 15h10l1-15M10 10v7m4-7v7',
  warning:'M12 3 2 21h20L12 3ZM12 10v4m0 3h.01',
  route:'M2 12h5c6 0 5-7 10-7h5M2 12h5c6 0 5 7 10 7h5M18 2l4 3-4 3m0 8 4 3-4 3'
};
const icon = id => '<svg aria-hidden="true" class="icon" viewBox="0 0 24 24"><path d="'+paths[id]+'"/></svg>';
document.querySelectorAll('[data-icon]').forEach(el=>el.outerHTML=icon(el.dataset.icon));
for(let i=0;i<24;i++){
  const path = document.createElementNS('http://www.w3.org/2000/svg','path');
  path.setAttribute('d','M-20 '+(45+i*4)+' C72 '+(165-i*2)+' 133 '+(100+i*6)+' 270 '+(5+i*6));
  path.setAttribute('fill','none');
  path.setAttribute('stroke','#338583');
  path.setAttribute('stroke-width','.8');
  $('lines').append(path);
}

const names = {openrouter:'OpenRouter',ollama:'Ollama',groq:'Groq',gemini:'Gemini'};
const models = {openrouter:'openrouter/free',groq:'openai/gpt-oss-20b',gemini:'gemini-3.1-flash-lite',ollama:'llama3'};
const links = {openrouter:'https://openrouter.ai/keys',groq:'https://console.groq.com/keys',gemini:'https://aistudio.google.com/apikey'};
const cats = {overview:'Overview',planning:'Planning',operations:'Operations',data:'Data & fieldwork',business:'Business',marketing:'Marketing'};
const fields = ['name','client','sector','geo','audience','desc','context','instructions','price','duration','standards','lang'];
const done = ['done','partial','error','stopped'];
const labels = {done:'Ready',partial:'Partial',error:'Failed',stopped:'Stopped'};
const S = {selected:new Set(DOCS.map(d=>d.id)),order:Object.keys(names),enabled:new Set(['openrouter']),
  templates:promptDefaults(),notes:{},keys:{},provider:'openrouter',page:1,job:null,submitting:false,watch:0,reports:[],files:[],preview:0};
const escapeText = value => String(value??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const e = escapeText;
const message = (id,text='')=>{ $(id).textContent=text; $(id).hidden=!text };
let toastTimer;
function toast(text){
  clearTimeout(toastTimer);
  message('toast',text);
  toastTimer=setTimeout(()=>message('toast'),4000);
}
function read(store,key,fallback){
  try {return JSON.parse(window[store].getItem(key))??fallback} catch {return fallback}
}
function persist(store,key,value){
  try {
    if(value===null) window[store].removeItem(key);
    else window[store].setItem(key,JSON.stringify(value));
  } catch { toast('Browser storage is unavailable. Keep this tab open.') }
}
async function api(path,body,method=body?'POST':'GET',binary=false){
  const controller = new AbortController();
  const timer = setTimeout(()=>controller.abort(),binary ? 45000 : 15000);
  try {
    const options = {cache:'no-store',method,signal:controller.signal};
    if(body) Object.assign(options,{headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
    const response = await fetch('/api/'+path,options);
    if(binary && response.ok) return await response.blob();
    const data = await response.json().catch(()=>null);
    if(!response.ok || !data){
      const err = new Error(data?.error || 'The server returned an unexpected reply. Refresh RIG and try again.');
      err.status = response.status;
      throw err;
    }
    return data;
  } catch(err) {
    if(err.status) throw err;
    throw new Error('Cannot reach RIG. Check that the app is running on this computer and try again.');
  } finally {clearTimeout(timer)}
}

function showTheme(){
  const isDark=document.documentElement.dataset.theme==='dark';
  $('theme').innerHTML=icon(isDark?'sun':'moon');
  $('theme').setAttribute('aria-pressed',String(isDark));
  $('theme').title=isDark?'Switch to light mode':'Switch to dark mode';
}
function toggleTheme(){
  const theme=document.documentElement.dataset.theme==='dark'?'light':'dark';
  document.documentElement.dataset.theme=theme;
  try { localStorage.setItem('rig_theme',theme) }
  catch { toast('Theme changed for this visit. Browser storage is unavailable.') }
  showTheme();
}
showTheme();

function promptDefaults(){
  const saved=read('localStorage','rig_prompts',{});
  return saved && typeof saved==='object' && !Array.isArray(saved) ? saved : {};
}
function draftPayload(templates=S.templates,notes=S.notes,include=''){
  return {
    metadata:Object.fromEntries(fields.map(k=>[k,$('f-'+k).value.trim()])),
    documents:DOCS.filter(d=>S.selected.has(d.id)||d.id===include).map(d=>({...d,notes:notes[d.id]||''})),
    length:$('f-length').value, prompts:templates
  };
}
function refreshPromptLabels(){
  const custom=Object.keys(S.templates).length+Object.keys(S.notes).length;
  $('prompt-summary').textContent=custom?'Custom · Edit':'Edit prompts';
  document.querySelectorAll('[data-edit-doc]').forEach(button=>{
    const id=button.dataset.editDoc;
    button.textContent=S.notes[id] || Object.hasOwn(S.templates,'guide.'+id) ? 'Custom · Edit' : 'Edit prompt';
  });
}
const scopeHelp={
  outline:'The first request creates a shared project outline. Keep the JSON output requirement so RIG can read it.',
  document:'These prompts apply to every AI document. Keep the Markdown instructions for reliable Word formatting.',
  category:'These writing instructions apply to all AI documents in this category.',
  guide:'Customize this document’s instructions. These are combined with the category and shared prompts.'
};
let catalog, editor;
async function editPrompts(docId){
  document.body.classList.remove('expand');
  try {catalog ??= await api('prompts')}
  catch(err){toast(err.message);return}
  if($('prompt-editor').open)return;
  const defaultsOnly=S.page>2;
  const templates=defaultsOnly?promptDefaults():S.templates;
  const notes=defaultsOnly?{}:S.notes;
  editor={templates:{...templates},notes:{...notes},defaultsOnly,scope:docId?'guide':'document',
    doc:docId||DOCS.find(d=>S.selected.has(d.id))?.id||DOCS[0].id};
  editor.initial=JSON.stringify([templates,notes]);
  $('reuse').disabled=defaultsOnly;
  $('reuse').checked=defaultsOnly;
  $('reuse-help').textContent=defaultsOnly?
    'Changes apply to future reports. To revise a saved package, choose Edit as new in Results.':
    'Extra instructions stay with this draft. Only reuse templates without client information.';
  $('prompt-category').replaceChildren(...Object.entries(cats).map(([k,v])=>new Option(v,k)));
  displayScope();
  $('prompt-editor').showModal();
  $('prompt-body').scrollTop=0;
}
function displayScope(){
  const {scope,templates,doc,notes}=editor;
  const item=DOCS.find(d=>d.id===doc);
  const common=scope in catalog.slots;
  const key=common?scope:scope+'.'+(scope==='guide'?doc:item.cat);
  editor.key=key;
  editor.defaultText=catalog.defaults[key]??item.tip;
  $('prompt-tabs').querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(scope===b.dataset.scope)));
  $('scope-help').textContent=scopeHelp[scope]+(doc==='tableofcontent' && scope==='guide'?
    ' Changing the index instructions uses an AI request instead of building the index locally.':'');
  $('category-choice').hidden=scope!=='category';
  $('prompt-category').value=item.cat;
  $('doc-choice').hidden=scope==='outline';
  $('doc-choice-label').textContent=scope==='guide'?'Document to customize':'Document for preview';
  $('prompt-doc').replaceChildren(...DOCS.filter(d=>scope!=='category'||d.cat===item.cat)
    .map(d=>new Option(d.name,d.id,false,d.id===doc)));
  $('system-wrap').hidden=!common;
  $('prompt-system').value=templates[scope+'System']??catalog.defaults[scope+'System']??'';
  $('prompt-label').textContent=common?'Prompt template':scope==='guide'?'Document instructions':'Category instructions';
  $('prompt-text').rows=common?9:5;
  $('prompt-text').value=templates[key]??editor.defaultText;
  $('prompt-fields').hidden=$('field-help').hidden=!common;
  $('prompt-fields').innerHTML=(catalog.slots[scope]||[]).map(t=>'<button onclick="insertField(this.textContent)">{{'+t+'}}</button>').join('');
  $('doc-notes-wrap').hidden=scope!=='guide'||editor.defaultsOnly;
  $('doc-notes').value=notes[doc]||'';
  updateCounts();
  showPromptPreview(false);
}
function updateCounts(){
  $('prompt-count').textContent=$('prompt-text').value.length+' / 8000';
  $('notes-count').textContent=$('doc-notes').value.length+' / 3000';
}
function updateEditor(){
  const {scope,key,templates,notes,doc}=editor;
  const set=(field,text,original)=>{
    if(text===original)delete templates[field];
    else templates[field]=text;
  };
  set(key,$('prompt-text').value,editor.defaultText);
  if(scope in catalog.slots)set(scope+'System',$('prompt-system').value,catalog.defaults[scope+'System']);
  if(scope==='guide'&&!editor.defaultsOnly){
    if($('doc-notes').value.trim())notes[doc]=$('doc-notes').value;
    else delete notes[doc];
  }
  updateCounts();message('prompt-error');
}
for(const id of ['prompt-text','prompt-system','doc-notes'])$(id).oninput=updateEditor;
$('prompt-tabs').onclick=event=>{
  if(!event.target.dataset.scope)return;
  editor.scope=event.target.dataset.scope;displayScope();
};
$('prompt-doc').onchange=event=>{editor.doc=event.target.value;displayScope()};
$('prompt-category').onchange=event=>{
  editor.doc=DOCS.find(d=>d.cat===event.target.value).id;
  displayScope();
};
function insertField(field){
  const input=$('prompt-text');
  const found=input.value.indexOf(field);
  input.focus();
  if(found>=0){
    input.setSelectionRange(found,found+field.length);
    message('prompt-error','That field is already included. Move the highlighted field to change its location.');
    return;
  }
  input.setRangeText(field,input.selectionStart,input.selectionEnd,'end');
  updateEditor();
}
function resetScope(){
  delete editor.templates[editor.key];
  if(editor.scope in catalog.slots) delete editor.templates[editor.scope+'System'];
  displayScope();
}
function resetPrompts(){
  if(!confirm('Restore all built-in templates? Project notes will be kept. Apply changes to confirm.'))return;
  editor.templates={};displayScope();
}
function cancelPrompts(){
  if(editor.initial!==JSON.stringify([editor.templates,editor.notes])&&!confirm('Discard unapplied changes?'))return;
  $('prompt-editor').close();
}
$('prompt-editor').oncancel=event=>{event.preventDefault();cancelPrompts()};
function showPromptPreview(visible){
  $('prompt-preview').hidden=!visible;
  $('prompt-edit-fields').hidden=visible;
  message('prompt-error');
  $('prompt-body').scrollTop=0;
}
async function checkPrompts(){
  const data=draftPayload(editor.templates,editor.notes,editor.doc);
  if(editor.defaultsOnly)data.metadata={};
  const index=editor.scope==='outline'?-1:data.documents.findIndex(d=>d.id===editor.doc);
  const dialog=$('prompt-editor');
  const current=editor;
  const state=JSON.stringify(editor);
  try{
    const result=await api('prompts/preview?document='+index,data);
    if(dialog.open && editor===current && state===JSON.stringify(editor))return result;
  }catch(err){
    if(editor===current){
      message('prompt-error',err.message);
      $('prompt-error').scrollIntoView({block:'nearest'});
    }
  }
}
async function previewPrompt(){
  const result=await checkPrompts();
  if(!result)return;
  $('preview-user').textContent=result.prompt;
  $('preview-system').textContent=result.system;
  showPromptPreview(true);
}
async function applyPrompts(){
  if(!await checkPrompts())return;
  if($('reuse').checked){
    try {localStorage.setItem('rig_prompts',JSON.stringify(editor.templates))}
    catch {message('prompt-error','Browser storage is unavailable. Uncheck reuse to apply only to this report.');return}
  }
  if(!editor.defaultsOnly){
    S.templates=editor.templates;
    S.notes=editor.notes;
    rememberDraft();summary();
  }
  $('prompt-editor').close();
  toast($('reuse').checked?'Prompt defaults saved in this browser.':'Prompts applied to this draft.');
}
async function editCopy(){
  const id=S.job;
  try{
    const copy=await api('reports/'+id+'/draft');
    if(S.job!==id)return;
    const docs=copy.documents.filter(d=>DOCS.some(item=>item.id===d.id));
    if(!docs.length)throw new Error('This report does not use the built-in document templates.');
    if($('f-name').value.trim()&&!confirm('Open this report as a new draft? This replaces the current form. Saved reports are kept.'))return;
    leaveJob();
    clearForm(false);
    for(const field of fields){
      const val=copy.metadata[field];
      if(val && val!=='N/A')$('f-'+field).value=val;
    }
    S.templates=copy.prompts;
    S.notes=Object.fromEntries(docs.filter(d=>d.notes).map(d=>[d.id,d.notes]));
    S.selected=new Set(docs.map(d=>d.id));
    $('f-length').value=copy.length;
    $('save').checked=copy.saveHistory;
    $('extra').open=!!($('f-context').value||$('f-instructions').value);
    rememberDraft();step(1);
    toast('New draft created. The saved report is unchanged.');
  }catch(err){message('alert',err.message)}
}


function keyCount(p){return (S.keys[p]||[]).filter(k=>!k.paused).length}
function configured(p){return p==='ollama' ? !!$('f-url').value.trim() : keyCount(p)>0}
function summary(){
  const n=S.selected.size;
  $('total').textContent=n;
  const groups = new Set(DOCS.filter(d=>S.selected.has(d.id)).map(d=>d.cat)).size;
  $('categories').textContent=(n===1?'Document':'Documents')+' in '+groups+(groups===1?' category':' categories');
  refreshPromptLabels();
  const localIndex=n>1 && S.selected.has('tableofcontent') && !S.notes.tableofcontent && !Object.hasOwn(S.templates,'guide.tableofcontent');
  const requests=n+1-Number(localIndex);
  $('calls').textContent=n ? requests+' model requests before retries, including one for the shared outline. Free tier limits apply.' : 'Select at least one document.';
  const enabled=S.order.filter(p=>S.enabled.has(p));
  $('connection').innerHTML=enabled.map(p=>{
    const ready = configured(p);
    const state = p==='ollama' ? 'Local' : ready ? keyCount(p)+(keyCount(p)===1?' key':' keys') : S.keys[p]?.length ? 'Paused' : 'Key needed';
    return '<div class="row">'+icon('route')+'<strong>'+names[p]+'</strong><span class="pill push '+(!ready?'warn':'')+'">'+state+'</span></div><small>'+e(models[p]==='openrouter/free'?'Free model router':models[p])+'</small>';
  }).join('') || '<p>Choose an AI provider to generate documents.</p>';
}
function saveSettings(){
  persist('localStorage','rig_preferences',{models,order:S.order,enabled:[...S.enabled],url:$('f-url').value.trim()});
  summary();
}
function prefs(){
  const pref=read('localStorage','rig_preferences',{});
  if(Array.isArray(pref.order) && new Set(pref.order).size===4 && pref.order.every(p=>Object.hasOwn(names,p))) S.order=pref.order;
  if(Array.isArray(pref.enabled)) S.enabled=new Set(pref.enabled.filter(p=>S.order.includes(p)));
  if(pref.url) $('f-url').value=pref.url;
  for(const p of S.order) if(typeof pref.models?.[p]==='string') models[p]=pref.models[p];
}
async function loadKeys(){
  S.keys=await api('keys');
  const paused=read('localStorage','rig_keys_disabled',[]);
  for(const p of Object.keys(links)){
    const keys=read('localStorage','rig_keys_'+p,[]);
    if(Array.isArray(keys) && keys.length){
      S.keys=await api('keys',{action:'add',provider:p,keys,paused:Array.isArray(paused)?paused:[]});
      persist('localStorage','rig_keys_'+p,null);
    }
  }
  persist('localStorage','rig_keys_disabled',null);
  summary();
}
function settings(problem=''){
  document.body.classList.remove('expand');
  message('key-alert',problem || S.keyError);
  $('settings').showModal();
  chooseProvider(S.order.find(p=>S.enabled.has(p)) || S.provider);
}
function openHelp(){document.body.classList.remove('expand');$('help').showModal()}
function closeSettings(){
  if($('new-key').value.trim()) return message('key-alert','Click Add key to save the pasted key, or clear the field to discard it.');
  $('settings').close();
}
$('settings').onclose=()=>{$('new-key').value='';saveSettings()};
function providerRows(){
  $('providers').innerHTML=S.order.map((p,i)=>
    '<div class="provider-item '+(p===S.provider?'selected':'')+'"><input type="checkbox" aria-label="Enable '+names[p]+'" '+(S.enabled.has(p)?'checked':'')+
    ' onchange="enableProvider(\''+p+'\',this.checked)"><button onclick="chooseProvider(\''+p+'\')">'+names[p]+'</button><small>'+
    (p==='ollama'?'Local':keyCount(p)+' enabled')+'</small>'+
    ['up','down'].map((dir,j)=>'<button class="bare" aria-label="Move '+names[p]+' '+dir+'" '+(i===(j?3:0)?'disabled':'')+' onclick="moveProvider('+i+','+(j?1:-1)+')">'+icon(dir)+'</button>').join('')+'</div>').join('');
}
function enableProvider(p,enabled){
  if(enabled){
    if(p!=='openrouter' && !keyCount('openrouter'))S.enabled.delete('openrouter');
    S.enabled.add(p);
  }else S.enabled.delete(p);
  saveSettings();
  if(enabled) chooseProvider(p);
}
function moveProvider(i,d){
  [S.order[i],S.order[i+d]]=[S.order[i+d],S.order[i]];
  providerRows();
  saveSettings();
}
function keyRows(){
  $('keys').innerHTML=(S.keys[S.provider]||[]).map((k,i)=>
    '<div class="key"><span>Key '+(i+1)+' '+e(k.label)+'</span><button class="link push" onclick="changeKey('+i+',\''+
    (k.paused?'resume':'pause')+'\')">'+(k.paused?'Resume':'Pause')+'</button><button class="bare" aria-label="Remove key '+(i+1)+'" onclick="changeKey('+i+',\'remove\')">'+icon('trash')+'</button></div>').join('');
}
async function modifyKey(request){
  if(S.savingKey) return;
  S.savingKey=true;
  $('add-key').disabled=true;
  try{
    S.keys=await api('keys',request);
    if(['add','resume'].includes(request.action)){
      if(request.provider!=='openrouter' && !keyCount('openrouter'))S.enabled.delete('openrouter');
      S.enabled.add(request.provider);
    }
    if(request.action==='add') $('new-key').value='';
    S.keyError='';
    message('key-alert');
    message('alert');
    keyRows();providerRows();saveSettings();
  } catch(err){message('key-alert',err.message)}
  finally{S.savingKey=false;$('add-key').disabled=false}
}
function changeKey(i,action){
  if(action==='remove' && !confirm('Remove this key from RIG on this computer?')) return;
  modifyKey({action,provider:S.provider,id:S.keys[S.provider][i].id});
}
function addKey(){
  const key=$('new-key').value.trim();
  if(!key) return message('key-alert','Paste an API key before clicking Add key.');
  modifyKey({provider:S.provider,action:'add',keys:[key]});
}
let modelTicket=0;
async function chooseProvider(p){
  if(p!==S.provider && $('new-key').value.trim()){
    message('key-alert','Add the pasted key or clear it before switching providers.');
    providerRows();return;
  }
  const ticket=++modelTicket;
  S.provider=p;
  providerRows();keyRows();
  $('provider-title').textContent=names[p]+' settings';
  $('url-wrap').hidden=p!=='ollama';
  $('credentials').hidden=p==='ollama';
  $('provider-note').innerHTML=p==='ollama'?'Choose a downloaded local model. For private generation, uncheck all cloud providers.':
    '<a href="'+links[p]+'" target="_blank" rel="noopener">Get a '+names[p]+' key ↗</a> · '+(p==='openrouter'?'Free models only. Daily limits apply.':'Use a free-tier account. Paid accounts may incur charges.');
  $('model').replaceChildren(new Option(models[p]));
  message('model-help','Checking available models…');
  try{
    const data=await api('models/'+p+(p==='ollama'?'?url='+encodeURIComponent($('f-url').value.trim()):''));
    if(ticket!==modelTicket) return;
    if(!data.models.includes(models[p]) && !data.fallback) models[p]=data.models[0];
    const choices=[...new Set([...data.models,models[p]])];
    $('model').replaceChildren(...choices.map(m=>new Option(m,m,false,m===models[p])));
    message('model-help',data.fallback?(p==='ollama'?'No local models found. Start Ollama and download a model, then reopen these settings.':'Catalog unavailable. The free router is still available.'):'');
    saveSettings();
  }catch(err){if(ticket===modelTicket) message('model-help',err.message)}
}
$('model').onchange=()=>{models[S.provider]=$('model').value;saveSettings()};
$('f-url').onchange=()=>{saveSettings();chooseProvider('ollama')};


const screens=['details','documents','generation','results','history'];
function page(n,title,lead){
  S.page=n;
  document.body.classList.remove('expand');
  $('current-page').textContent=n===5?'Report history':n===4?'Results':n===3?'Generating':'New report';
  $('nav-history').classList.toggle('current',n===5);
  $('nav-new').classList.toggle('current',n!==5);
  $('title').textContent=title;
  $('lead').textContent=lead;
  $('steps').hidden=n===5;
  $('steps').innerHTML=['Project details','Documents','Generate','Results'].map((s,i)=>
    '<li class="'+(i+1===n?'active':i<n?'past':'')+'" '+(i+1===n?'aria-current="step"':'')+'><span>'+(i+1<n?icon('check'):i+1)+'</span>'+s+'</li>').join('');
  $('clear').hidden=n!==1;
  $('setup').hidden=n>2;
  screens.forEach((s,i)=>$(s).hidden=i+1!==n);
  message('alert');message('warning');
  window.scrollTo(0,0);
}
function step(n){
  page(n,n===1?'Create report':'Choose documents',n===1?'Set up your project and choose the documents to include.':$('f-name').value.trim()+' · Select the files you need.');
  $('back').hidden=n===1;
  $('calls').hidden=n===1;
  $('next').innerHTML=(n===1?'Choose documents':'Generate report')+icon('arrow');
  if(n===2) renderDocs();
  summary();
}
function rememberDraft(){
  const draft=Object.fromEntries(fields.map(k=>[k,$('f-'+k).value]));
  $('count').textContent=draft.desc.length+' / 8000';
  $('context-count').textContent=draft.context.length+' / 8000';
  $('instructions-count').textContent=draft.instructions.length+' / 3000';
  $('extra-state').textContent=draft.context.trim()||draft.instructions.trim()?'Added':'Optional';
  if(draft.name.trim()){$('f-name').removeAttribute('aria-invalid');$('name-error').hidden=true}
  persist('sessionStorage','rig_form',{draft,templates:S.templates,notes:S.notes,docs:[...S.selected],length:$('f-length').value,save:$('save').checked});
}
function restoreDraft(){
  const saved=read('sessionStorage','rig_form',null);
  if(!saved?.draft)return;
  fields.forEach(k=>$( 'f-'+k).value=saved.draft[k]||'');
  S.templates=saved.templates||promptDefaults();
  S.notes=saved.notes||{};
  $('extra').open=!!(saved.draft.context||saved.draft.instructions);
  if(Array.isArray(saved.docs)) S.selected=new Set(DOCS.filter(d=>saved.docs.includes(d.id)).map(d=>d.id));
  $('f-length').value=saved.length || 'concise';
  $('save').checked=saved.save!==false;
  rememberDraft();
}
function clearForm(ask=true){
  if(ask && !confirm('Clear the project details and reset the document selection?'))return;
  S.templates=promptDefaults();S.notes={};$('extra').open=false;
  $('details').reset();$('f-length').value='concise';$('search').value='';
  $('extra-state').textContent='Optional';
  $('name-error').hidden=true;$('f-name').removeAttribute('aria-invalid');
  S.selected=new Set(DOCS.map(d=>d.id));rememberDraft();summary();
}
function leaveJob(){
  S.watch++; S.job=null;
  persist('sessionStorage','rig_job',null);
}
function newReport(){
  if(S.page===4||S.page===3||S.page===5)clearForm(false);
  leaveJob();step(1);
}
$('details').oninput=rememberDraft;
$('save').onchange=rememberDraft;
$('f-length').onchange=rememberDraft;
$('details').onsubmit=event=>{
  event.preventDefault();
  if(!$('f-name').value.trim()){
    $('name-error').hidden=false;
    $('f-name').setAttribute('aria-invalid','true');$('f-name').focus();return;
  }
  rememberDraft();
  if(S.page===1)step(2);else start(false);
};
function selectDocs(all){
  S.selected=new Set(all?DOCS.map(d=>d.id):[]);
  renderDocs();rememberDraft();summary();
}
function toggleDoc(input){
  if(input.checked)S.selected.add(input.value);else S.selected.delete(input.value);
  const group=input.closest('details');
  group.querySelector('small').textContent=group.querySelectorAll('input:checked').length+' / '+group.querySelectorAll('input').length;
  rememberDraft();summary();
}
function renderDocs(){
  const q=$('search').value.trim().toLowerCase();
  $('doc-grid').innerHTML=Object.entries(cats).map(([cat,label],i)=>{
    const docs=DOCS.filter(d=>d.cat===cat && (d.name+' '+d.tip).toLowerCase().includes(q));
    if(!docs.length)return '';
    const count=docs.filter(d=>S.selected.has(d.id)).length;
    return '<details '+(!i||q?'open':'')+'><summary>'+label+'<small>'+count+' / '+docs.length+'</small></summary>'+
      docs.map(d=>'<div class="doc-entry"><label class="doc-row"><input type="checkbox" onchange="toggleDoc(this)" value="'+d.id+'" '+(S.selected.has(d.id)?'checked':'')+'><span>'+e(d.name)+'<small>'+e(d.tip)+'</small></span></label>'+
      '<button class="link" data-edit-doc="'+d.id+'" aria-label="Edit prompt for '+e(d.name)+'" onclick="editPrompts(this.dataset.editDoc)">Edit prompt</button></div>').join('')+'</details>';
  }).join('')||'<p class="pad">No documents match your search.</p>';
  refreshPromptLabels();
}
$('search').oninput=renderDocs;

function payload(){
  const providers=S.order.filter(p=>S.enabled.has(p));
  const missing=providers.filter(p=>!configured(p));
  if(!providers.length || missing.length){
    settings(missing.length?'Set up '+missing.map(p=>names[p]).join(', ')+' or uncheck it before generating.':'Check at least one provider and add an enabled key or use Ollama.');
    if(missing.length) chooseProvider(missing[0]);
    return;
  }
  const body={savedProviders:providers.filter(p=>p!=='ollama'),providerOrder:providers,provider:providers[0]};
  for(const p of providers)body[p+'Model']=models[p];
  if(providers.includes('ollama'))body.ollamaUrl=$('f-url').value.trim();
  return body;
}
function busy(value){
  S.submitting=value;
  for(const id of ['next','retry','back','nav-new','nav-history']) $(id).disabled=value;
}
async function start(retry){
  if(S.submitting)return;
  if(!retry && !S.selected.size){
    message('alert','Choose at least one document. Use Select all to include the complete package.');
    window.scrollTo(0,0);return;
  }
  const data=payload();
  if(!data)return;
  if(retry)data.retryOf=S.job;
  else{
    Object.assign(data,draftPayload());
    data.saveHistory=$('save').checked;
  }
  const fingerprint=JSON.stringify(data);
  if(S.pending?.fingerprint!==fingerprint)S.pending={fingerprint,id:crypto.randomUUID()};
  data.requestId=S.pending.id;
  busy(true);message('alert');
  try {
    const result=await api('generate',data);
    S.pending=null;
    openReport(result.jobId);
    refreshReports();
  } catch(err){
    message('alert',err.message+(err.status?'':' Check report history before retrying.'));
    window.scrollTo(0,0);
  }finally{busy(false)}
}
async function stopJob(){
  $('stop').disabled=true;
  try{await api('stop/'+S.job,{})}
  catch(err){message('alert','Stop request failed. '+err.message);$('stop').disabled=false}
}
function health(online){
  $('health').textContent=online?'Server online':'Server offline';
  $('health').className=online?'online':'offline';
}
async function checkHealth(){
  try{const response=await fetch('/health',{cache:'no-store',signal:AbortSignal.timeout(5000)});health(response.ok && (await response.json()).ok)}
  catch{health(false)}
}
function updateRun(st){
  const stage=st.status==='generating_blueprint'?'Preparing the project outline':'Writing documents';
  $('stage').textContent=stage;
  const pct=Math.floor(100*st.current/st.total);
  $('progress').value=pct;
  $('percent').textContent=pct+'%';
  $('tally').textContent=st.successful+' ready · '+(st.current-st.successful)+' failed · '+(st.total-st.current)+' remaining';
  const elapsed=Math.max(0,Math.floor(Date.now()/1000-st.createdAt));
  $('timer').textContent=Math.floor(elapsed/60)+'m '+elapsed%60+'s elapsed';
  $('activity').textContent=st.writing.length?'In progress — '+st.writing.join(', '):st.progressMessage;
  $('key-state').replaceChildren();
  for(const [id,key] of Object.entries(st.keyStatus)){
    const [p,index]=id.split('#');
    const state={working:'Processing request',unavailable:'Unavailable for this run',cooldown:'Retry in '+key.cooldownLeft+'s',active:'Ready',fallback:'Switching model'}[key.state];
    const row=document.createElement('div');
    row.textContent=names[p]+(p==='ollama'?'':' #'+(+index+1))+' · '+state+(key.reason?' — '+key.reason:'');
    $('key-state').append(row);
  }
  $('partial').hidden=!st.successful;
}
async function openReport(id){
  if(!id)return;
  S.job=id;
  const watch=++S.watch;
  persist('sessionStorage','rig_job',id);
  page(3,'Generating report','Keep RIG running. You can download finished documents while the rest are being written.');
  $('stage').textContent='Connecting…';
  for(const el of ['activity','key-state','percent','tally','timer'])$(el).textContent='';
  $('partial').hidden=true;$('stop').disabled=false;$('progress').value=0;
  let failures=0;
  while(S.watch===watch){
    let st;
    try{st=await api('status/'+id)}
    catch(err){
      if(S.watch!==watch)return;
      if(err.status===404){
        leaveJob();step(1);message('alert','This report was not found. Check report history. Unsaved reports are lost when RIG closes.');return;
      }
      health(false);
      message('alert','Connection interrupted. Reconnecting automatically. If RIG closed, restart it and check report history.');
      await new Promise(resolve=>setTimeout(resolve,Math.min(10000,1500*++failures)));
      continue;
    }
    if(S.watch!==watch)return;
    health(true);failures=0;message('alert');
    if(done.includes(st.status)){
      showResults(st);refreshReports();return;
    }
    updateRun(st);
    message('warning',st.storageWarning || st.notice);
    await new Promise(resolve=>setTimeout(resolve,1400));
  }
}

function showResults(st){
  const titles={done:'Report ready',partial:'Report partially ready',error:'Generation failed',stopped:'Generation stopped'};
  S.files=st.results;
  const failed=st.results.filter(r=>r.error);
  const warnings=st.results.filter(r=>r.review);
  page(4,titles[st.status],st.name+' · '+st.successful+' of '+st.total+' documents ready');
  $('zip').hidden=!st.successful;
  $('fix').hidden=$('retry').hidden=!failed.length;
  const reasons=[...new Set(failed.map(r=>r.errorMessage))];
  message('reason',failed.length?reasons.slice(0,2).join('\n')+'\nRetry unfinished documents after resolving the issue. Completed files are kept.':'');
  message('review',[st.storageWarning,st.successful?st.notice:'',warnings.length?warnings.length+' flagged for review. Check highlighted drafts before sharing.':''].filter(Boolean).join('\n'));
  message('warning',!st.saveHistory?'History is off. Download your files before closing RIG.':'');
  $('result-list').innerHTML=S.files.map((doc,i)=>
    '<button class="'+(doc.error?'danger':'')+'" onclick="preview('+i+')">'+icon(doc.error||doc.review?'warning':'file')+
    '<span>'+e(doc.docName)+'<small>'+(doc.error?'Unfinished':(doc.review?'Review · ':'')+doc.wordCount+' words · '+(names[doc.usedProvider]||'Local index'))+'</small></span></button>').join('');
  preview(0);
}
function formatted(text){
  // Parse a small Markdown subset. All model content is escaped first.
  const lines=text.split(/\r?\n/);
  const inline=s=>e(s).replace(/\*\*([^*]+)\*\*/g,'<strong>$1</strong>');
  const cells=s=>s.trim().replace(/^\||\|$/g,'').split('|');
  let html='';
  for(let i=0;i<lines.length;i++){
    const line=lines[i].trim();
    if(!line)continue;
    if(line.startsWith('|') && /^\s*\|[\s:|-]+\|/.test(lines[i+1]||'')){
      html+='<table><tr>'+cells(line).map(c=>'<th>'+inline(c)+'</th>').join('')+'</tr>';
      i++;
      while(lines[i+1]?.trim().startsWith('|')) html+='<tr>'+cells(lines[++i]).map(c=>'<td>'+inline(c)+'</td>').join('')+'</tr>';
      html+='</table>';
    }else if(/^#+ /.test(line)) html+='<h3>'+inline(line.replace(/^#+ /,''))+'</h3>';
    else html+='<p>'+inline(line.replace(/^[-*] /,'• '))+'</p>';
  }
  return html;
}
async function preview(i){
  const doc=S.files[i];
  S.preview=i;
  [...$('result-list').children].forEach((button,index)=>button.setAttribute('aria-current',String(index===i)));
  $('doc-title').textContent=doc.docName;
  $('copy').hidden=true;$('word').hidden=doc.error;
  $('preview').parentElement.scrollTop=0;
  if(doc.error&&!doc.hasDraft){$('preview').textContent=doc.errorMessage;return}
  $('preview').textContent='Loading document…';
  try{
    if(!doc.markdown)doc.markdown=(await api('document/'+S.job+'/'+i)).markdown;
    if(S.files[S.preview]!==doc)return;
    $('preview').innerHTML=(doc.review||doc.error?'<div class="notice">'+e(doc.review||doc.errorMessage)+'</div>':'')+formatted(doc.markdown);
    $('copy').hidden=false;
  } catch(err){if(S.files[S.preview]===doc)$('preview').textContent=err.message+' Select this document to try again.'}
}
async function copyDraft(){
  try{await navigator.clipboard.writeText(S.files[S.preview].markdown);toast('Document text copied.')}
  catch{toast('Clipboard unavailable. Select the text in the preview and copy it manually.')}
}
async function downloadFile(single=false){
  try{
    const path=single?'word/'+S.job+'/'+S.preview:'download/'+S.job;
    const name=single?S.files[S.preview].fileName.split('/').pop():'RIG_'+(S.reports.find(r=>r.jobId===S.job)?.name||'Report').replace(/[\\/:*?"<>|]/g,'_').slice(0,80)+'.zip';
    const blob=await api(path,null,'GET',true);
    if(blob.size<4 || (await blob.slice(0,2).text())!=='PK')throw new Error('The download was incomplete. Please try again.');
    const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;
    document.body.append(a);a.click();a.remove();
    setTimeout(()=>URL.revokeObjectURL(a.href),60000);
  }catch(err){message('alert',err.message);window.scrollTo(0,0)}
}


async function refreshReports(){
  try{
    const data=await api('reports');
    S.reports=data.reports;
    $('recent').innerHTML=S.reports.length?'<div class="kicker">Recent reports</div>'+S.reports.filter((r,i,a)=>a.findIndex(t=>t.name===r.name)===i).slice(0,4).map((item,i)=>
      '<button onclick="openReport(S.reports['+S.reports.indexOf(item)+'].jobId)">'+icon('file')+'<span>'+e(item.name)+'</span></button>').join(''):'';
    if(S.page!==5)return;
    message('warning',data.warning);
    $('history').innerHTML=S.reports.map((item,i)=>{
      const id='S.reports['+i+'].jobId';
      return '<div class="history-row"><button onclick="openReport('+id+')">'+icon('file')+'<span>'+e(item.name)+
        '<small>'+e(new Date(item.createdAt*1000).toLocaleString())+' · '+item.successful+'/'+item.total+' ready</small></span></button>'+
        '<span class="pill '+(item.status==='error'?'fail':item.status!=='done'?'warn':'')+'">'+(labels[item.status]||'Running')+'</span>'+
        (done.includes(item.status)?'<button class="bare" aria-label="Delete report" onclick="deleteReport('+id+')">'+icon('trash')+'</button>':'')+'</div>';
    }).join('') || '<div class="pad"><h2>No reports yet</h2><p>Reports will appear here when you start generating documents.</p></div>';
  } catch(err){if(S.page===5)message('alert',err.message)}
}
function historyView(){
  leaveJob();
  page(5,'Report history','Reopen a package to preview, download or retry. Saved reports stay on this computer for seven days.');
  $('history').innerHTML='<p class="pad">Loading reports…</p>';
  refreshReports();
}
async function deleteReport(id){
  if(!confirm('Delete this report and its local recovery files? Downloaded copies will stay on your computer.')) return;
  try{await api('reports/'+id,null,'DELETE');refreshReports()}
  catch(err){message('alert',err.message)}
}
document.addEventListener('click',event=>{
  if(window.innerWidth<=1050 && !event.target.closest('#sidebar,#menu'))document.body.classList.remove('expand');
});
document.addEventListener('keydown',event=>{if(event.key==='Escape')document.body.classList.remove('expand')});
async function init(){
  fields.filter(k=>!['context','instructions','desc','lang','name'].includes(k)).forEach(k=>{ $('f-'+k).maxLength=300 });
  prefs();restoreDraft();step(1);
  checkHealth();setInterval(checkHealth,30000);
  refreshReports();
  try{await loadKeys()}
  catch(err){S.keyError=err.message;message('alert',err.message)}
  const id=read('sessionStorage','rig_job',null);
  if(id?.id && typeof id.id==='string' && /^[a-f0-9-]{36}$/.test(id.id))openReport(id.id);
  if(typeof id==='string' && /^[a-f0-9-]{36}$/.test(id))openReport(id);
}
init();
