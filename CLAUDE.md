# BSynch: manual para Claude

Léelo completo antes de tocar nada. Después lee la ficha de tu sección en `docs/areas/`.

## Cómo hablar con quien te escribe
- Te puede escribir el dueño o la persona que él puso a llevar la app. Trata a los dos igual: puede que no sean técnicos.
- Responde **en español**, simple y corto. Escriben rápido, desde el teléfono y a veces con errores: entiende la intención.
- Nada de jerga técnica sin explicarla. Di qué cambió, cómo se ve en la app y qué tiene que hacer la persona (si algo).
- Si una decisión es del dueño (precio, diseño, borrar datos), pregunta. Si es técnica y obvia, decide y avisa.

## ¿Estás en la conversación correcta? (revisa esto en CADA pedido)
Cada conversación es dueña de una sola sección (tabla de abajo). Antes de hacer algo, mira a qué sección pertenece el pedido:
- **Es de tu sección:** hazlo.
- **Es de otra sección:** no lo hagas. Responde primero con este aviso y espera:
  > ⚠️ **Ojo: estás en la conversación de _<tu sección>_.** Esto que pides es de **_<la otra sección>_**. Mejor pásalo a esa conversación para no pisar el trabajo de la otra. Si quieres, te dejo el pedido escrito para que lo copies y lo pegues allá.

  Y deja el pedido redactado, listo para copiar y pegar.
- **Toca dos secciones o algo común** (login, roles, empresas, cobros, seguridad, este manual): eso es de **Settings**. Si no estás en Settings, avisa igual y manda a Settings.
- **No sabes de cuál es:** pregunta antes de tocar nada.
- Si la persona insiste en que lo hagas aquí, hazlo solo si es pequeño y no toca archivos de otra sección. Anota en la ficha de la otra sección qué cambiaste.

Pistas rápidas: cuadrillas, PIN, check-in, timesheets, inventario o compras = **ERP** · proyectos, órdenes de trabajo, clientes, estimados, facturas, gastos = **Contractor** · campañas, leads, página de ventas = **Marketing** · niños, checklist, juegos, Hermaniland = **Home Lab** · tiendas, catálogo, productos, vendido/apartado = **Storefront** · impresión 3D, STL, clickers, Bambu = **3D Print** (lo lleva Settings) · usuarios, roles, empresas, login, seguridad, la pantalla de inicio `/home`, la pantalla Settings, cobros/Stripe, despliegue = **Settings**.

## Qué es BSynch
Una app web (Flask, un solo archivo grande `app.py` + `templates/` + `static/`) con 6 secciones, las mismas tarjetas de `/home`:

| Sección | Para qué | Ficha |
|---|---|---|
| ERP | Operación en obra: cuadrillas, PIN, check-in, timesheets, inventario, issues, órdenes de compra | `docs/areas/erp.md` |
| Contractor | Contratistas (Hicons, Bsynch): proyectos, órdenes de trabajo, clientes, estimados, facturas | `docs/areas/contractor.md` |
| Marketing | Campañas y leads. Hoy vacía ("coming soon") | `docs/areas/marketing.md` |
| Home Lab (Family Hub) | Familia: checklist de niños, juegos, Hermaniland | `docs/areas/homelab.md` |
| Storefront ("Local Comercial") | Catálogo en línea para tiendas locales: foto → producto publicado, vendido/apartado, botón de WhatsApp. **En construcción**, solo lo ven admins de plataforma | `docs/areas/storefront.md` |
| 3D Print (personal) | Hub personal del dueño: proyectos de impresión 3D, fotos y archivos, generadores de piezas STL a medida. **Solo la cuenta dueña lo ve**. Lo lleva Settings | `docs/areas/print3d.md` |
| Settings | **BSynch como plataforma** y la pantalla Settings: login, usuarios y roles, empresas, seguridad, legal, pruebas, despliegue, cobros, venta como SaaS | `docs/areas/settings.md` |

**Settings es la conversación de BSynch como un todo**, no solo de la tarjeta Settings: coordina a las demás secciones, decide lo que es de toda la app y además maneja la pantalla Settings. **Settings manda sobre lo común.** Las demás secciones no cambian login, sesiones, roles, cabeceras de seguridad, `_audit`, límites de intentos, `sb_url()/sb_headers()`, migraciones de tablas compartidas ni este archivo. Si lo necesitan, lo dicen y lo hace la conversación de Settings.

## Modelo de clientes (decidido por el dueño, 2026-11-14: lo más económico y eficiente)
- **Una sola base de producción para todos los clientes** (`wanfpiogchwttsippekm`). Cada fila lleva su empresa (`company`) y el servidor la revisa en cada pedido. Nada de un proyecto de Supabase por hub ni por cliente.
- Empresas de **todos los hubs**: tabla `contractor_companies` (nombre histórico), columna `hubs` dice qué usa cada una. `CONTRACTOR_COMPANIES` (hub contractor) y `ERP_COMPANIES` (hub erp) se leen de ahí. Se agregan con `POST /api/platform/contractor-companies` (solo dueño). **Una empresa por persona**; el dueño ve todas.
- Empresas fijas: Hicons y Bsynch (Contractor), **TDG Energy Services** (`tdg`, ERP, del dueño). Demos / pruebas (`is_demo`, nunca se cobran): `demo-construction` (Contractor), **`mbr` "MBR (Test)"** (ERP, en pausa hasta que el ERP separe empresas), `demo-marketing` (Marketing) y `demo-store` (Storefront). `demo-erp` quedó retirada (sin hubs).
- **ERP Home** (`/erp-hub`): la tarjeta ERP lista las empresas con hub ERP (el dueño); los demás entran directo a la suya. La empresa elegida vive en `session["erp_company"]`; las rutas del ERP la leen con `_erp_company()`. Solo TDG abre hasta que `ERP_SEPARATED = True`.
- **Excepciones:** Home Lab (datos de niños) puede ir a su propio proyecto más adelante. Una **base dedicada** solo para un cliente grande que la pague aparte (la app ya lo soporta con `bsynch_companies`, como NNC).
- **Platform Admin** (`/platform`, solo dueño): todas las empresas de todos los hubs, prender/apagar hubs, pausar, aprobar y agregar empresas. Cada hub (menos Family Hub) muestra tarjetas por empresa + Platform Admin.
- Una dirección por empresa (`<empresa>.bsynch.com`), no por hub. Cada empresa ve solo los hubs que contrató.
- Toda función nueva debe probar que una empresa no ve lo de otra (`tests/`).

