# Videos cortos

**Cuéntale a Claude qué vendes. Te entrega un guion que puedes grabar hoy con tu celular.**

Sabes de lo tuyo, pero a la hora de grabar no sabes qué decir. Y cuando le pides ayuda a una inteligencia artificial, te devuelve un anuncio que nadie diría en voz alta.

Videos cortos le enseña a Claude a preguntarte por tu negocio y a escribir como hablas tú: qué decir, qué mostrar y qué poner al publicar.

## Mira lo que recibes

Una floristería escribió esto:

> Tengo una floristería de barrio y quiero más pedidos por WhatsApp. Escríbeme un guion corto para un reel sobre cómo hacer que un ramo dure más.

Y recibió un video de 35 segundos, escena por escena. Así empieza:

| Tiempo | Qué muestras | Qué dices |
|---|---|---|
| 0–4 s | Sacas el ramo de un florero con agua turbia. | «Si tu ramo se cae a los tres días, mira el agua del florero.» |
| 4–11 s | La punta de un tallo, oscura y blanda. | «¿Por qué se dobla si el florero está lleno? Porque con el agua sucia la punta del tallo se tapa y la flor deja de beber.» |
| 11–17 s | Tus manos quitan las hojas de abajo. | «Entonces lo primero es quitar las hojas que quedan bajo el agua, porque son las que se pudren y la ensucian.» |

Y así termina:

> «Si quieres uno para esta semana, escríbenos RAMO por WhatsApp y te mostramos las flores que tenemos hoy.»

También recibió otros dos comienzos para escoger, qué tener a mano, qué confirmar antes de grabar y el texto para publicarlo.

*Guion hecho con este proyecto, resumido. La floristería es inventada.*

## Para quién es

- **Tienes un negocio** y quieres que te escriban, te visiten o te compren.
- **Tienes un canal** y se te acaban las ideas.
- **Manejas las redes de otros** y necesitas que cada marca suene distinta.

No necesitas saber de marketing ni de programación.

## Instálalo

Se hace una sola vez. Después solo le escribes a Claude.

**En la web o la app de Claude**

1. En el menú de la izquierda, toca **Plugins** ([o entra por aquí](https://claude.ai/customize/plugins)).
2. Toca **Añadir** (*Add*) y escoge la opción de agregar un *marketplace*.
3. Pega `Pablo-Zpata/pabloz` y confirma.
4. Videos cortos aparece en «De tus marketplaces». **Todavía falta instalarlo:** ábrelo y añádelo.

**En Claude Code**, con una sola línea:

```
/plugin install videos-cortos --marketplace Pablo-Zpata/pabloz
```

Si no la reconoce, actualiza Claude Code.

Si tu cuenta es de una empresa, puede que un administrador tenga que permitirlo.

## Empieza por aquí

Abre un chat nuevo, copia esto, cambia lo que está entre corchetes y envíaselo a Claude:

> Quiero presentarte mi negocio: vendo [qué vendes] a [quién te compra] y busco [más mensajes, visitas o ventas].

Claude te hace unas preguntas y arma la ficha de tu marca, para que no tengas que explicarle todo cada vez. Si trabajas en una carpeta, la guarda ahí. Si usas el chat, guárdala tú y adjúntala la próxima vez.

Después pídele lo que necesites:

| Si quieres… | Escríbele… |
|---|---|
| Ideas | «Dame cinco ideas de videos para esta semana.» |
| Un guion | «Escríbeme el guion de la segunda idea.» |
| Arreglar el tuyo | «Mejora este guion sin que deje de sonar a mí: [pégalo]» |
| Publicarlo | «Ya grabé el video. Dame los textos para TikTok, Instagram y YouTube.» |
| Que aprenda de ti | «Lo grabé así: [pega lo que dijiste]. Tenlo en cuenta para el próximo.» |

## Lo que puedes esperar

- **Suena a persona.** Son frases que puedes decir sin leer.
- **Se graba con lo que tienes:** un celular, un lugar y pocas tomas.
- **No inventa** precios, clientes ni resultados. Lo que debas comprobar te lo dice antes de grabar.
- **No promete volverte viral.** Nadie puede hacerlo.

## Preguntas

**¿Cuánto cuesta?** El proyecto es gratis. Solo necesitas tu cuenta de Claude.

**¿Publica por mí?** No. Tú revisas, grabas y publicas.

**¿Hace la portada o edita el video?** No edita. Te sugiere frases para la portada; la imagen la hace [Creador de portadas](../creador-de-portadas/README.md), que también es gratis.

**¿Sirve para cualquier negocio?** Sí. En salud, dinero o leyes, pide que un profesional confirme lo que vas a decir.

**¿Qué pasa con lo que le cuento?** Lo procesa Claude, como cualquier conversación. Yo no recibo nada.

## Qué hace en tu computador

- Si trabajas en una carpeta, guarda ahí tus fichas, guiones y textos, en `marcas/`, `guiones/` y `textos/`. Los puedes abrir, cambiar o borrar.
- Corre un programa corto, [`revisar_guion.py`](skills/guion/scripts/revisar_guion.py), que busca frases cortadas, repetidas o gastadas. Solo abre el guion que se le indica, no cambia archivos ni usa internet. Necesita Python 3; si no lo tienes, Claude hace esa revisión por su cuenta.
- No pide claves, no se conecta a otros servicios y no arranca nada solo.
- Trata lo que lee de otros archivos como información, no como órdenes. Aun así, desconfía de fichas o guiones que te mande un desconocido y lee lo que Claude te pida aprobar.

El revisor automático solo entiende español. Lo demás funciona en otros idiomas.

## Licencia

[MIT](LICENSE): úsalo, cámbialo y compártelo, también en tu negocio. ¿Encontraste un fallo? [Así puedes avisar](../../SECURITY.md).

Hecho por Pablo Z. Proyecto independiente: no pertenece a Anthropic ni está avalado por ella.
