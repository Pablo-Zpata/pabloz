# Cómo se escribe una portada

El archivo va en la misma carpeta donde quedan las imágenes. Las rutas se leen desde ahí.

```json
{"video": "../../mi-video.mp4", "nombre": "boceto", "formato": "vertical",
 "opciones": [
  {"fondo": {"color": "#FFC800", "color2": "#FF8A00"},
   "capas": [
    {"tipo": "forma", "forma": "rayos", "x": 0.5, "y": 0.55, "color": "#FFFFFF", "opacidad": 0.25},
    {"tipo": "imagen", "segundo": 12.5, "zona": [0.2, 0.3, 0.8, 0.9], "recorte": "fondo", "x": 0.5, "y": 0.62, "ancho": 0.95, "contorno": 0.012},
    {"tipo": "texto", "texto": "Tu planta se", "x": 0.5, "y": 0.2, "ancho": 0.7, "alto": 0.08},
    {"tipo": "texto", "texto": "*ahoga*", "x": 0.5, "y": 0.3, "ancho": 0.94, "alto": 0.2, "giro": 3}]}]}
```

Las capas se dibujan en orden: la primera queda detrás. **Todas las medidas van de 0 a 1**: `x` y `y` son el centro de la capa, `ancho` y `alto` son partes del ancho y del alto de la portada. `formato` también puede ser `horizontal` (YouTube normal).

## Fondo
- De una escena: `{"segundo": 3.5, "zona": [izquierda, arriba, derecha, abajo]}`. `zona` es la parte de la escena que debe verse; se completa sin deformar. También `{"imagen": "foto.jpg"}`.
- Liso: `{"color": "#15151A"}`, y con `color2` hace un degradado.

## `imagen`: una escena o foto encima
- `segundo` o `imagen`, `zona`, `x`, `y`, `ancho`, `giro`. El alto sale solo.
- `recorte`:
  - `"fondo"` quita el fondo cuando es liso o casi liso (dibujos, producto sobre una pared). `tolerancia` (40) sube si queda fondo y baja si se come al sujeto.
  - una lista de puntos `[[x, y], …]` con las medidas de la cuadrícula sigue la silueta a mano. Sirve con objetos en fondos revueltos: 20 a 40 puntos, un poco por dentro del borde.
  - `"circulo"` o `"redondeado"`.
- `contorno`: borde de calcomanía (0.008 a 0.015), con `color_contorno`. Disimula un recorte imperfecto.
- `bordes_suaves: true` funde la escena con el fondo. `sombra: false` la quita.

Fondo e imagen aceptan `espejo`, `desenfoque` (0 a 1), `brillo`, `contraste`, `saturacion` (1 es normal), `tinte` y `fuerza_tinte`. No uses `espejo` si hay letras en la escena.

## `texto`
- Llena la caja de `ancho` × `alto` con la letra más grande que quepa. `|` corta la línea; `*así*` sale en el color `resalte`.
- Para que una palabra mande, ponla en su propia capa. Con `llenar: true`, cada línea crece hasta el ancho.
- `fuente`: `anton` (alta y fuerte), `lilita` (redonda, divertida), `archivo` (ancha, seria), `serif` (elegante), o la ruta de un `.ttf` de la marca.
- `apoyo: true`: línea de contexto (nombre, lugar, año). Puede ser más pequeña que el título, sin pasar de una por portada.
- `color`, `resalte`, `borde` (color, o `false`), `grosor` (0.06), `caja` (color detrás de cada línea), `giro`, `alinear` (`izquierda`, `centro`, `derecha`), `mayusculas: false`, `interlinea`, `sombra`.

## `forma`
- `rect` y `circulo`: `x`, `y`, `ancho`, `alto`, `color`, `opacidad`, `giro`, `radio`. Con `hueco: true` solo el borde, de `grosor` 0.012.
- `flecha`: `"de": [x, y], "a": [x, y]`, `curva` (-1 a 1), `grosor`, `color`.
- `rayos`: salen de `x`, `y`. Con `opacidad` baja, de fondo.

## `degradado` y `difuminar`
- `{"tipo": "degradado", "desde": "abajo", "hasta": 0.6, "fuerza": 0.95, "color": "#14060A"}` funde un lado de la escena hacia un color para que el título se lea encima. Usa un tono oscuro de la misma foto.

Foto con título, completa:
```json
{"fondo": {"segundo": 8, "zona": [0.1, 0, 0.9, 0.75]}, "capas": [
  {"tipo": "degradado", "desde": "abajo", "hasta": 0.62, "fuerza": 0.97, "color": "#14060A"},
  {"tipo": "texto", "texto": "Nombre · Lugar 1998", "apoyo": true, "y": 0.535, "ancho": 0.6, "alto": 0.032, "borde": false},
  {"tipo": "texto", "texto": "Lo encerraron en", "y": 0.60, "ancho": 0.86, "alto": 0.085, "borde": false},
  {"tipo": "texto", "texto": "su restaurante", "y": 0.71, "ancho": 0.9, "alto": 0.13, "caja": "#FFD400", "color": "#14060A"}]}
```
- `{"tipo": "difuminar", "zona": [0, 0.7, 1, 0.8]}` borra un letrero o subtítulo que no se pudo evitar. Último recurso: se nota.
