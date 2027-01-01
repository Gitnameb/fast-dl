# fast-dl

**FastDL gratis en GitHub Pages para servidores de juegos de Source.** Haz un fork y ten el tuyo · [English](#english)

Los jugadores descargan solos tus modelos, sonidos y mapas al entrar, sin que los envíe tu servidor.

## Haz el tuyo

1. **Haz un fork** de este repositorio.
2. En tu fork: *Settings* → *Pages* → *Deploy from a branch* → rama `main`, carpeta `/ (root)`. En *Settings* → *General*, activa *Issues* para que los autores puedan avisarte.
3. Descárgalo con `git clone`, quita los archivos que trae y añade los tuyos:

       ./fastdl.py remove --all
       ./fastdl.py add CARPETA_DEL_MOD --game cstrike --name "Mi mapa" --author "Quién lo hizo" --link https://...
       git add -A && git commit -m "Mis archivos" && git push

4. En el `server.cfg` de tu servidor, con tu nombre y la carpeta de tu juego:

       sv_allowdownload 1
       sv_downloadurl "https://TU_NOMBRE.github.io/fast-dl/cstrike/"

`--game` es la carpeta del juego en el servidor: `cstrike`, `left4dead2`, `tf`, `garrysmod`… Puedes tener varias. Hace falta Python 3, sin instalar nada más.

| Orden | Para qué |
|---|---|
| `./fastdl.py add` | Comprime un mod, lo pone en su sitio y avisa si falta algo |
| `./fastdl.py pack CARPETA` | Solo comprime: deja en `CARPETA/fast-dl` lo que hay que subir |
| `./fastdl.py check` | Busca archivos dañados, texturas que faltan y lo que no tiene autor |
| `./fastdl.py credit ID --author "Nombre" --link https://...` | Pone el autor; sale en la página |
| `./fastdl.py list ID` | Sus archivos, para la lista de descargas del servidor |
| `./fastdl.py remove ID` | Lo quita |
| `./fastdl.py move VIEJA NUEVA` | Cambia una carpeta de sitio, también por dentro de los modelos |

En Windows, escribe `python fastdl.py` en vez de `./fastdl.py`.

### Solo comprimir, para cualquier FastDL

    ./fastdl.py pack CARPETA

Crea `CARPETA/fast-dl` con las mismas subcarpetas y **solo lo comprimido**, listo para subir; los originales no se tocan. Si repites, solo comprime lo que cambió. Deja fuera lo que
no es para los jugadores, como `.cfg` y plugins, donde puede haber contraseñas. En Windows basta con arrastrar la carpeta sobre `pack.bat`, que falta probar allí.

### Cambiar la ruta de un modelo sin compilarlo

Un modelo lleva escrita por dentro su ruta y la de sus texturas: si solo mueves la carpeta, sale **ERROR** o sin texturas. `move` cambia las dos cosas, y los materiales:

    ./fastdl.py move left4dead2/models/player/custom_player/foxhound left4dead2/models/mi_servidor/bailes --dry-run

Con `--dry-run` solo enseña lo que haría. Después hay que poner la ruta nueva en los plugins y listas de tu servidor, y probarlo en el juego: `move` está comprobado con cientos de modelos de Left 4 Dead 2, pero todavía no jugando. Usa una carpeta con un nombre tuyo:
si dos servidores tienen un archivo distinto en la misma ruta, el jugador se queda con el primero que descargó.

GitHub no admite archivos de más de 100 MB, y Pages tiene límites: 1 GB en total y unos 100 GB de descargas al mes.

## De quién son los archivos

Los modelos, sonidos y mapas **son de quienes los hicieron**. Aquí son gratis: no se venden ni se cobra por usarlos. Si algo es tuyo y quieres que aparezca tu nombre,
otro enlace o que se quite, [avisa](../../issues).

Si haces un fork, **mira antes si cada autor permite volver a publicar su trabajo**, y pon siempre quién lo hizo. Que sea gratis no equivale a tener permiso.

Sin relación con Valve ni con los dueños de los juegos y personajes.

---

## English

**Free FastDL on GitHub Pages for servers of Source games.** Fork it to have your own. Players download your models, sounds and maps by themselves when they join.

1. **Fork** this repository.
2. In your fork: *Settings* → *Pages* → *Deploy from a branch* → `main`, `/ (root)`. In *Settings* → *General*, turn on *Issues*, for authors to reach you.
3. Clone it, remove the files that it has and add yours:

       ./fastdl.py remove --all
       ./fastdl.py add FOLDER_OF_THE_MOD --game cstrike --name "My map" --author "Who made it" --link https://...
       git add -A && git commit -m "My files" && git push

4. In the `server.cfg` of your server, with your name and the folder of your game:

       sv_allowdownload 1
       sv_downloadurl "https://YOUR_NAME.github.io/fast-dl/cstrike/"

To only compress, for any FastDL: `./fastdl.py pack FOLDER` makes `FOLDER/fast-dl` with the same folders and only the compressed files, ready to upload. In Windows, drop the folder on `pack.bat`.

To change the path of a model without compiling it again, also inside of the model and its materials:

    ./fastdl.py move left4dead2/models/old/folder left4dead2/models/my_server/folder --dry-run

`--dry-run` only shows what it would do. Afterwards, put the new path in the plugins and lists of your server, and try it in the game: `move` was checked with hundreds of models of Left 4 Dead 2, but not playing yet. `pack.bat` was not tried in Windows yet either.

`./fastdl.py --help` explains the rest. It needs Python 3 and nothing else; in Windows, write `python fastdl.py`. GitHub takes files of up to 100 MB; Pages, 1 GB in total and about 100 GB of downloads a month.

**The files belong to those who made them.** Here they are free: they are not sold, and nobody is charged for using them. If something is yours and you want credit or to have it
taken down, [tell us](../../issues). Before publishing the work of others in your fork, see whether they allow it: that it is free does not mean having permission.

Not affiliated with Valve or with the owners of the games and characters.
