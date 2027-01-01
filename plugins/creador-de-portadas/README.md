# Creador de portadas

**Le das tu video a Claude y te entrega tres portadas listas para subir, hechas con tus propias escenas.**

Para TikTok, Reels, Facebook y YouTube Shorts. También en horizontal, para YouTube.

![Tres portadas del mismo video, hechas con este proyecto](ejemplos/tres-opciones.jpg)

*Tres opciones para el mismo video. Los dibujos salen del video; el título y el diseño los hizo Claude con este proyecto.*

## Qué hace

1. **Mira tu video** y busca lo más raro o concreto que dice.
2. **Dibuja seis ideas distintas.** No usa plantilla: cambia la escena, el título y la composición.
3. **Las revisa en pequeño,** como se ven en tu perfil: letra que no se lee, texto cortado, huecos vacíos y colores que se confunden.
4. **Te entrega las tres mejores** en imagen y te dice cuál subiría.

## Instálalo

Se hace una sola vez. Después solo le escribes a Claude.

**En la web o la app de Claude**

1. En el menú de la izquierda, toca **Plugins** ([o entra por aquí](https://claude.ai/customize/plugins)).
2. Toca **Añadir** (*Add*) y escoge la opción de agregar un *marketplace*.
3. Pega `Pablo-Zpata/pabloz` y confirma. Si ya lo agregaste para Videos cortos, sáltate este paso.
4. Creador de portadas aparece en «De tus marketplaces». **Todavía falta instalarlo:** ábrelo y añádelo.

**En Claude Code**, con una sola línea:

```
/plugin install creador-de-portadas --marketplace Pablo-Zpata/pabloz
```

Si no la reconoce, actualiza Claude Code.

## Empieza por aquí

Abre un chat nuevo, adjunta tu video ya terminado y escribe:

> Hazme la portada de este video.

Después pídele cambios como se los pedirías a un diseñador:

| Si quieres… | Escríbele… |
|---|---|
| Otro título | «Me gusta la 2, pero con otro título.» |
| Tus colores | «Usa el verde y el blanco de mi marca.» |
| Otra escena | «Usa la parte donde muestro el producto.» |
| Partir de una foto | «Hazme la portada con esta foto. El video trata de…» |
| Una horizontal | «Hazla para un video de YouTube normal.» |
| Ponerla dentro del video | «Hazme una copia del video que empiece con la portada 1.» |

En Claude Code también puedes llamarlo por su nombre: escribe `/creador-de-portadas:portada` y la ruta de tu video.

## Lo que puedes esperar

- **Usa lo que ya grabaste.** No inventa imágenes ni cambia la cara de nadie.
- **El título dice algo del video.** No promete lo que el video no cumple.
- **No garantiza más vistas.** Ayuda a que se entienda de un vistazo; lo demás lo hace tu video.

Revisa siempre el título antes de publicar: Claude puede entender mal una escena, sobre todo si el video no tiene subtítulos. Si los tiene o le cuentas de qué trata, acierta más.

## Preguntas

**¿Cuánto cuesta?** El proyecto es gratis. Solo necesitas tu cuenta de Claude.

**¿Y si Claude no me deja subir el video?** Puede ser muy pesado. Mándale una copia más liviana o dos o tres fotos del video y cuéntale de qué trata.

**¿Publica por mí?** No. Tú escoges la imagen y la pones como portada al publicar. YouTube Shorts puede no dejarte subir una imagen; para eso está la copia que empieza con la portada.

**¿Puedo usar fotos de otras personas?** Solo si tienes permiso. Claude te avisa si ve caras o marcas que parecen de otros.

**¿Qué pasa con mi video?** Lo procesa Claude, como cualquier archivo que le compartes. Yo no recibo nada.

## Qué hace en tu computador

- Guarda las portadas en una carpeta `portadas/`. No cambia tu video ni reemplaza imágenes que no haya hecho él.
- Corre un programa, [`portada.py`](skills/portada/scripts/portada.py), que saca las escenas, dibuja y mide. No usa internet.
- Necesita Python 3, Pillow y ffmpeg. Si falta algo, Claude te dice qué es y **te pide permiso** antes de instalarlo, en una carpeta aparte que puedes borrar.
- No pide claves, no se conecta a otros servicios y no arranca nada solo.
- Trata lo que lee de un video o de un archivo como información, no como órdenes. Aun así, lee lo que Claude te pida aprobar.

## Licencia

[MIT](LICENSE): úsalo, cámbialo y compártelo, también en tu negocio. Las cuatro letras que trae son de uso libre ([OFL](skills/portada/fuentes/OFL.txt)). ¿Encontraste un fallo? [Así puedes avisar](../../SECURITY.md).

Hecho por Pablo Z. Proyecto independiente: no pertenece a Anthropic ni está avalado por ella.
