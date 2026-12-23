# Ficha: Marketing

Campañas, leads y herramientas de crecimiento. Hoy tiene: landing pública `/marketing` (EN/ES) con formulario de leads, y la lista de leads en `/marketing-hub` (solo dueño de plataforma). Campañas: pendiente.

## Qué le pertenece
- Página: `/marketing-hub` (`templates/marketing-hub.html`).
- Todo lo nuevo de marketing: usar rutas `/marketing/*` y `/api/marketing/*`, plantillas `marketing-*.html`, tablas `marketing_*`.
- Pruebas: `tests/test_marketing.py` cuando haya funciones.

## Ideas ya conversadas (por decidir con el dueño)
- Landing de ventas de BSynch para contratistas (en inglés y español) con precios y registro.
- Captura de leads desde la landing hacia una lista simple.

## Coordinación
- El registro de empresas nuevas y el cobro mensual (Stripe) son de **Settings**; Marketing hace la página que vende y manda a ese registro.
- Formularios públicos: usar el honeypot y el límite por IP que ya existen (`_PUBLIC_FORMS`).

## Hecho
- **2026-11-14: Landing pública de ventas** en `/marketing` (`templates/marketing-landing.html`), inglés y español.
  - Idioma: `?lang=en|es`; si no viene, el idioma del navegador; si no, inglés. Selector EN/ES arriba.
  - Secciones: portada, 6 funciones, cómo funciona (3 pasos), seguridad, precios, llamada final.
  - Botones "Request a demo" abren correo a `LEGAL_CONTACT` (correo del negocio, variable de Render). "Sign in" va a `/login`.
  - Solo promete lo que la app ya hace. No hay precios inventados ni promesa de respaldos.
  - `/marketing-hub` tiene un botón para ver la landing.
  - Prueba: `tests/test_marketing.py`.
- **2026-11-14: Formulario de leads.**
  - Tabla `marketing_leads` (`migrations/marketing_leads.sql`), solo en el proyecto principal. RLS activo, sin políticas.
  - Envío público: `POST /api/public/marketing/lead`. Va bajo `/api/public/` porque ese prefijo ya está abierto en la guardia del ERP, así no se tocó la guardia. Honeypot `website` + 10 envíos por IP por hora (una línea agregada a `_PUBLIC_FORMS`).
  - Pide nombre y al menos correo o teléfono. Errores en el idioma del visitante. Solo en `bsynch.com`; en subdominios de clientes responde 404.
  - Cada lead nuevo: `_audit("marketing.lead_created")` y correo al dueño (`DEFAULT_COMPANY_ADMIN_USER`) con reply-to al lead.
  - Lista: `GET /api/marketing/leads` (filtro `?status=`), `PATCH /api/marketing/leads/<id>` para estado (new, contacted, won, lost) y notas. Solo `_is_platform_operator()`. Cambios auditados. **No hay ruta para borrar.**
  - Si la base falla, el visitante ve el correo de contacto para no perder el lead.

- **2026-11-14: Precios en la landing**: $149 al mes por empresa, 14 días gratis después de la demo. **Reemplazado el 2026-12-06.**
- **2026-12-06 (urgente, `bsynch.com` ya abre la landing): precio nuevo y registro directo.**
  - **$49/mes por empresa con 5 personas incluidas + $8/mes por persona extra. 14 días gratis, sin tarjeta, y la prueba empieza al registrarse** (sin demo previa).
  - El precio **ya no está escrito en la plantilla**: `marketing_landing()` lo lee de las mismas variables de Render que `/signup` y la facturación (`SAAS_BASE_USD`, `SAAS_SEAT_USD`, `SAAS_INCLUDED_SEATS`, `SAAS_TRIAL_DAYS`). Si Settings cambia el precio en Render, la landing cambia sola y nunca se contradice con lo que se cobra.
  - Botón principal "Empieza gratis" / "Start free" → `/signup?lang=<idioma>` (portada, precios y cierre). El formulario de leads queda abajo como "¿Prefieres hablar primero?".
  - "Cómo funciona", paso 1: "Regístrate… la prueba empieza al momento, sin tarjeta".
  - "Persona" = cualquier usuario activo de la empresa (oficina y cuadrillas), igual que `_billing_seats()`.
  - Prueba: `tests/test_marketing.py` revisa el precio en EN y ES, que no quede `$149`, que los botones vayan a `/signup`, que el precio siga a las variables de Render y que `bsynch.com/` muestre el precio nuevo.

