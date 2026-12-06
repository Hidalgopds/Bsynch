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

- **2026-11-14: Precios en la landing** (decisión del dueño): **$149 USD al mes por empresa**, sin cobro por usuario, **14 días gratis después de la demostración**. Están en la tarjeta de Precios y en la nota de la portada, en EN y ES. La prueba revisa que no aparezca ningún otro monto.

## Decisiones
- Precio: un solo plan por empresa y por mes ($149), usuarios ilimitados, 14 días gratis. Hoy la prueba gratis se activa a mano después de la demo, porque todavía no hay registro automático ni Stripe (pendiente de Settings).
- La landing sigue con `noindex` (cabecera general de Settings). Ya hay precios, así que le toca a Settings permitir `index` solo en `/marketing` para que Google la muestre.
- Sin chino por ahora: el dueño pidió inglés y español.

## Pendientes
- [ ] **Pedido de Settings (2026-12-06), decisión del dueño para vender: el precio es $49/mes con 5 personas incluidas + $8 por persona extra, 14 días gratis sin tarjeta, y la prueba empieza al momento de registrarse** (ya no hay aprobación manual). Cambiar la landing `/marketing` (EN y ES) que hoy dice $149 y "14 días gratis después de la demostración", y su prueba que revisa el monto. El botón principal debe ir a `/signup` ("Empieza gratis" / "Start free"). Junto con el pedido del 2026-11-25 (mensaje para oficios y servicios a domicilio). Los anuncios de Meta usan este mismo precio y el botón "Regístrate" a `/signup`.
- [ ] **Pedido de Settings (2026-11-25): reenfocar la landing `/marketing` a oficios y servicios a domicilio** (handyman, remodelación, pintura, plomería, electricidad, técnicos). Hoy el título dice "maneja tu empresa de construcción". Mensaje sugerido: "Cotiza, agenda y cobra tus trabajos desde el teléfono" / "Quote, schedule and get paid from your phone". Ordenar las funciones por el flujo del dueño de oficio: cotización que el cliente acepta en línea → trabajo en el calendario → técnico con fotos y avance → factura con aviso de vencida. El ERP va abajo como "para cuadrillas grandes". Mismo mensaje que `/signup` (Settings ya lo cambió). Solo prometer lo que ya existe.
- [ ] **Paso 3 (pedido de Settings, 2026-11-21): Marketing pasa a ser un producto para empresas** (decisión del dueño). Para el dueño, la tarjeta Marketing de `/home` ya abre `/hub/marketing` (lista empresas con hub marketing; ejemplo `demo-marketing` "Demo Marketing Co" + tarjeta Platform Admin). Los demás siguen yendo a `/marketing-hub`. Falta: pantallas de marketing por empresa (campañas y leads de cada empresa, filtrados por `company`, con prueba de que una empresa no ve la otra). Los leads de venta de BSynch quedan como herramienta del dueño, enlazados desde Platform Admin (`/platform` → "BSynch sales leads").
- [x] (Hecho por Settings, 2026-11-21) Flechas ← → en `/marketing-hub` (`static/nav-arrows.js`). Pantalla nueva con sesión = agregar ese script (no en la landing pública).
- [x] Precios reales: $149/mes por empresa, 14 días gratis.
- [ ] Pedir a Settings: permitir que Google indexe `/marketing` y crear en Stripe el plan de $149/mes con 14 días de prueba.
- [x] `migrations/marketing_leads.sql` aplicada en producción (`wanfpiogchwttsippekm`) el 2026-11-14. RLS activo, 0 políticas, 0 filas. Security Advisors: cero ERROR. Solo el INFO "RLS sin políticas" de siempre (58 tablas, antes 57). No se aplica en NNC.
- [ ] Aviso a Settings: se agregó una línea a `_PUBLIC_FORMS` (`f-lead`, 10/hora).
- [ ] Botón "Empezar" hacia el registro de empresas cuando Settings lo tenga.
- [ ] Decidir si `bsynch.com/` (hoy manda a `/login`) debe mostrar la landing. Eso toca la ruta `/`, hay que coordinarlo con Settings.
