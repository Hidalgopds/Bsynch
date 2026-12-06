# Borrador: Términos de servicio, parte de prueba gratis y suscripción

**Estado: BORRADOR, no publicado.** Lo aprueba el dueño antes de que reemplace la sección "5. Fees" de `/terms`
(`templates/legal.html`). Recomendación: que lo revise un abogado de Texas y un contador (impuesto de ventas
de Texas sobre software como servicio) antes de cobrar a clientes.

Describe lo que la app hace hoy (Settings, 2026-12-06):
- Prueba de 14 días sin tarjeta, empieza al registrarse (`SAAS_TRIAL_DAYS`, `SAAS_INSTANT_TRIAL`).
- Al terminar la prueba sin pago, la empresa puede ver y exportar todo, pero no editar (`_billing_gate`).
- Cobro mensual por adelantado con Stripe; base con personas incluidas + cargo por persona extra
  aprobada (`SAAS_BASE_USD`, `SAAS_INCLUDED_SEATS`, `SAAS_SEAT_USD`, ajuste diario `_billing_daily`).
- Cancelación desde la pantalla Billing (portal de Stripe).

---

## Texto propuesto (en inglés, como el resto de la página)

**5. Free trial, subscription and billing**

**Free trial.** A new company gets a free trial of 14 days, with no card required. The trial starts when the
company signs up. When it ends, the company can keep seeing and exporting all of its information, but it needs
an active subscription to add or change anything.

**Price.** The subscription is billed monthly, in advance, in US dollars. The price is shown on the sign-up and
Billing pages before you subscribe: a base monthly fee that includes a set number of people, plus a monthly fee
for each additional approved person in your company. The number of people is checked daily and the next charge
is adjusted accordingly (prorated by our payment processor when it changes mid-month). Prices do not include
taxes; applicable sales or use taxes may be added.

**Automatic renewal.** Your subscription renews automatically every month and your payment method is charged
at the start of each period until you cancel.

**Cancelling.** You can cancel at any time from the Billing page. Cancellation takes effect at the end of the
current paid month; you keep full access until then, and we do not charge you again. We do not refund partial
months, except where the law requires it. After that, your company can still see and export its information;
you can ask us to delete it as described in the Privacy Policy.

**Failed payments.** If a payment fails, our payment processor will retry it and we will let you know. If it is
not resolved, editing is paused until the subscription is paid; your information is not deleted.

**Payments.** Payments are processed by Stripe. We never see or store your full card number.

**Price changes.** We will tell you by email at least 30 days before a price change takes effect. If you do not
agree, you can cancel before the new price applies.

**Companies with their own agreement.** If your company signed a separate written agreement with us, the price
and billing terms in that agreement apply instead of this section.

---

## Puntos que decide el dueño (o su abogado / contador)
1. **Devoluciones:** el texto dice "no devolvemos meses parciales". ¿Lo dejamos así o das devolución en los primeros X días?
2. **Aviso de cambio de precio:** 30 días. ¿Te parece?
3. **Impuestos:** en Texas el software como servicio paga impuesto de ventas sobre el 80% del precio. Confirmar con un contador si hay que cobrarlo y activar el cálculo de impuestos en Stripe.
4. **Versión en español** de Términos y Privacidad: recomendada, porque el público y los anuncios están en español.
5. **Fecha de actualización:** al publicar, cambiar `LEGAL_UPDATED` en `app.py`.
