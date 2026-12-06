# Flujo de producción con Edits

Cómo pasa una idea de Danni con doble nn a un reel publicado usando **Edits**, la app de edición de video de Instagram (Meta).

> Edits no tiene API pública. Esta "integración" es un flujo de trabajo: el repo guarda la estrategia y los guiones, y Edits es donde se graba, se edita y se publica.

---

## Vista general

```
1. Señal  →  2. Doble lectura  →  3. Guion  →  4. Grabación (Edits)
   →  5. Edición (Edits)  →  6. Revisión  →  7. Publicación  →  8. Aprendizaje
```

| Paso | Dónde ocurre | Resultado |
|---|---|---|
| 1. Señal | Investigación (content-researcher, feed, noticias) | Tema o caso de marca |
| 2. Doble lectura | Método Doble NN (skill doble-lectura) | Ángulo con segunda lectura |
| 3. Guion | Repo / notas | Guion con hook, desarrollo y lección |
| 4. Grabación | Edits | Tomas en bruto |
| 5. Edición | Edits | Reel montado con subtítulos y audio |
| 6. Revisión | Checklist de este documento | Visto bueno para publicar |
| 7. Publicación | Edits → Instagram | Reel publicado |
| 8. Aprendizaje | Métricas del reel (Edits / Instagram) | Notas para la siguiente pieza |

---

## 1. Señal

Detecta algo que esté pasando: una campaña, un lanzamiento, una colaboración, un rebranding, una tendencia o algo cotidiano que pueda leerse como estrategia.

- Guarda las referencias visuales que te inspiren (otros reels, audios, formatos) en Edits para tenerlas a mano al editar.
- Anota la fuente y la fecha: la actualidad caduca rápido.

## 2. Doble lectura

Pasa la señal por el **Método Doble NN** antes de abrir la cámara:

1. **Primera lectura:** ¿Qué pasó?
2. **Segunda lectura:** ¿Qué está haciendo realmente la marca?
3. **Intención:** ¿Qué quiere provocar?
4. **Principio:** ¿Qué explica que esto funcione?
5. **Lección:** ¿Qué podemos aprender?

**Filtro obligatorio:** si no existe una segunda lectura, la idea no pasa a producción.

Asigna el **pilar editorial**:
Qué está haciendo esta marca · La estrategia que no estás viendo · Marketing de cosas normales · Danni Reviews · Danni predice.

## 3. Guion

Estructura base para un reel de 30 a 60 segundos:

| Bloque | Duración aprox. | Contenido |
|---|---|---|
| Hook | 0–3 s | La primera lectura con tensión, o la pregunta que abre la segunda |
| Contexto | 3–10 s | Qué pasó, en una frase |
| Segunda lectura | 10–35 s | Qué está haciendo realmente la marca y por qué |
| Principio | 35–50 s | El mecanismo (psicología, negocio, cultura) |
| Lección + cierre | 50–60 s | Qué aprendemos y el cierre de marca |

- Escribe el guion completo antes de grabar y divídelo en **tomas** (una idea por toma).
- Marca qué tomas llevan **B-roll** (logo, campaña, producto, captura) y cuáles van a cámara.
- Ten a mano los recursos visuales (capturas, videos de la campaña) en el teléfono antes de abrir Edits.

## 4. Grabación en Edits

- Graba directamente en Edits o importa desde la cámara del teléfono.
- Graba **toma por toma** siguiendo el guion; repite las que no queden limpias en lugar de arreglarlas en edición.
- Formato vertical 9:16, con luz frontal y audio limpio (micrófono si es posible).
- Deja un segundo de silencio al inicio y al final de cada toma para que los cortes sean más fáciles.

## 5. Edición en Edits

> **Con Claude:** si trabajas en Edits para Mac con Claude Code, sigue [Edición con Claude + Edits para Mac](edicion-con-claude.md). Lo de abajo es el orden de edición manual, que es el mismo que sigue Claude.

Orden de trabajo recomendado:

1. **Montaje:** ordena las tomas según el guion y recorta silencios y muletillas. El ritmo es rápido, pero la idea tiene que entenderse.
2. **B-roll y capturas:** superpone el material de la marca cuando la hablas, para que el espectador *vea* lo que estás leyendo.
3. **Subtítulos:** genera los subtítulos automáticos y **revísalos a mano** (nombres de marcas, tildes, términos de marketing).
4. **Texto en pantalla:** resalta la frase de la segunda lectura y la lección. Usa siempre el mismo estilo de texto para que la marca se reconozca.
5. **Audio:** si usas música, que vaya por debajo de la voz. La voz es la protagonista.
6. **Portada:** elige o diseña un frame de portada con el titular del caso.
7. **Borrador:** guarda el proyecto como borrador antes de exportar para poder volver a él.

## 6. Revisión antes de publicar

- [ ] ¿Existe una segunda lectura clara? (filtro obligatorio)
- [ ] El hook funciona en los primeros 3 segundos, incluso sin sonido.
- [ ] Los subtítulos no tienen errores (marcas, nombres, tildes).
- [ ] La lección final se entiende en una frase.
- [ ] El reel termina con un *"nunca lo había visto así"*, no con un resumen de noticias.
- [ ] La portada y el texto del post están listos.
- [ ] El pilar editorial está identificado.

## 7. Publicación

- Publica desde Edits directamente a Instagram, o exporta y publica desde la app de Instagram.
- **Captions:** uno distinto por canal (Instagram, TikTok, YouTube Shorts). Ver [Captions](captions.md) o generarlos con `/caption`.
- Comparte el reel en stories con una pregunta o encuesta relacionada.

## 8. Aprendizaje

A las 24 horas y a los 7 días, revisa las métricas del reel (en Edits o en Instagram) y anota:

| Fecha | Reel / caso | Pilar | Retención | Guardados | Compartidos | Comentarios | Qué aprendimos |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

Preguntas clave:
- ¿En qué segundo se fue la gente? ¿El hook o el contexto fueron demasiado largos?
- ¿Qué pilar genera más guardados y compartidos?
- ¿Qué tipo de segunda lectura sorprendió más?

Esos aprendizajes vuelven al paso 1 y alimentan la siguiente pieza.