- **2026-12-06: Landing enfocada a oficios y servicios a domicilio** (pedido de Settings del 2026-11-25).
  - Título: "Cotiza, agenda y cobra tus trabajos desde el teléfono" / "Quote, schedule and get paid from your phone". Mismo mensaje que `/signup`.
  - Funciones en el orden del dueño de oficio: cotización que el cliente acepta en línea → agenda (lista del día por correo a cada técnico) → técnico con fotos y pasos → factura en PDF con recordatorio de vencidas → clientes e historial → gastos y recibos. Cada una se revisó contra el código antes de prometerla.
  - **El ERP (check-in con PIN, horas, inventario) ya no aparece como incluido**: va abajo en "Para cuadrillas grandes · Próximamente", porque no se vende todavía (`SAAS_HUBS_READY` solo tiene Contractor). La prueba falla si alguien lo vuelve a poner entre las funciones incluidas mientras siga sin venderse.
  - El Gmail propio para facturas se presenta como opcional ("si lo conectas").
  - Formulario: ejemplos de oficio ("Handyman, pintura, plomería…") y "¿Cuántos técnicos tienes?".

- **2026-12-06: Leads por empresa (Paso 3, primera parte).** Cada empresa con el hub Marketing tiene sus propios leads.
  - **Datos:** misma tabla `marketing_leads`, columna nueva **`company_slug`** (`migrations/marketing_leads_company.sql`). `NULL` = leads de venta de BSynch. La columna vieja `company` sigue siendo el nombre del negocio del lead en la landing; no es la dueña. Siempre en la base principal (`_MASTER_URL`).
  - **Quién ve los leads de una empresa:** sus **Managers y Leaders** (rol de empresa `admin`/`lead`, con contraseña) y el **dueño de la plataforma**, con cada visita auditada (`marketing.owner_view`). Users comunes, otras empresas, admins de plataforma y sesiones con PIN: no. Empresas pausadas o sin el hub: no existen para Marketing.
  - **Pantalla:** `/marketing/<empresa>` (`templates/marketing-company.html`, EN/ES): enlace del formulario para copiar, agregar lead a mano (llamada, visita o recomendación), lista con filtro, estado y notas. `/marketing-hub` manda directo ahí a un Manager o Leader. Al dueño le muestra la lista de empresas con Marketing.
  - **Formulario público de cada empresa:** `/marketing/<empresa>/contact` (`templates/marketing-contact.html`, EN/ES) → `POST /api/public/marketing/<empresa>/lead`. Mismo honeypot y límite por IP que la landing (se amplió la línea `f-lead` de `_PUBLIC_FORMS`). Avisa por correo a los Managers de la empresa; las empresas demo no mandan correo.
  - **API:** `GET/POST /api/marketing/<empresa>/leads`, `PATCH /api/marketing/<empresa>/leads/<id>` (filtra por id **y** empresa). Todo auditado. Sin ruta para borrar. La lista de ventas de BSynch (`/api/marketing/leads`) ya no muestra ni edita leads de empresas.
  - **Prueba:** `tests/test_marketing.py` (101 verificaciones): una empresa no ve ni edita lo de otra, el User común no entra, `company_slug` del cuerpo se ignora, el honeypot funciona, las demos no mandan correo y la visita del dueño queda auditada.
  - **Bloqueo actual (Settings):** la regla de plan `_saas_scope_guard` solo deja a las empresas cliente usar Contractor, así que sus Managers todavía reciben "Not part of your plan" en `/marketing/` y `/api/marketing/`. La prueba lo deja anotado y revisa las reglas de Marketing con esa guardia apartada. Hoy funciona para el dueño, para Hicons y Bsynch, y para el formulario público.

