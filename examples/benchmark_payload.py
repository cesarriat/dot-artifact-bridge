"""Reproducible synthetic JSON payload comparison. Not a token or billing benchmark."""
import json, tempfile
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import bridge

def size(value):
    return len(json.dumps(value,ensure_ascii=False,separators=(',',':')).encode('utf-8'))

with tempfile.TemporaryDirectory() as temp:
    bridge.DB=str(Path(temp)/'demo.sqlite3')
    items=[bridge.Candidate(title=f'Synthetic record {i}', source_url=f'https://example.org/{i}', evidence='Synthetic evidence. '*400, document_ref=f'DEMO-{i}') for i in range(20)]
    bridge.submit_batch(items)
    full=size(bridge.list_rows('PENDING',20))
    summary=size(bridge.summaries('PENDING',20))
    print(json.dumps({'records':20,'evidence_characters_per_record':len(items[0].evidence),'full_json_bytes':full,'compact_json_bytes':summary,'reduction_pct':round(100*(1-summary/full),2)},indent=2))
