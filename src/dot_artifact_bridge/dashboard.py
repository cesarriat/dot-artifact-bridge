"""Read-only dashboard for the localhost demo; not an authenticated admin UI."""
from contextlib import closing
from html import escape
from dot_artifact_bridge.automation import PROJECT, eligibility

def render_dashboard(store):
    with closing(store.connect()) as db:
        rows = db.execute("SELECT project,status,count(*) AS n FROM records GROUP BY project,status ORDER BY project,status").fetchall()
    pending = store.pending(PROJECT, limit=100)
    eligible = sum(eligibility(r) is None for r in pending)
    exceptions = len(pending) - eligible
    body = "".join(f"<tr><td>{escape(r['project'])}</td><td>{escape(r['status'])}</td><td>{r['n']}</td></tr>" for r in rows)
    details = "".join(f"<li>{escape(r['kind'])} · {escape(r['id'][:12])} · {escape(reason)}</li>" for r in pending if (reason := eligibility(r)) is not None)
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bridge operations · localhost</title><style>
body{{font:16px system-ui,sans-serif;background:#f6f7fb;color:#18202c;margin:0}}main{{max-width:960px;margin:auto;padding:24px}}h1{{font-size:32px;margin-bottom:6px}}.sub{{color:#526071}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px}}section,article{{background:white;border:1px solid #dce0e8;border-radius:12px;padding:18px;margin:16px 0}}strong{{display:block;font-size:32px}}table{{width:100%;border-collapse:collapse}}td,th{{text-align:left;padding:12px;border-bottom:1px solid #ddd}}li{{margin:9px 0}}a{{color:#175cd3}}.warning{{border-left:4px solid #b7791f}}
</style><main><h1>Bridge operations</h1><p class="sub">Local prototype · read-only overview · <a href="/dashboard">Refresh</a></p>
<section class="warning">No authenticated remote connection or autonomous vendor execution. Policy preview only; actual activation is an explicit CLI opt-in.</section>
<div class="grid"><article><strong>{len(pending)}</strong>English candidates previewed (max 100)</article><article><strong>{eligible}</strong>Structurally eligible in preview</article><article><strong>{exceptions}</strong>Exceptions in preview</article></div>
<section><h2>All project counts</h2><table><thead><tr><th>Project</th><th>Status</th><th>Records</th></tr></thead><tbody>{body}</tbody></table></section>
<section><h2>Exceptions to review</h2><ul>{details or '<li>No exceptions in this preview.</li>'}</ul><p>Preview is not approval. The worker revalidates under a transaction. Legal records remain outside the automatic policy.</p></section></main></html>"""
