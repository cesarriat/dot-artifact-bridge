# Continuidad del proyecto

Para retomar el trabajo, consultá [STATUS.md](STATUS.md) y los cambios posteriores en Git. Al completar una etapa, registrá el resultado y su evidencia en STATUS.md. El plan técnico está en [docs/DISTRIBUTION.md](docs/DISTRIBUTION.md).

## Inicio compartido para Claude, ChatGPT y Codex

Seguí [START-HERE](START-HERE.md) y [Cuentas y permisos](docs/ASSISTED.md#cuentas) en el idioma del usuario. Si falta el objetivo, preguntá qué proyecto quiere conectar y qué espera que haga. Si ya lo dijo, continuá en esta sesión. Antes de instalar, consultá `bridge_status` si es posible y reutilizá el buzón existente. Distinguí la cuenta del Dot, el perfil con acceso al navegador y la cuenta del Artifact. Un recurso invisible puede estar en otra sesión. Pedí solo el permiso faltante. Para instalar usá el manifiesto estable en el equipo autorizado. Respetá las protecciones. Nunca solicites claves, capturas ni salidas técnicas. Solo la persona aprueba.

## Cierre de cambios

- Al empezar, compará el estado del clon, la rama y el commit con GitHub. Conservá los cambios de otras sesiones. Frená ante conflictos y revisá la diferencia antes de integrar.
- Antes de tocar código, escribí el criterio en la especificación y una prueba de éxito, error y borde. Conservá cada prueba y registrá función, criterio, riesgo y archivos. Sumala al control de cierre.
- Registrá inicio, fin o error con función, archivo, línea y causa segura. Excluí valores privados. Revisá el recorrido antes de corregir.
- En cada cambio ejecutá `python scripts/cierre.py`. Si falla, corregí la causa. En pantalla verificá controles y acciones, legibilidad, contraste y solapamiento a 1440, 768 y 390 px.
- Para cerrar, actualizá estado, memoria, bitácora y matriz. Anotá qué quedó sin probar y verificá el commit de revisión. No publiques en producción sin autorización.
