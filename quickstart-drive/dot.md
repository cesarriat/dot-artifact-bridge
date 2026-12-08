# Dot — copyable prompt / prompt copiable

> Open my disposable test spreadsheet [YOUR SHEET URL] using your authorized Google Sheets connector. Read Control!B5 and confirm the expected challenge [CHALLENGE]. Generate ten distinct workplace English phrasal verbs, each with original example, original gap exercise and answer, and Spanish meaning. Do not copy any exam/book. Create a JSON object with schema_version "0.3", project "english-journey", kind "phrasal_pack", origin "dot-demo", rights {"basis":"original"}, and payload {"title":"Workplace English demo","items":[...]}, each item having verb, meaning_es, example, exercise, answer. Append exactly one RAW row to Inbox: challenge, "Dot", "candidate_pending", compact JSON. Do not approve, publish, edit Review or modify any other rows. Read back the row and confirm, or report the precise tool error. Do not schedule tasks yet.

After Artifact import:

> Read Feedback for the current Control!B5 challenge. Verify the actual Claude Artifact receipt and append one new row with the same challenge, actor "Dot", receipt "artifact_feedback_read_ok", and its unchanged payload_json. Read back the exact new row. Do not invent any receipts.
