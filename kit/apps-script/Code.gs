/** @OnlyCurrentDoc */
// Dot Artifact Bridge: private personal sheet. No external network calls.
const HEADERS = {
  Inbox: ['challenge','actor','receipt','payload_json'],
  Review: ['id','project','kind','status','candidate_json','note'],
  Published: ['publication_seq','record_json'],
  Feedback: ['challenge','actor','receipt','payload_json'],
  Control: ['key','value']
};
function requireThat(ok, message) { if (!ok) throw Error(message); }
function textValue(v,n) {
  requireThat(typeof v === 'string' && v.trim() && Array.from(v).length<=n && !/[\uD800-\uDFFF]/u.test(v), 'invalid text');
}
function fields(v,required,optional=[]) {
  requireThat(v && typeof v==='object' && !Array.isArray(v) &&
    required.every(k=>Object.prototype.hasOwnProperty.call(v,k)) &&
    Object.keys(v).every(k=>required.includes(k)||optional.includes(k)), 'missing or unknown fields');
}
function canonical(v) {
  if (Array.isArray(v)) return '['+v.map(canonical).join(',')+']';
  if (v!==null && typeof v==='object') return '{'+Object.keys(v).sort().map(k=>JSON.stringify(k)+':'+canonical(v[k])).join(',')+'}';
  requireThat(v===null || ['string','boolean'].includes(typeof v) || Number.isSafeInteger(v),'unsupported primitive');
  return JSON.stringify(v);
}
function bytes(s) { return Utilities.newBlob(s).getBytes().length; }
function hash(s) {
  return Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256,s,Utilities.Charset.UTF_8)
    .map(b=>('0'+((b+256)%256).toString(16)).slice(-2)).join('');
}
// Detect repeated object keys before JSON.parse can silently discard them.
function parseStrict(s) {
  requireThat(typeof s==='string' && bytes(s)<=32000,'invalid JSON size');
  let i=0; const ws=()=>{while(i<s.length && /[\x20\t\r\n]/.test(s[i]))i++;};
  function quoted(){ws(); requireThat(s[i]==='"','expected string'); const start=i++; while(i<s.length){if(s[i]==='\\'){i+=2;continue;}if(s[i++]==='"')return JSON.parse(s.slice(start,i));}throw Error('unclosed string');}
  function token(depth=0){requireThat(depth<=30,'JSON nesting limit');ws();
    if(s[i]==='{'){i++;ws();const keys=new Set();if(s[i]==='}'){i++;return;}while(true){const k=quoted();requireThat(!keys.has(k),'duplicate JSON key');keys.add(k);ws();requireThat(s[i++]===':','expected colon');token(depth+1);ws();const c=s[i++];if(c==='}')return;requireThat(c===',','expected comma');}}
    else if(s[i]==='['){i++;ws();if(s[i]===']'){i++;return;}while(true){token(depth+1);ws();const c=s[i++];if(c===']')return;requireThat(c===',','expected comma');}}
    else if(s[i]==='"')quoted();
    else {const start=i;while(i<s.length&&!/[\s,}\]]/.test(s[i]))i++;requireThat(i>start,'expected value');JSON.parse(s.slice(start,i));}
  }
  token();ws();requireThat(i===s.length,'trailing data');return JSON.parse(s);
}
function https(v){textValue(v,2000);requireThat(/^https:\/\/[A-Za-z0-9.-]+(?::[0-9]+)?(?:[/?#][^\s]*)?$/.test(v),'HTTPS URL required (ASCII host)');}
function validate(c){
  fields(c,['schema_version','project','kind','origin','payload','rights'],['source_url','supersedes_id']);
  requireThat(c.schema_version==='0.3','schema version');
  [c.project,c.kind,c.origin].forEach(v=>textValue(v,100));
  fields(c.rights,['basis'],['reference']);
  requireThat(['original','public_domain','licensed','synthetic'].includes(c.rights.basis),'rights basis');
  if(c.rights.reference!=null)textValue(c.rights.reference,2000);
  if(['public_domain','licensed'].includes(c.rights.basis)){https(c.rights.reference);https(c.source_url);}
  if(c.source_url!=null)https(c.source_url);
  if(c.supersedes_id!=null)textValue(c.supersedes_id,64);
  const p=c.payload;
  if(c.project==='english-journey'&&c.kind==='phrasal_pack'){
    fields(p,['title','items']);textValue(p.title,500);
    requireThat(Array.isArray(p.items)&&p.items.length>=1&&p.items.length<=10,'pack length');
    const seen=new Set();p.items.forEach(x=>{fields(x,['verb','meaning_es','example','exercise','answer']);Object.values(x).forEach(v=>textValue(v,1000));
      requireThat(/^[a-zA-Z -]+$/.test(x.verb.trim()),'ASCII verb required in Sheets adapter');
      const v=x.verb.trim().toLowerCase();requireThat(!seen.has(v),'duplicate verb');seen.add(v);});
  }else if(c.project==='english-journey'&&c.kind==='session_summary'){
    fields(p,['pack_id','correct','total'],['missed_verbs']);textValue(p.pack_id,64);
    requireThat(Number.isSafeInteger(p.correct)&&Number.isSafeInteger(p.total)&&p.correct>=0&&p.correct<=p.total&&p.total>=1&&p.total<=10,'invalid score');
    if(Object.prototype.hasOwnProperty.call(p,'missed_verbs')){
      requireThat(Array.isArray(p.missed_verbs)&&p.missed_verbs.length===p.total-p.correct,'missed count');
      const seen=new Set();p.missed_verbs.forEach(v=>{textValue(v,1000);requireThat(/^[a-zA-Z -]+$/.test(v.trim()),'ASCII verb required');const k=v.trim().toLowerCase();requireThat(!seen.has(k),'duplicate missed verb');seen.add(k);});
    }
  }else if(c.project==='arandu'&&c.kind==='legal_fixture'){
    fields(p,['title','document_ref','evidence','synthetic']);
    requireThat(p.synthetic===true&&c.rights.basis==='synthetic','synthetic only');
    [p.title,p.document_ref,p.evidence].forEach(v=>textValue(v,2000));
  }else throw Error('unsupported project/kind');
  requireThat(bytes(canonical(c))<=32000,'record too large');
  const identity={schema_version:c.schema_version,project:c.project,kind:c.kind,payload:c.payload,rights:c.rights,source_url:c.source_url??null,supersedes_id:c.supersedes_id??null};
  return hash(canonical(identity));
}
function validateReferences(c,byId){
  if(c.supersedes_id){const prev=byId.get(c.supersedes_id);requireThat(prev&&prev.project===c.project&&prev.kind===c.kind,'invalid supersedes reference');}
  if(c.kind==='session_summary'){const p=c.payload, prev=byId.get(p.pack_id);
    requireThat(prev&&prev.project===c.project&&prev.kind==='phrasal_pack'&&prev.payload.items.length===p.total,'feedback reference/size');
    const known=new Set(prev.payload.items.map(x=>x.verb.trim().toLowerCase()));
    requireThat((p.missed_verbs||[]).every(v=>known.has(v.trim().toLowerCase())),'missed verb not in pack');}
}
function candidateFromRecord(r){const c={};['schema_version','project','kind','origin','payload','rights','source_url','supersedes_id'].forEach(k=>{if(Object.prototype.hasOwnProperty.call(r,k))c[k]=r[k];});return c;}
function onOpen(){SpreadsheetApp.getUi().createMenu('Bridge').addItem('Setup tabs','setup').addItem('Stage pending inputs','stage').addItem('Approve selected Review row','approveSelected').addItem('Reject selected Review row','rejectSelected').addToUi();}
function setup(){const ss=SpreadsheetApp.getActiveSpreadsheet();Object.entries(HEADERS).forEach(([name,header])=>{
  const sh=ss.getSheetByName(name)||ss.insertSheet(name);
  if(sh.getLastRow()===0){sh.getRange(1,1,1,header.length).setValues([header]);sh.setFrozenRows(1);}
  else requireThat(JSON.stringify(sh.getRange(1,1,1,header.length).getValues()[0])===JSON.stringify(header),'Conflicting headers: '+name);
});
const ctrl=ss.getSheetByName('Control');if(ctrl.getRange('A5').getValue()==='')ctrl.getRange('A5:B5').setValues([['challenge',Utilities.getUuid()]]);
onOpen();}
function rows(sh){const last=sh.getLastRow();return last<2?[]:sh.getRange(2,1,last-1,sh.getLastColumn()).getValues();}
function publishedIndex(ss){const byId=new Map();let max=0;rows(ss.getSheetByName('Published')).forEach(([seq,raw])=>{
  requireThat(Number.isSafeInteger(seq)&&seq>max,'invalid publication sequence');const r=JSON.parse(raw);const c=candidateFromRecord(r);
  requireThat(r.status==='approved'&&r.publication_seq===seq&&r.id===validate(c)&&r.content_hash===r.id&&!byId.has(r.id),'invalid published record');
  byId.set(r.id,r);max=seq;});return {byId,max};}
function withLock(fn){const lock=LockService.getDocumentLock();lock.waitLock(10000);try{return fn();}finally{lock.releaseLock();}}
function stage(){const result=withLock(()=>{const ss=SpreadsheetApp.getActiveSpreadsheet(),review=ss.getSheetByName('Review'), index=publishedIndex(ss);
  const known=new Set(rows(review).map(r=>r[0]));let added=0,invalid=0;
  ['Inbox','Feedback'].forEach(name=>rows(ss.getSheetByName(name)).forEach(([challenge,actor,receipt,raw])=>{
    if(receipt!==(name==='Inbox'?'candidate_pending':'session_summary_pending'))return;
    try{const c=parseStrict(raw),id=validate(c);requireThat(name==='Inbox'?c.kind!=='session_summary':c.kind==='session_summary','wrong input tab');validateReferences(c,index.byId);
      if(known.has(id)||index.byId.has(id))return;
      review.appendRow([id,c.project,c.kind,'pending',canonical(c),'']);known.add(id);added++;
    }catch(e){invalid++;}
  }));return {added,invalid};});SpreadsheetApp.getUi().alert('Staged '+result.added+'; invalid inputs skipped: '+result.invalid+'. No approval occurred.');}
function selectedReview(){const ss=SpreadsheetApp.getActiveSpreadsheet(),sheet=ss.getActiveSheet(),row=sheet.getActiveRange().getRow();
  requireThat(sheet.getName()==='Review'&&row>1,'Select a Review candidate row');const r=sheet.getRange(row,1,1,6).getValues()[0];requireThat(r[3]==='pending','not pending');return {ss,sheet,row,r};}
function approveSelected(){decideSelected(true);}
function rejectSelected(){decideSelected(false);}
function decideSelected(approve){const x=selectedReview();const c=parseStrict(x.r[4]);requireThat(validate(c)===x.r[0],'changed snapshot');
  const ui=SpreadsheetApp.getUi();if(ui.alert((approve?'Approve':'Reject')+' exact candidate '+x.r[0],canonical(c),ui.ButtonSet.YES_NO)!==ui.Button.YES)return;
  withLock(()=>{const current=x.sheet.getRange(x.row,1,1,6).getValues()[0];requireThat(JSON.stringify(current)===JSON.stringify(x.r),'row changed; review again');
    const index=publishedIndex(x.ss);validateReferences(c,index.byId);
    if(approve){if(!index.byId.has(x.r[0])){
      const now=new Date().toISOString(),seq=index.max+1,id=x.r[0];
      const record={...c,id,content_hash:id,ingest_seq:x.row-1,publication_seq:seq,status:'approved',submitted_by:'sheet-input',reviewed_by:'sheet-ui-operator',created_at:now,reviewed_at:now};
      x.ss.getSheetByName('Published').appendRow([seq,canonical(record)]);SpreadsheetApp.flush();
    }x.sheet.getRange(x.row,4).setValue('approved');}
    else{requireThat(!index.byId.has(x.r[0]),'already published');x.sheet.getRange(x.row,4).setValue('rejected');}
  });}