- **2026-12-06: Anuncios de Meta de BSynch** (`marketing/ads/2026-12-meta/`): 3 anuncios × 2 idiomas (ES "usted" / EN), feed 1080×1350. Usan el logo real sin fondo y capturas reales de la app con datos de prueba. Los textos para Meta (texto principal, titular y descripción, con conteo de caracteres) están en el README de esa carpeta. Sin foto de persona por ahora.

- **2026-12-07: Videos de los 3 anuncios** (Reels/Stories, 9:16, 1080×1920, 24 s, ES y EN), hechos con **Remotion 4.0.548**. Por decisión del dueño **no van al repo** (es público): el proyecto y los MP4 se entregaron aparte. Marca: BSynch al frente y al cierre "BSynch by Hidalgo Ops". Usan las mismas capturas reales con datos de prueba que los anuncios de imagen. Son videos sin música: llevan una pista de audio en silencio para que Meta los acepte.
  - Licencia de Remotion revisada en su `LICENSE.md` oficial (paquete npm 4.0.548): gratis para empresas con fines de lucro de **hasta 3 empleados**, también para uso comercial, y crear videos es un uso permitido. Si la empresa pasa de 3 empleados, hay que comprar la Company License. El texto avisa que la licencia cambia un poco en Remotion 5.0: revisarla antes de actualizar.

- **2026-12-07: Cambio de plan del dueño.** Los **videos los edita Xavito** (editor del dueño): Marketing **no** arma videos ni usa Remotion. A Marketing le tocan **presentaciones e imágenes de campaña**. Las piezas de campaña **no van al repo** (es público): se entregan solo los archivos.
  - Entregadas: 12 imágenes de los 3 anuncios (cotización a factura, cobros, equipo en campo) × ES/EN × feed 4:5 (1080×1350) y Stories 9:16 (1080×1920, con las franjas de arriba y abajo libres). Marca: BSynch al frente y "BSynch by Hidalgo Ops" al pie. Capturas reales con datos de prueba, el mismo precio que `/signup` y los mismos textos para Meta que `marketing/ads/2026-12-meta/README.md`.
  - Pendiente de decidir: las 6 imágenes de feed del 2026-12-06 siguen en `marketing/ads/2026-12-meta/` (repo público). Quitarlas del repo no las borra del historial de git.

- **2026-12-23: el formulario de hidalgoops.com guarda sus leads aquí** (pedido del dueño, hecho desde la conversación de esa web).
  - La web es estática (repo `hidalgo-ops`) y manda a `POST /api/public/marketing/lead`. `_mkt_site_cors` da permiso solo a `hidalgoops.com` y `www.hidalgoops.com`, solo en esa ruta y sin cookies. Mismo honeypot y límite por IP.
  - El servidor marca `source = hidalgoops.com` según el origen. El aviso va al dueño y a `LEGAL_CONTACT`, con asunto "New Hidalgo Ops lead".
  - La hora preferida y el tema van dentro de `message`: no hay columnas nuevas ni SQL.
  - Solo `https://`: el permiso temporal a `http://` se quitó el mismo día, al activar HTTPS en el dominio.

## Decisiones
- Videos: los hace Xavito. Marketing solo hace presentaciones e imágenes, fuera del repo.
- Leads por empresa: los ven Managers y Leaders, no los Users comunes. Un lead tiene datos de clientes, y el técnico no necesita verlos.
- Cuando el ERP se venda (Settings lo agregue a `SAAS_HUBS_READY`), sacar "Próximamente" de la landing y ajustar la prueba "ERP is really not on sale yet".
- Precio vigente (dueño, 2026-12-06): $49/mes con 5 personas + $8 por persona extra, 14 días gratis sin tarjeta, prueba al momento.
- Subir a $149 cuando Stripe y QuickBooks estén conectados: **pendiente de decidir** (ver recomendación del 2026-12-06 en la conversación). Si se decide, se cambia en Render (`SAAS_BASE_USD`) y la landing lo sigue sola. A los clientes que ya pagan $49 hay que avisarles o respetarles el precio.
- `bsynch.com/` muestra la landing a visitantes y Google ya puede indexarla (hecho por Settings, 2026-12-06).
- Sin chino por ahora: el dueño pidió inglés y español.

