// It names no game and no server, so a fork can use it as it is: the links go to the repository that it is in.
// The authors are in content.js, which fastdl.py writes, and show once they are known.
"use strict";

const TEXTS = {
  en: {
    other: "Español", lead: "Files that a game downloads by itself when joining a server. Players have nothing to install.",
    ownTitle: "Make your own", own: "It is free, and works with the servers of Source games.",
    step1: "Fork the repository and turn on GitHub Pages in its settings.", step2: "Remove the files that it has and add yours.", step3: "Put this in the configuration of your server:", name: "YOUR_NAME", folder: "GAME_FOLDER", code: "See the code and the guide",
    creditsTitle: "Whose files they are", credits1: "The models, sounds and maps belong to those who made them. Here they are free: they are not sold, and nobody is charged for using them.",
    credits2: "If something is yours and you want your name on it, another link, or to have it taken down, tell us.", contact: "Tell about a file",
    footer: "Not affiliated with Valve or with the owners of the games and characters, whose names and brands belong to them.",
  },
  es: {
    other: "English", lead: "Archivos que un juego descarga solo al entrar en un servidor. Los jugadores no tienen que instalar nada.",
    ownTitle: "Haz el tuyo", own: "Es gratis y sirve para los servidores de juegos de Source.",
    step1: "Haz un fork del repositorio y activa GitHub Pages en sus ajustes.", step2: "Quita los archivos que trae y añade los tuyos.", step3: "Pon esto en la configuración de tu servidor:", name: "TU_NOMBRE", folder: "CARPETA_DEL_JUEGO", code: "Ver el código y la guía",
    creditsTitle: "De quién son los archivos", credits1: "Los modelos, sonidos y mapas son de quienes los hicieron. Aquí son gratis: no se venden ni se cobra por usarlos.",
    credits2: "Si algo es tuyo y quieres que aparezca tu nombre, otro enlace o que se quite, avisa.", contact: "Avisar sobre un archivo",
    footer: "Sin relación con Valve ni con los dueños de los juegos y personajes, cuyos nombres y marcas son suyos.",
  },
};
// NAME.github.io/REPOSITORY/ is github.com/NAME/REPOSITORY. Anywhere else, such as on trying it, the original one.
const [owner] = location.hostname.split("."), [folder] = location.pathname.split("/").filter(Boolean);
const isPages = location.hostname.endsWith(".github.io");
const repository = isPages ? `https://github.com/${owner}/${folder && folder !== "index.html" ? folder : location.hostname}` : "https://github.com/Gitnameb/fast-dl";
let language = navigator.language?.startsWith("es") ? "es" : "en";

function h(tag, props, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
}
function draw() {
  const t = TEXTS[language], get = id => document.getElementById(id);
  document.documentElement.lang = language;
  document.querySelectorAll("[data-text]").forEach(node => node.textContent = t[node.dataset.text]);
  document.querySelectorAll("[data-link]").forEach(node => node.href = repository + node.dataset.link);
  get("language").textContent = t.other;
  get("server").textContent = `sv_allowdownload 1\nsv_downloadurl "https://${t.name}.github.io/fast-dl/${t.folder}/"`;
  const known = CONTENT.filter(item => item.author);
  get("authors").hidden = known.length === 0;
  get("authors").replaceChildren(...known.map(item => h("li", {}, item.name, " · ", item.link.startsWith("https://") ? h("a", { href: item.link, rel: "noopener noreferrer" }, item.author) : item.author)));
}
document.getElementById("language").onclick = () => { language = language === "es" ? "en" : "es"; draw(); };
draw();
