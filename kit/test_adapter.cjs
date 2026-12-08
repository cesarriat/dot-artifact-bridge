const fs=require('node:fs'),vm=require('node:vm'),crypto=require('node:crypto'),assert=require('node:assert/strict'),path=require('node:path');
const context=vm.createContext({Utilities:{newBlob:s=>({getBytes:()=>Buffer.from(s)}),computeDigest:(_alg,s)=>Array.from(crypto.createHash('sha256').update(s).digest(),v=>v>127?v-256:v),DigestAlgorithm:{SHA_256:1},Charset:{UTF_8:1}}});
vm.runInContext(fs.readFileSync(path.join(__dirname,'apps-script/Code.gs'),'utf8'),context);
const vectors=JSON.parse(fs.readFileSync(path.join(__dirname,'vectors.json'),'utf8'));
for(const v of vectors)assert.equal(context.validate(v.candidate),v.sha256,v.name);
const pack=vectors[0],summary=vectors.find(v=>v.name==='feedback');
const index=new Map([[pack.sha256,pack.candidate]]);
context.validateReferences(summary.candidate,index);
assert.throws(()=>context.validateReferences(summary.candidate,new Map()));
let bad=structuredClone(summary.candidate);bad.payload.missed_verbs=['unknown','wrap up'];assert.throws(()=>context.validateReferences(bad,index));
bad=structuredClone(summary.candidate);bad.payload.missed_verbs=['put off'];assert.throws(()=>context.validate(bad));
bad=structuredClone(pack.candidate);bad.status='approved';assert.throws(()=>context.validate(bad));
assert.throws(()=>context.parseStrict('{"a":1,"a":2}'));
assert.throws(()=>context.parseStrict('{"a":1,"\\u0061":2}'));
assert.equal(context.validate(context.parseStrict(JSON.stringify(pack.candidate))),pack.sha256);
assert.equal(vectors[0].sha256,vectors[2].sha256);
assert.equal(vectors[0].sha256,vectors[4].sha256);
console.log('8 Python hash vectors + 9 adapter checks passed');
// Simulate the Apps Script spreadsheet surface: no claims about Google runtime.
class Range {
  constructor(sheet,row,col,n=1,m=1){Object.assign(this,{sheet,row,col,n,m});}
  getValues(){return Array.from({length:this.n},(_,i)=>Array.from({length:this.m},(_,j)=>this.sheet.data[this.row+i-1]?.[this.col+j-1]??''));}
  setValues(values){values.forEach((r,i)=>r.forEach((v,j)=>{const dest=this.sheet.data[this.row+i-1]??(this.sheet.data[this.row+i-1]=[]);dest[this.col+j-1]=v;}));return this;}
  getValue(){return this.getValues()[0][0];}
  setValue(v){return this.setValues([[v]]);}
  getRow(){return this.row;}
}
class Sheet{
  constructor(name){this.name=name;this.data=[];this.active=2;}
  getName(){return this.name;}
  getLastRow(){return this.data.length;}
  getLastColumn(){return Math.max(0,...this.data.map(r=>r?.length||0));}
  getRange(r,c,n,m){if(r==='A5')return new Range(this,5,1);if(r==='A5:B5')return new Range(this,5,1,1,2);return new Range(this,r,c,n,m);}
  getActiveRange(){return this.getRange(this.active,1);}
  setFrozenRows(){}
  appendRow(r){this.data.push(r);}
}
const sheets=new Map();
const ss={getSheetByName:n=>sheets.get(n),insertSheet:n=>{const s=new Sheet(n);sheets.set(n,s);return s;},getActiveSheet:()=>sheets.get('Review')};
const ui={ButtonSet:{YES_NO:1},Button:{YES:1},createMenu:()=>({addItem(){return this;},addToUi(){}}),alert:()=>1};
context.Utilities.getUuid=()=> 'test-challenge';
context.SpreadsheetApp={getActiveSpreadsheet:()=>ss,getUi:()=>ui,flush(){}};
context.LockService={getDocumentLock:()=>({waitLock(){},releaseLock(){}})};
context.setup();context.setup();
const inbox=sheets.get('Inbox'),review=sheets.get('Review'),published=sheets.get('Published'),feedback=sheets.get('Feedback');
inbox.appendRow(['test-challenge','producer','candidate_pending',JSON.stringify(pack.candidate)]);
inbox.appendRow(['test-challenge','producer','candidate_pending',JSON.stringify(pack.candidate)]);
inbox.appendRow(['test-challenge','producer','candidate_pending',JSON.stringify({...pack.candidate,status:'approved'})]);
context.stage();assert.equal(review.getLastRow(),2);assert.equal(published.getLastRow(),1);
context.approveSelected();assert.equal(published.getLastRow(),2);assert.equal(review.data[1][3],'approved');
assert.equal(JSON.parse(published.data[1][1]).id,pack.sha256);
context.stage();assert.equal(review.getLastRow(),2);
feedback.appendRow(['test-challenge','consumer','session_summary_pending',JSON.stringify(summary.candidate)]);
context.stage();assert.equal(review.getLastRow(),3);assert.equal(published.getLastRow(),2);
review.active=3;context.approveSelected();assert.equal(published.getLastRow(),3);
assert.equal(JSON.parse(published.data[2][1]).payload.correct,8);
console.log('Mock Sheet setup → pending → human approval → feedback → approval passed (not a live Google test)');
