# Ficha: Home Lab (Family Hub)

La parte familiar: checklist de los niños, juegos y Hermaniland. Guarda datos de **menores**, así que va con más cuidado que el resto.

## Qué le pertenece
- Páginas: `/homelab-hub`, `/homelab/kids-checklist`, `/homelab/legal`, `/homelab/games-hub`, `/homelab/games*`, `/games`, `/homelab/tball`, `/hermaniland`.
- API: `/api/homelab/*`, `/api/stop/*` (juego Stop, público a propósito), `/api/hermaniland/*`.
- Plantillas: `homelab-*.html`, `hermaniland.html`.
- Hermaniland: carpeta `hermaniland/`. `players_data.py` (685 jugadores, uno por línea: ahí se corrige o agrega), `players.py` (estadísticas), `data.py` (entrenadores y formaciones), `engine.py` (química, IA, partidos, liga y copa), `rooms.py` (salas, turnos y reloj). Rutas y guardado: bloque "Hermaniland" de `app.py`. `hermaniland/archive/`: versiones viejas que nada carga.
- Tablas: `homelab_kids`, `homelab_guardians`, `homelab_kid_photos` `hermaniland_rooms` (partidas en curso, temporales) y `hermaniland_results` (historial). SQL: `migrations/hermaniland.sql`.
- Pruebas: `tests/test_hermaniland.py` y `tests/test_homelab.py` (las de seguridad de Home Lab están en `test_security.py`, que es de Settings).

## Cómo está hoy
- La API de Home Lab pide sesión; las páginas mandan al login si no hay sesión (`_hl_page_guard`, `_hl_family_session`).
- PIN de padre/tutor con hash, no se devuelve nunca, y se bloquea tras 10 intentos malos.
- Solo un padre o tutor registra a un niño (acepta el aviso de `/homelab/legal`).
- El juego Stop sigue público (salas de juego, sin datos personales).
- `tests/test_homelab.py`: páginas, tutores y PIN, niños, fotos (máx. 5), bloques y tareas, checklist (marcar, desmarcar con PIN, aprobación del padre), ruleta de juegos por edad, ajustes, aislamiento entre familias (subdominio), límite del plan gratis y Stop completo. Hermaniland tiene las suyas en `tests/test_hermaniland.py`.

## Hecho
- 2026-12-28: **Hermaniland arcade** (pedido del dueño tras jugarlo):
  - Estilo ochentero de píxeles con dibujos propios. Letras en `static/hermaniland/` (Jersey 10 y Press Start 2P, licencia libre OFL incluida). El chino usa la letra del equipo.
  - Arrastrar jugadores en la cancha (dedo o mouse); en computadora también de la lista a la cancha. Verde = su posición, rojo = rinde menos.
  - Quitar jugadores en el draft (acción `drop`, 3 por equipo): vuelve a la lista y otro lo puede fichar (decisión del dueño). El hueco se llena en el próximo turno propio, que no termina hasta completar. Sin turnos restantes no se puede quitar.
  - 10 estadios (Camp Nou y Meiland, la cancha donde jugaba el dueño, agregados después) y "al azar" (`STADIUMS` en `data.py`, dibujos en `STAD` de la plantilla). Solo cambian la vista, no el resultado. Antes de cada partido, y al elegir estadio, se ve por fuera (`front`), el túnel (`entrance`) y la salida de los equipos; por eso el primer partido empieza 8 segundos después. Debajo de la pantallita sale el nombre del estadio. Los reales se dibujan como están hoy (dic 2026, pedido del dueño): Camp Nou sin techo y con la tercera grada cerrada, Azteca con la franja roja. Si uno cambia, se corrige en `INSIDE` y `front`. Meiland es genérico hasta tener una foto.
  - Durante el partido: resumen de goles y tarjetas por equipo bajo el marcador (`tally`). El grito de gol dura unos 3 segundos y sale en medio de la cancha; los demás gritos (no, uf, what, wow, eh) se alternan y salen en la barra de abajo, en lugar del nombre del estadio por un momento.
  - El partido se ve en una pantallita de píxeles calculada de los mismos eventos del servidor. Sonidos creados en el navegador, sin archivos de audio.
- 2026-11-14: pruebas de Home Lab. Arreglos que salieron de ellas:
  - Stop: la sala de espera fallaba siempre (pedía un dato `duration` que no existe), así que los invitados nunca veían empezar la partida. Ahora responde y les da el tiempo y las categorías del anfitrión.
  - Hermaniland: si la IA hacía la última elección del draft, la partida se quedaba trabada y nunca pasaba a la revisión. Ahora pasa sola. La IA ya no elige más de 11.
  - Hermaniland: elegir formación con un jugador que no está en la sala daba error 500; ahora da 404.
