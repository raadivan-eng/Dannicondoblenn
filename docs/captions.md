# Captions para Instagram, TikTok y YouTube Shorts

El mismo reel se publica en tres canales, pero **cada canal se lee distinto**. El caption no se copia y pega: se adapta a cómo descubre y consume contenido la gente en cada plataforma.

> El caption también tiene doble lectura: el video cuenta la segunda lectura y el caption hace que la gente se detenga, la guarde y la comente.

Se genera con el comando `/caption` a partir del mismo `brief.md` que se usó para editar (ver [Cómo generarlos](#cómo-generarlos)).

---

## Principios para los tres canales

1. **La primera línea es el hook.** En los tres canales el caption se corta, y solo se ve la primera línea (o el título, en YouTube) antes del "más".
2. **Primera lectura → segunda lectura.** Abre con lo que todos vieron y gira hacia lo que nadie está leyendo. Nunca le cuentes al lector la noticia como noticia.
3. **No repitas el video.** El caption complementa: agrega el principio, la lección o una pregunta, no transcribe.
4. **Voz de Danni:** cercana, directa, segura, en español latinoamericano. Sin tecnicismos innecesarios y sin "en este video les cuento…".
5. **Cierre con conversación:** una pregunta que se pueda responder en una frase, o una invitación a guardar o compartir.
6. **Firma:** cuando quepa, la idea de marca: *"Una cosa es verlo. Otra es entenderlo."*

---

## Instagram

**Cómo se lee:** la gente ya está viendo el reel; el caption profundiza y empuja a guardar y compartir.

**Estructura:**

```
[Hook: 1 línea, la tensión entre primera y segunda lectura]

[Contexto: qué pasó, en 1–2 líneas]

[Segunda lectura + principio: 2–4 líneas cortas, con espacio entre párrafos]

[Lección: 1 línea, que se pueda citar]

[Pregunta para comentarios]

[Firma de marca, opcional]

[3–5 hashtags]
```

**Pautas:**
- Largo: medio (de 80 a 200 palabras). Párrafos de 1 o 2 líneas, con saltos de línea.
- Emojis: pocos y con función (marcar bloques), no de decoración.
- Hashtags: de 3 a 5, al final y relevantes: 1 de marca (#dannicondoblenn), 1 o 2 del tema o la marca analizada y 1 o 2 de categoría (#branding, #marketing).
- Menciona la cuenta de la marca analizada solo si suma, no por costumbre.
- Llamado a la acción que encaje con el pilar: en Danni Reviews, *"¿la comprarías?"*; en Danni predice, *"guárdalo y lo hablamos en 6 meses"*.

## TikTok

**Cómo se lee:** casi nadie abre el caption, pero el **buscador de TikTok sí lo lee**. Funciona más como SEO que como texto.

**Estructura:**

```
[Hook con palabras clave: qué marca / qué tema, en lenguaje de búsqueda]
[1 línea de segunda lectura o pregunta]
[3–5 hashtags]
```

**Pautas:**
- Largo: corto (de 1 a 3 líneas, con las palabras clave en la primera).
- Escribe como busca la gente: *"Por qué [marca] cambió su logo"*, *"estrategia de [marca]"*, *"qué significa [tendencia]"*.
- Hashtags: de 3 a 5, mezclando tema y nicho (#marketing, #branding, #[marca]) y #dannicondoblenn.
- La pregunta del cierre tiene que provocar opinión: TikTok premia los comentarios.
- El texto en pantalla y el audio también cuentan para la búsqueda: el caption refuerza las mismas palabras clave del hook del video.

## YouTube Shorts

**Cómo se lee:** YouTube es un **buscador**. El título pesa más que la descripción y el contenido se sigue encontrando durante meses.

**Se entregan dos piezas:**

**Título** (menos de 70 caracteres para que no se corte; el máximo es 100):
- Palabra clave + intriga: *"Por qué [marca] hizo [X] (y no es lo que crees)"*.
- Sin clickbait que el video no cumpla.

**Descripción:**

```
[1–2 líneas: la segunda lectura en lenguaje de búsqueda]

[1 línea: la lección]

[Invitación a suscribirse / ver más análisis de marcas]

[3 hashtags: los primeros pueden aparecer sobre el título]
```

**Pautas:**
- Piensa en la búsqueda a largo plazo: nombre de la marca, del caso y del concepto de marketing (por ejemplo, *escasez*, *posicionamiento*, *rebranding*).
- Usa hashtags relevantes; #Shorts es opcional.
- Los casos de actualidad envejecen. Si el caso lo permite, dale al título un ángulo que siga vigente (el principio, no solo la noticia).

---

## Tabla rápida

| | Instagram | TikTok | YouTube Shorts |
|---|---|---|---|
| Función del caption | Profundizar, guardar y compartir | SEO y comentarios | Título buscable + descripción |
| Largo | 80–200 palabras | 1–3 líneas | Título < 70 caracteres + 2–5 líneas |
| Primera línea | Hook de tensión | Palabras clave + hook | El título es el hook |
| Hashtags | 3–5 | 3–5 | 3 |
| Cierre | Pregunta / guardar | Pregunta que provoque opinión | Suscribirse / ver más |

> Los límites y las recomendaciones de cada plataforma cambian seguido. Revisa esta tabla de vez en cuando con lo que veas funcionando en las métricas.

---

## Cómo generarlos

En Claude Code, dentro del repo (no hace falta que Edits esté conectado):

```
/caption ~/Danni/reels/2026-12-06-nombre-del-caso
```

Claude lee `brief.md` y crea `captions.md` en la carpeta del reel, con:
- **Instagram:** 2 opciones de hook y el caption completo.
- **TikTok:** caption corto con palabras clave.
- **YouTube Shorts:** 3 opciones de título y la descripción.
- Hashtags por canal.

Daniela elige, ajusta y copia cada caption al publicar.

### Checklist antes de copiar

- [ ] La primera línea funciona sola, sin el "más".
- [ ] Ningún caption cuenta la noticia como noticia: todos tienen la segunda lectura.
- [ ] Nombres de marcas bien escritos (los mismos de la lista de ortografía del brief).
- [ ] El caption de TikTok y el título de YouTube incluyen lo que la gente buscaría.
- [ ] No hay datos ni afirmaciones sobre la marca que no estén en el brief o verificados.
