"""Offline reproducible demo: simulated reviewer, no vendor products or APIs."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from dot_artifact_bridge.protocol import SQLiteStore, import_rows, export_rows

with TemporaryDirectory() as directory:
    store = SQLiteStore(Path(directory) / 'demo.db')
    fixture = Path(__file__).with_name('english-phrasal-pack.json').read_text(encoding="utf-8")
    candidate, = import_rows(store, [json.dumps(json.loads(fixture))], 'demo-dot')
    assert not store.published('english-journey')
    print('1. Pending; learner sees 0 records')
    approved = store.review(candidate['id'], True, 'demo-human')
    seq, raw = export_rows(store, 'english-journey')[0]
    record = json.loads(raw)
    assert record['id'] == approved['id'] and seq == 1
    assert len(record['payload']['items']) == 10
    print(f'2. Simulated independent review; sequence {seq}, 10 exercises')
    print('3. Example receipt:', json.dumps({'id': record['id'], 'publication_seq': seq, 'exercises_imported': 10}))
    assert not store.published('english-journey', after=seq)
    assert store.submit(json.loads(fixture), 'demo-dot')['id'] == record['id']
    print('4. Cursor and duplicate checks passed. No live connector calls.')
