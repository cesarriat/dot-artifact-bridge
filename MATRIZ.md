# QA de decisiones de Bridge Projects

Generada por `python scripts/qa_decisions.py`. Los resultados de cada ejecución quedan en `qa/flags.json`.

| Función | Riesgo | Criterio | Pruebas |
|---|---|---|---|
| Flags privados por etapa | Alto | Registrar función, etapa y tipo de error sin valores ni mensajes privados. | [2](tests/test_decision_flags.py) |
| Historial local y contadores | Alto | Ambas decisiones, fechas, aislamiento y totales sin truncamiento. | [3](tests/test_decision_history.py) |
| Consultar el estado por ID | Alto | El emisor obtiene un recibo acotado al proyecto sin exponer el contenido ni publicar. | [4](tests/test_record_status.py) |
| Ventana de decisiones | Alto | No mezclar proyectos ni permitir otra decisión desde el historial. Mantener ambos idiomas. | [2](review-ui/tests/test_decision_view.py) |
| Demo de presupuesto | Alto | Aislar la base real y mostrar íntegros los dos importes en ambos idiomas. | [2](review-ui/tests/test_budget_demo.py) |
