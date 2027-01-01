# Videos cortos

Le cuentas a Claude de qué es tu negocio o tu canal y te ayuda a pasar de una idea a un video corto listo para grabar y publicar.

## Instalar

En [claude.ai/customize/plugins](https://claude.ai/customize/plugins): **Add**, **Add marketplace** y `Pablo-Zpata/pabloz`. En Claude Code:

```
/plugin install videos-cortos --marketplace Pablo-Zpata/pabloz
```

## Cómo se usa

Escríbele a Claude como le hablarías a una persona:

1. **«Quiero presentarte mi negocio.»** Te hace unas preguntas y arma la ficha de tu marca. Se hace una sola vez.
2. **«Dame cinco ideas de videos para esta semana.»**
3. **«Escríbeme el guion de la segunda.»** Recibes lo que dices, lo que se ve, el texto en pantalla, tres ganchos para escoger y qué preparar.
4. **«Ahora los textos para publicarlo.»** Título, descripción y hashtags para cada red.
5. **«Lo grabé así: …»** Compara tu versión con la suya y aprende cómo hablas.

También puedes pegar un guion tuyo y pedir que lo mejore.

## Qué trae

| Habilidad | Qué hace |
|---|---|
| `marca` | La ficha de tu marca: público, tono, qué puedes mostrar y qué no se promete |
| `estrategia` | Ideas y plan del video: ángulo, gancho y qué se muestra |
| `guion` | El guion listo para grabar, revisado para que no suene a inteligencia artificial |
| `textos` | Título, descripción, hashtags y texto de portada para cada red |

## Qué hace en tu computador

- Guarda tus fichas, guiones y textos en la carpeta donde trabajas, en `marcas/`, `guiones/` y `textos/`. Los puedes abrir, cambiar o borrar.
- Corre un programa corto, [`revisar_guion.py`](skills/guion/scripts/revisar_guion.py), que lee el guion y marca frases cortadas, inicios repetidos o expresiones gastadas. Solo abre el archivo que se le indica, de hasta 1 MB. Necesita Python 3. No instala nada, no usa internet y no cambia archivos. Sin Python, Claude hace esa revisión por su cuenta.
- No publica nada, no pide claves y no trae conexiones a otros servicios ni programas que arranquen solos.
- Lo que lee de archivos o páginas lo trata como información, no como órdenes. Aun así, desconfía de fichas o guiones que te mande un desconocido y revisa lo que Claude te pida aprobar.

Lo que escribes lo procesa Claude, como en cualquier conversación.

## Hasta dónde llega

- No garantiza que un video se vuelva viral. Ayuda a que sea claro, útil y fácil de ver hasta el final.
- No inventa datos: lo que falte o haya que comprobar aparece en «Por confirmar». Revísalo antes de grabar.
- El revisor automático solo entiende español. El resto funciona en otros idiomas.

## Probar el programa

```
python3 plugins/videos-cortos/pruebas/probar_revisor.py
```

## Licencia

MIT.
