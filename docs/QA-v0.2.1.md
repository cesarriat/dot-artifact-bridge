# QA / Auditoría v0.2.1 — 2026-12-08

- Retrieved the published source and ran its integration suite before editing: passed.
- Reject whitespace-only title, evidence, document reference and review note; strip leading/trailing whitespace before canonical exact-payload dedupe. Tests cover HTTP 422 and pending GET 404.
- Added the synthetic Arandu fixture to the existing integration test; it is invisible before independent simulated approval and retrievable by ID after approval.
- Re-ran `python -m unittest discover -s tests -v`: one end-to-end test, many assertions, passed. `python -m compileall -q bridge.py tests`: passed.
- Tested direct dependencies: MCP 1.29.0, FastAPI 0.141.1, Uvicorn 0.52.1, HTTPX 0.28.1, Pydantic 2.13.4, Python 3.12.16. Direct dependencies are pinned; this is not a complete transitive lockfile.
- Checked relative file references in both READMEs and both economics documents against the repository tree: no missing targets. External services and heading fragments are not all tested.
- Scope limits: no vendor accounts, deployment, credentials, production authentication, multi-project RBAC, legal source validation, automated scraping, security penetration test, uptime or real costs measured. This is a localhost-only proof of concept using simulated roles. Do not expose it publicly.

ES: se revisó el código público y sus dos README, se corrigió validación de campos vacíos, se añadió una prueba con datos ficticios y se verificó la suite. No se afirma que Dot o Artifact estén conectados, ni que el proyecto esté listo para producción. La arquitectura multiproyecto v0.3 sigue siendo una especificación.
