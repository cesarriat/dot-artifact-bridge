# Copyable setup / Preparación copiable

Paste into a connected assistant, or create the tabs by hand:

> Create a new disposable Google Sheet with ONLY these five tabs, empty except row 1 headers. Control: key,value; Inbox: challenge,actor,receipt,payload_json; Review: challenge,decision,notes; Published: publication_seq,record_json; Feedback: challenge,actor,receipt,payload_json. Put `challenge` in Control!A5 and a fresh random 24-hex-character value in Control!B5. Use plain RAW values, no formulas. Do not change permissions automatically; report the link to me privately. No real data.

**Manual review / Revisión manual:** Read Inbox column D. Check that the candidate has the expected project, kind, ten distinct original exercises and no private or protected content. To approve, write the challenge and `approved` in Review yourself. Copy the entire candidate JSON into a new object with extra keys `status: "approved"`, `id: "manual-demo-<challenge>"`, `publication_seq: 1`. Paste as plain JSON into Published!B2 and `1` into A2. If rejected, do not copy to Published. The manual demonstration only publishes one pack; start a fresh workbook for another pack. The manual ID is not a SHA-256 hash or a real protocol ID. The deterministic Python adapter is the path for canonical records. Never use this procedure for sensitive data or trusted authorization.
