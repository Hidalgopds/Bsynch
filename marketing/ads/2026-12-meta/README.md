# Anuncios de Meta (Facebook / Instagram), diciembre 2026

6 piezas de feed, 1080 × 1350 (4:5), en español (EE. UU., trato de "usted") e inglés (EE. UU.).

| Archivo | Anuncio | Idioma |
|---|---|---|
| `ad1-es.png` / `ad1-en.png` | Cotización a factura | ES / EN |
| `ad2-es.png` / `ad2-en.png` | Control de cobros | ES / EN |
| `ad3-es.png` / `ad3-en.png` | Equipo en campo | ES / EN |

`bsynch-logo-transparent.png`: el logo real (`static/img/bsynch-logo.png`) con el fondo blanco quitado. Colores sin tocar; los blancos de adentro del logo se conservan.

## Texto para Meta

Destino de todos: `https://bsynch.com/signup?lang=es` (piezas ES) o `https://bsynch.com/signup?lang=en` (piezas EN). Botón de Meta sugerido: **Registrarte / Sign up**.

| Pieza | Texto principal (≤125) | Titular (≤40) | Descripción (≤30) |
|---|---|---|---|
| ad1-es | Envíe cotizaciones que su cliente aprueba en línea y facture al terminar. $49/mes, 5 usuarios. 14 días gratis. (110) | De la cotización a la factura (29) | Prueba gratis, sin tarjeta (26) |
| ad1-en | Send quotes clients approve online and invoice when the job is done. $49/month, 5 users. 14 days free. (102) | From quote to invoice, paperless (32) | Free trial, no credit card (26) |
| ad2-es | Vea lo pendiente, lo vencido y lo cobrado en un solo panel. $49/mes, 5 usuarios incluidos. 14 días gratis. (106) | Controle sus cuentas por cobrar (31) | 14 días gratis, sin tarjeta (27) |
| ad2-en | See outstanding, overdue and collected in one dashboard. $49/month, 5 users included. 14 days free. (99) | Stay on top of receivables (26) | 14-day trial, no credit card (28) |
| ad3-es | Cada técnico ve su trabajo del día, registra materiales y sube fotos desde el teléfono. $49/mes. 14 días gratis. (112) | Su equipo en campo, conectado (29) | Prueba gratis, sin tarjeta (26) |
| ad3-en | Each tech sees the day's jobs, logs materials and uploads photos from their phone. $49/month. 14 days free. (107) | Your field crew, connected (26) | Free trial, no credit card (26) |

## De dónde salen las imágenes de la app (reglas del pedido)

- Son **capturas reales** de BSynch (Contractor), tomadas con la app corriendo localmente con el **Supabase falso de las pruebas** (`tests/harness.py`), nunca con datos de producción. Se amplían 1 o 2 elementos por pieza dentro de un marco de teléfono.
  - Anuncio 1: tarjeta "Accepted, to schedule" y el estado "Accepted" de una cotización (pantalla Estimates).
  - Anuncio 2: tarjetas "To collect / Overdue / Paid" (pantalla Invoicing → Invoices).
  - Anuncio 3: orden de trabajo con avance, pestañas Materials y Photos, y lista de materiales (pantalla Work orders).
- Los nombres ("Sample Client A") y montos son **de prueba**; no son clientes reales. No aparece el nombre de ninguna empresa cliente.
- La app está en inglés: en las piezas en español el texto de las capturas **no** se tradujo.
- Sin testimonios, logos de clientes, cifras de resultados ni porcentajes inventados. Todo lo que dicen las piezas existe hoy en la app y el precio coincide con `/signup` ($49, 5 incluidos, $8 extra, 14 días).
- Botón con verde `#1D7A6B` (contraste AA con blanco); acentos con el verde del logo `#289180` y el azul marino `#16324B`.
- Sin foto de persona: no había una foto real y no se generó una con IA. Si se quiere, se agrega después.