- 2026-11-14: decisión del dueño: en `bsynch.com` la familia es **solo el dueño**. Antes cualquier cuenta con sesión veía y editaba a los niños. Ahora `_hl_may_see_family` y el filtro `_hl_owner_only` dejan pasar solo la cuenta del dueño con contraseña: las demás reciben 403 en la API y van a `/home` en las páginas. Sin sesión sigue siendo 401. Los subdominios de familias cliente no cambian.
- 2026-11-14: Stop más seguro:
  - Solo el anfitrión inicia la partida: la página manda su identificador y el servidor lo revisa (403 si no es él).
  - La sala ya no reparte los identificadores secretos de los jugadores (antes cualquiera podía verlos y hacerse pasar por el anfitrión o mandar respuestas de otro). Ahora la lista de jugadores sale sin ellos.
  - Nombres, categorías y mensaje de victoria se muestran como texto (`esc()` en `homelab-stop.html`): un nombre con código ya no se ejecuta en el navegador de los demás.
  - Textos recortados (nombre 30, categoría 40, máx. 12 categorías, mensaje 80) y una petición vacía o con datos raros ya no da error 500.
  - Probado con dos jugadores en un navegador real.
- 2026-11-14: Hermaniland ordenado. Los 19 archivos sueltos de la raíz pasaron a `hermaniland/`: los 6 que el juego usa arriba, con nombres cortos, y los 13 que nada cargaba en `hermaniland/archive/` (no se borró nada). La lista buena es la que el juego ya usaba: 630 jugadores en las 4 listas por posición.

- 2026-12-28: Hermaniland rehecho (pedido del dueño: "mejóralo y llévalo tan lejos como puedas").
  - Jugadores: la lista de 630 tenía 579 nombres con número ("Messi #4") y posición y equipo al azar; la de 7500 viene de lo mismo. Ahora son 685 sin repetidos, escritos a mano. El puntaje es opinión del juego. Si aparece un dato mal, se corrige su línea.
  - Partidos simulados minuto a minuto y guardados: todos ven el mismo resultado (antes se sorteaba en cada visita). Cuentan la posición, la química (club, país, época), el entrenador y la táctica. Liga o copa, prórroga y penales, de 2 a 8 equipos; la IA llena los lugares libres y sus 4 niveles sí cambian cómo elige.
  - Dos formas de elegir: libre o cartas (5 opciones por posición).
  - El reloj es del servidor: si se acaba el tiempo la IA elige una sola vez. Si alguien se va, la IA lo cubre y puede volver. Revancha en la misma sala.
  - Seguridad: cada jugador tiene una clave secreta que los demás no reciben (antes se repartían y cualquiera podía jugar por otro); los nombres se muestran como texto; límite de salas por conexión; quien no entró a la sala no ve nombres.
  - Las partidas se guardan en la base y siguen después de un reinicio. El historial solo guarda partidas creadas por la familia y solo ella lo ve. Las partidas en curso sin uso por 7 días se borran solas (no son datos de negocio); el historial nunca.
  - Pantalla nueva para celular en español, inglés y chino.
  - Si la base no responde, el juego sigue desde la memoria (sin historial y sin aguantar reinicios).

## Pendientes
- [x] (Hecho por Settings, 2026-11-21) Flechas ← → en las pantallas de Home Lab (`<script src="/static/nav-arrows.js" defer>` en cada plantilla). Pantalla nueva = agregar ese script.
- [x] (Hecho por Settings, 2026-11-21) Fotos de niños e imágenes de tareas pasan solas a Storage, al bucket privado `family-photos` (separado de las empresas). Columnas `homelab_kid_photos.photo_path` y `homelab_tasks.task_image_path`. Las rutas que las muestran leen de la base o de Storage; `/api/homelab/blocks` manda `task_image` como enlace (`/api/homelab/tasks/<id>/image`), no la imagen. Si cambias cómo se guardan fotos aquí, avisa a Settings.
- [ ] Si algún día otra persona de la familia necesita entrar en `bsynch.com`, cambiar `_hl_may_see_family` por una lista de cuentas (hoy es solo el dueño).
- [x] (2026-12-28) `migrations/hermaniland.sql` corrido en producción.

## Reglas propias
- Nunca exponer fotos ni nombres de niños en enlaces públicos.
- Nada de datos de niños en pruebas: nombres inventados.
