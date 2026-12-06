# Edición con Claude + Edits para Mac

Cómo Daniela le pasa el material grabado a Claude Code para que lo edite en **Edits para Mac**: cortes, transiciones, subtítulos y textos en pantalla, a partir del guion con doble lectura.

> **Requisitos:** una Mac con Edits para Mac y Claude Code instalados, este repo clonado y el servidor de automatización de Edits conectado (ver [Conexión](#0-conexión-una-sola-vez)).
> **Límite importante:** Claude edita y exporta, pero **no publica**. La publicación en Instagram, TikTok y YouTube Shorts la hace Daniela.

---

## El flujo completo

```
Noticia / tendencia
  → Análisis con doble lectura
  → Guion
  → Grabación a cámara (Daniela)
  → Brief de edición          ← puente entre el guion y Claude
  → /editar-reel en Claude Code
       Fase 1: Importar y ordenar
       Fase 2: Corte en bruto
       Fase 3: Ritmo y transiciones
       Fase 4: Subtítulos
       Fase 5: Textos en pantalla y B-roll
       Fase 6: Audio
       Fase 7: Exportar (Instagram y TikTok)
  → Revisión de Daniela
  → /caption: captions para Instagram, TikTok y YouTube Shorts
  → Publicación manual en Instagram, TikTok y YouTube Shorts
```

La clave: **Claude no adivina el corte, lo deduce del guion.** Por eso el guion se convierte primero en un *brief de edición*, que le dice a Claude qué toma va en cada bloque, qué frase hay que resaltar y dónde entra cada recurso visual.

---

## 0. Conexión (una sola vez)

1. Abre **Edits para Mac → Settings → Automation** y activa el servidor de automatización.
2. Copia el comando para Claude Code que muestra la app y pégalo en la Terminal.
3. Abre Claude Code **dentro de la carpeta de este repo** y escribe `/mcp`: Edits debe aparecer como conectado.

Si Edits no aparece, revisa que la app esté abierta y que el servidor siga activo. El servidor solo responde mientras Edits está abierto.

## 1. Organizar el material

Por cada reel, crea una carpeta en la Mac (fuera del repo, porque los videos pesan):

```
~/Danni/reels/2026-12-06-nombre-del-caso/
├── tomas/        ← lo grabado a cámara: toma-01.mov, toma-02.mov…
├── broll/        ← capturas, logos, videos de la campaña
├── musica/       ← opcional
└── brief.md      ← copia de plantillas/brief-edicion.md, ya llena
```

**Convención al grabar:** nombra o numera las tomas en el mismo orden del guion. Si una toma se repitió, quédate solo con la buena o márcala en el brief (por ejemplo, `toma-03b`).

## 2. Llenar el brief de edición

Copia [`plantillas/brief-edicion.md`](../plantillas/brief-edicion.md) a la carpeta del reel y llénalo. Toma unos 5 minutos si el guion ya está escrito. El brief incluye:

- Datos del caso: marca, pilar editorial y las 5 lecturas resumidas.
- La **frase de la segunda lectura**: el texto que se destaca en pantalla.
- Un **mapa de bloques** (hook, contexto, segunda lectura, principio, lección), con su toma, su duración objetivo y su B-roll.
- Preferencias de estilo: subtítulos, textos, transiciones y música.

## 3. Lanzar la edición

En Claude Code, dentro del repo:

```
/editar-reel ~/Danni/reels/2026-12-06-nombre-del-caso
```

El comando ([`.claude/commands/editar-reel.md`](../.claude/commands/editar-reel.md)) carga la marca y el brief, y edita **por fases**. Al final de cada fase, Claude se detiene, resume lo que hizo y espera tu "sigue" o tus correcciones. Así puedes corregir el corte en bruto antes de que se monten encima subtítulos y textos.

### Fases de edición

| Fase | Qué hace Claude en Edits | Qué revisa Daniela |
|---|---|---|
| 1. Importar y ordenar | Crea el proyecto en 9:16, importa las tomas y el B-roll, y ordena las tomas según el mapa de bloques | ¿Están todas las tomas y en orden? |
| 2. Corte en bruto | Recorta silencios, muletillas, arranques en falso y repeticiones, y ajusta cada bloque a su duración objetivo | ¿Se entiende la idea? ¿Se cortó algo importante? |
| 3. Ritmo y transiciones | Aplica *jump cuts* dentro de un mismo bloque y transiciones suaves o un *punch-in* (zoom) entre bloques; la transición más fuerte va antes de la segunda lectura | ¿El ritmo es ágil sin marear? |
| 4. Subtítulos | Genera subtítulos automáticos y corrige nombres de marcas, tildes y términos de marketing según el brief | Leer todos los subtítulos completos |
| 5. Textos y B-roll | Pone el hook como texto en los primeros 3 s, destaca la frase de la segunda lectura y la lección, y superpone el B-roll donde lo indica el brief | ¿Se ve lo que se está explicando? |
| 6. Audio | Si hay música, la deja por debajo de la voz, agrega efectos de sonido solo donde el brief los pide y nivela el volumen | ¿La voz se oye siempre clara? |
| 7. Exportar | Exporta las versiones que marca el brief: Instagram, TikTok y YouTube Shorts | Revisar el archivo final completo |

## 4. Revisión final (Daniela)

- [ ] Hay una segunda lectura clara.
- [ ] El hook funciona en 3 segundos y sin sonido.
- [ ] No hay errores en subtítulos ni en textos (marcas, nombres, tildes).
- [ ] La lección final se entiende en una frase.
- [ ] Los textos no tapan la cara ni chocan con la interfaz de Instagram o TikTok (botones a la derecha, caption abajo).
- [ ] Cierra con un *"nunca lo había visto así"*, no con un resumen de noticias.

## 5. Captions

Genera los captions de los tres canales con:

```
/caption ~/Danni/reels/2026-12-06-nombre-del-caso
```

Claude crea `captions.md` en la carpeta del reel. Las pautas por canal están en [`captions.md`](captions.md).

## 6. Publicación (manual)

- **Instagram:** publica desde Edits o desde Instagram con portada, el caption de Instagram e historia de apoyo.
- **TikTok:** sube el archivo exportado desde la app de TikTok con el caption de TikTok. Usa audio original o agrega ahí un sonido de TikTok si lo quieres.
- **YouTube Shorts:** sube el archivo desde la app de YouTube con el título y la descripción de `captions.md`.
- Anota la pieza en la tabla de aprendizaje de [`flujo-produccion-edits.md`](flujo-produccion-edits.md#8-aprendizaje).

---

## Instrucciones sueltas útiles

Para pedir ajustes sin repetir todo el flujo, escribe en Claude Code, por ejemplo:

- *"Acorta el contexto a 5 segundos; deja solo la frase sobre el lanzamiento."*
- *"El hook está flojo: empieza directamente en la frase 'Nadie se dio cuenta de…' de la toma 1."*
- *"Cambia todas las transiciones entre bloques por punch-in."*
- *"Revisa los subtítulos: la marca se escribe 'Lululemon', no 'lulu lemon'."*
- *"Pon la captura broll/campaña.png encima de la toma 3 entre el segundo 4 y el 9."*
- *"Exporta otra versión de máximo 45 segundos para TikTok."*

## Si algo no funciona

- **Claude dice que no ve las herramientas de Edits:** Edits está cerrada o el servidor está apagado. Ábrela, revisa Settings → Automation y vuelve a probar `/mcp`.
- **Una función no está disponible por automatización:** las herramientas que expone Edits pueden cambiar según la pantalla en la que estés y la versión de la app. Claude te dirá qué falta; hazlo a mano en Edits y dile "sigue".
- **El corte quedó raro:** casi siempre es por un brief incompleto (falta la toma o la duración de un bloque). Corrige el brief y repite desde la fase 2.
