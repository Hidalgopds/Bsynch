# 3D Print (hub personal del dueño)

Hub creado el 2026-12-03 a pedido del dueño ("personal y ya"). **Solo lo ve la cuenta dueña de la plataforma** (`_is_platform_owner()`): ni admins de plataforma, ni clientes, ni demos. Por ahora lo lleva la conversación de **Settings** (no tiene conversación propia).

## Qué hace
- **Proyectos**: uno por cosa a imprimir, con nombre, notas y la medida que mejor encajó en la impresora (`fit`: hueco y cruz). Se archivan; no se borran.
- **Fotos y archivos** por proyecto: JPG, PNG, WEBP, STL, 3MF, OBJ, STEP, SCAD, PDF, TXT. Hasta 25 MB cada uno. Van al bucket privado `print3d` de Storage; el servidor los entrega después de revisar que es el dueño (las fotos se ven en la página, los modelos se descargan).
- **Generador: clicker para switches MX** (3 pines, vástago en cruz, como los azules "clicky"). Hace prueba de ajuste, cuerpo de 1 a 6 botones (con o sin argolla de llavero) y tapa. Medidas estándar MX: hueco 14.0 (+ tolerancia), placa 1.5, separación 19.05. Sale en STL binario, ya acostado para imprimir, y se puede guardar en el proyecto o descargar directo.

## Archivos
- `app.py`, bloque "3D Print hub": rutas `/print3d`, `/api/print3d/projects`, `/api/print3d/projects/<id>` (PATCH), `/api/print3d/projects/<id>/files`, `/api/print3d/files/<id>`, `/api/print3d/generate/clicker`. Motor 3D: `manifold3d` (en `requirements.txt`), importado solo al generar.
- `templates/print3d.html` (colores claros fijos).
- Tarjeta en `/home` (solo dueño, vía `preview` de `/api/me/hubs`) y en la barra lateral de admins (`_ADMIN_RAIL`, entrada `owner: True`).
- `migrations/print3d.sql` (APLICADA en producción): tablas `print3d_projects`, `print3d_files` (RLS activo, sin políticas) y bucket privado `print3d`.
- Pruebas: `tests/test_print3d.py`.

## Decisiones
- Personal primero; venderlo sería otro producto y va después de Contractor.
- Honestidad: foto → archivo exacto no funciona (una foto no trae medidas). Las fotos sirven de referencia; las piezas exactas salen de medidas y de una pieza de prueba.
- Impresora del dueño: Bambu Lab P2S. Abrir los STL en Bambu Studio.

## Pendientes / ideas
- [ ] Más generadores con opciones: caja con tapa, gancho, soporte, llavero con texto, organizador.
- [ ] Registro de impresiones: filamento, tiempo, costo.
- [ ] Vista 3D del STL en la página (hoy se descarga y se ve en Bambu Studio).
- [ ] "Descríbelo y te lo hago": generar piezas con IA a partir de una descripción y medidas (necesita la clave de Anthropic en Render).
