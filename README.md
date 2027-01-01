# fast-dl

Los archivos que descarga el juego al entrar a mi servidor de **Left 4 Dead 2**. La página: **https://gitnameb.github.io/fast-dl/**

## De quién son · Whose they are

**Yo no hice los modelos, animaciones ni sonidos.** Son de sus autores, que los compartieron en público. Aquí están solo para mi servidor, gratis:
no los vendo ni cobro por usarlos. Si algo es tuyo y quieres que ponga tu nombre, otro enlace o que lo quite, [avísame](https://github.com/Gitnameb/fast-dl/issues/new).

**I did not make the models, animations or sounds.** They belong to their authors, who shared them in public. They are here only for my server, for free: I do not
sell them or charge for using them. If something is yours and you want credit, another link, or to have it taken down, [tell me](https://github.com/Gitnameb/fast-dl/issues/new).

No estoy afiliado a Valve ni a los dueños de los personajes · Not affiliated with Valve or with the owners of the characters.

## Añadir algo

Antes de subirlo, mira en la página del autor si permite volver a publicarlo; si no lo dice, pregúntale. Después, con el mod ya descomprimido:

    ./fastdl.py add CARPETA --name "Jinx" --kind character --from "League of Legends" --author "Quién lo hizo" --link https://...
    git add -A && git commit -m "Add Jinx" && git push

Lo comprime, lo pone en su sitio, lo apunta en `content.js` y avisa si falta alguna textura. `--kind` puede ser `character`, `animation`, `sound`, `map` u `other`.

| Orden | Para qué |
|---|---|
| `./fastdl.py check` | Busca archivos dañados, texturas que faltan y lo que no tiene autor |
| `./fastdl.py credit jinx --author "Nombre" --link https://...` | Pone el autor de algo que ya está; sale en la página |
| `./fastdl.py list jinx` | Sus archivos, para la lista de descargas del servidor |

## En el servidor

Ahora está en pausa. Al volver a abrirlo, pon `IS_OPEN = true` en `page.js` y la página dejará de decirlo.

En `server.cfg`:

    sv_allowdownload 1
    sv_downloadurl "https://gitnameb.github.io/fast-dl/left4dead2/"

**No cambies el nombre del repositorio ni las rutas de `left4dead2/`**: con el servidor abierto, los jugadores dejarían de descargar los archivos. GitHub no admite archivos de más de 100 MB.