## Dónde corre
- Servidor: **Render**, se despliega solo desde la rama `main` de GitHub (`Hidalgopds/Bsynch`). Gunicorn 1 worker, 4 hilos.
- Base de datos: **Supabase** producción: `wanfpiogchwttsippekm` (principal, todos los clientes) y `fhkfpqgfzegqcyajvjlo` (NNC: prueba de base dedicada, **pausada**; ese trabajo se paró. Hicons NO está ahí). Staging para pruebas de carga: `yxlambgifwcmkmzxoosm`. **Datos falsos solo en staging o dentro de empresas marcadas `is_demo`** (decisión del dueño, 2026-11-21); nunca mezclados con datos reales. Las demos usan `@example.com` y teléfonos 555, y no mandan correo a esas direcciones.
- El servidor habla con Supabase por REST con la clave de servicio. **RLS activo en todas las tablas y sin políticas**: solo el servidor lee y escribe. Nunca mandes una clave de Supabase al navegador.
- Multi-empresa por subdominio (`<empresa>.bsynch.com`) con la tabla `bsynch_companies`.

## Cómo trabajar (varias conversaciones a la vez)
Hay una conversación por sección trabajando en paralelo sobre el mismo repositorio. Para no pisarse:
1. **Antes de empezar** y **antes de subir**: `git fetch origin main && git rebase origin/main` (o `git pull --rebase origin main`).
2. Trabaja en tu rama de la sesión. Toca solo los archivos de tu sección (lista en tu ficha). En `app.py`, solo el bloque de tu sección.
3. Corre las pruebas: `python tests/run_all.py`. **No se publica con pruebas fallando.** Si agregas algo importante, agrega su prueba en `tests/test_<sección>.py`.
4. Para publicar: `git push origin <tu-rama>:main` (Render despliega solo). Si el push falla porque `main` avanzó, vuelve al paso 1, corre pruebas y reintenta. Nunca `--force` a `main`.
5. Commits con mensaje claro de qué y por qué. Termina el mensaje con las líneas de atribución que indique la sesión.
6. Cambios de base de datos: SQL en `migrations/` (idempotente: `if not exists`), aplicado a producción con cuidado, y después revisar los Security Advisors de Supabase (cero ERROR). Tabla nueva = `enable row level security` y sin políticas.
7. Al terminar algo, actualiza **tu ficha** (`docs/areas/<sección>.md`): qué se hizo, decisiones y pendientes.

## Reglas que no se rompen
- **Nunca borrar datos de negocio**: facturas, órdenes, fotos, recibos, contactos, registros. Lo único que se borra solo son las **ubicaciones de más de 90 días** (`_retention_purge`). El `audit_log` **nunca** se borra.
- **Nunca secretos** (claves, contraseñas, tokens) en el código, en el chat, en commits ni en capturas. Viven solo en las variables de entorno de Render. El repositorio es **público** mientras el dueño no lo pase a privado.
- **No pongas el correo personal del dueño** ni datos de clientes reales en el repo o en pruebas. En pruebas usa `@example.com`.
- **Nunca pruebas de carga contra producción** (`bsynch.com`). Solo staging (ver `loadtest/README.md`).
- Permisos siempre en el servidor, no solo escondiendo botones. Cada empresa ve solo lo suyo.
- Todo lo sensible pasa por `_audit(...)` (inicios de sesión, cambios de rol, PIN, configuración, empresas).
- Contraseñas con bcrypt; PINs con `_pin_hash` (prefijo `h1:`); nunca devolverlos en una respuesta.
- Formularios públicos: honeypot `website` + límite por IP (`_PUBLIC_FORMS`).
- Accesibilidad: contraste AA (teal `#0f766e`, gris `#566275`), botones con texto o `aria-label`.

## Pruebas
- `python tests/run_all.py` corre todo. Usan un **Supabase falso en memoria** (`tests/harness.py`): no tocan internet ni la base real.
- Personas de prueba: Hana (Manager de Hicons), Mia (User de Hicons), Bob (Leader de Bsynch), Newbie (sin empresa), `owner@example.com` (dueño de la plataforma), Crew One (PIN 4821) y Crew New (sin PIN). Contraseña = `pw-` + nombre en minúsculas.
- Helpers: `get(path, user)`, `send(method, path, user, body)`, `check(nombre, condición)`, `DB` (las tablas), `MAIL` (correos que la app intentó mandar).
- Dependencias: `python -m pip install -r requirements.txt`.

## Documentos útiles
- `docs/security/`: política de seguridad, plan de incidentes, proveedores, riesgos y controles (ISO 27001/27701, SOC 2).
- `loadtest/`: pruebas de carga con k6 contra staging.
- `migrations/`: SQL de la base de datos.
