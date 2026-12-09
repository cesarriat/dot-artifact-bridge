"""Generate deterministic public vectors from the Python contract."""
import copy,json
from pathlib import Path
from dot_artifact_bridge.protocol import validate
ROOT=Path(__file__).resolve().parents[1]
pack=json.loads((ROOT/'examples/english-phrasal-pack.json').read_text())
arandu=json.loads((ROOT/'examples/candidate-arandu-demo.json').read_text())
variants=[('pack',pack),('arandu',arandu)]
other=copy.deepcopy(pack);other['origin']='different-origin';variants.append(('origin-dupe',other))
other=copy.deepcopy(pack);other['payload']['title']='Español — prueba 🌎';variants.append(('unicode',other))
other=copy.deepcopy(pack);other['source_url']=None;other['supersedes_id']=None;variants.append(('explicit-null',other))
other=copy.deepcopy(pack);other['source_url']='https://example.org/original';variants.append(('source-change',other))
summary={'schema_version':'0.3','project':'english-journey','kind':'session_summary','origin':'artifact','rights':{'basis':'original'},'payload':{'pack_id':validate(pack)[0],'correct':8,'total':10,'missed_verbs':['put off','wrap up']}}
variants.append(('feedback',summary))
legacy=copy.deepcopy(summary);del legacy['payload']['missed_verbs'];variants.append(('legacy-feedback',legacy))
data=[{'name':name,'candidate':c,'sha256':validate(c)[0]} for name,c in variants]
(ROOT/'kit/vectors.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