## Pendientes
- [x] **(Hecho 2026-12-06)** Pedido de Settings (2026-12-06), decisión del dueño para vender: el precio es $49/mes con 5 personas incluidas + $8 por persona extra, 14 días gratis sin tarjeta, y la prueba empieza al momento de registrarse** (ya no hay aprobación manual). Cambiar la landing `/marketing` (EN y ES) que hoy dice $149 y "14 días gratis después de la demostración", y su prueba que revisa el monto. El botón principal debe ir a `/signup` ("Empieza gratis" / "Start free"). Junto con el pedido del 2026-11-25 (mensaje para oficios y servicios a domicilio). Los anuncios de Meta usan este mismo precio y el botón "Regístrate" a `/signup`.
- [x] **(Hecho 2026-12-06)** Pedido de Settings (2026-11-25): reenfocar la landing `/marketing` a oficios y servicios a domicilio** (handyman, remodelación, pintura, plomería, electricidad, técnicos). Hoy el título dice "maneja tu empresa de construcción". Mensaje sugerido: "Cotiza, agenda y cobra tus trabajos desde el teléfono" / "Quote, schedule and get paid from your phone". Ordenar las funciones por el flujo del dueño de oficio: cotización que el cliente acepta en línea → trabajo en el calendario → técnico con fotos y avance → factura con aviso de vencida. El ERP va abajo como "para cuadrillas grandes". Mismo mensaje que `/signup` (Settings ya lo cambió). Solo prometer lo que ya existe.
- [x] `migrations/marketing_leads_company.sql` aplicada en producción (`wanfpiogchwttsippekm`) el 2026-12-06. Columna `company_slug` (text) e índice `marketing_leads_company_idx` creados. RLS activo, 0 políticas, 0 filas tocadas. Security Advisors: cero ERROR antes y después (solo el INFO de "RLS sin políticas", 62 tablas, sin cambio). No se aplica en NNC.
- [ ] **Pedido a Settings:** (1) en `_saas_scope_guard`, dejar pasar `/marketing/` y `/api/marketing/` a las empresas cliente que tengan `marketing` en `hubs`; (2) mostrar la tarjeta Marketing en `/home` a esas empresas (`/api/me/hubs`); (3) en `hub.html`, que las tarjetas de empresa del hub Marketing enlacen a `/marketing/<slug>`. Después, cambiar en `tests/test_marketing.py` la prueba "today the plan guard still blocks…".
- [ ] Campañas por empresa (la otra mitad del Paso 3).
- [ ] **Paso 3 (pedido de Settings, 2026-11-21): Marketing pasa a ser un producto para empresas** (leads por empresa: hecho el 2026-12-06; faltan campañas y lo de Settings de arriba) (decisión del dueño). Para el dueño, la tarjeta Marketing de `/home` ya abre `/hub/marketing` (lista empresas con hub marketing; ejemplo `demo-marketing` "Demo Marketing Co" + tarjeta Platform Admin). Los demás siguen yendo a `/marketing-hub`. Falta: pantallas de marketing por empresa (campañas y leads de cada empresa, filtrados por `company`, con prueba de que una empresa no ve la otra). Los leads de venta de BSynch quedan como herramienta del dueño, enlazados desde Platform Admin (`/platform` → "BSynch sales leads").
- [x] (Hecho por Settings, 2026-11-21) Flechas ← → en `/marketing-hub` (`static/nav-arrows.js`). Pantalla nueva con sesión = agregar ese script (no en la landing pública).
- [x] Precios reales: reemplazados el 2026-12-06 por $49 + $8 por persona extra.
- [x] Google ya indexa `bsynch.com` y `/marketing` (Settings, 2026-12-06).
- [x] `migrations/marketing_leads.sql` aplicada en producción (`wanfpiogchwttsippekm`) el 2026-11-14. RLS activo, 0 políticas, 0 filas. Security Advisors: cero ERROR. Solo el INFO "RLS sin políticas" de siempre (58 tablas, antes 57). No se aplica en NNC.
- [ ] Aviso a Settings: se agregó una línea a `_PUBLIC_FORMS` (`f-lead`, 10/hora).
- [x] Botón "Empieza gratis" hacia `/signup` (2026-12-06).
- [x] `bsynch.com/` muestra la landing (Settings, 2026-12-06).
