// It tells nothing that changes with each file. The authors are in content.js, which fastdl.py writes, and show once they are known.
"use strict";

const TEXTS = {
  en: {
    other: "Español", title: "The custom files of my server", lead: "The game downloads them by itself when you join. There is nothing to install.",
    resting: "The server is resting for now. It will come back.",
    creditsTitle: "Made by others", credits1: "I did not make these files. They were made by other people, who shared them in public, and they belong to them.",
    credits2: "Here they are only for playing on my server. It is free: I do not sell them and I do not charge for using them.",
    credits3: "If something is yours and you want your name on it, another link, or to have it taken down, tell me and I will do it.", contact: "Tell me about a file",
    thanks: "Thanks to", footer: "A fan project without profit. It is not affiliated with Valve or with the owners of the characters, whose names and brands belong to them.",
  },
  es: {
    other: "English", title: "Los archivos de mi servidor", lead: "El juego los descarga solo al entrar. No tienes que instalar nada.",
    resting: "El servidor está en pausa por ahora. Volverá.",
    creditsTitle: "Hechos por otras personas", credits1: "Yo no hice estos archivos. Los hicieron otras personas, que los compartieron en público, y son suyos.",
    credits2: "Aquí están solo para jugar en mi servidor. Es gratis: no los vendo ni cobro por usarlos.",
    credits3: "Si algo es tuyo y quieres que ponga tu nombre, otro enlace o que lo quite, dímelo y lo hago.", contact: "Avisar sobre un archivo",
    thanks: "Gracias a", footer: "Un proyecto de fans, sin ánimo de lucro. No está afiliado a Valve ni a los dueños de los personajes, cuyos nombres y marcas son suyos.",
  },
};
// Whether the server is open. Without players, the page says that it is resting.
const IS_OPEN = false;
let language = navigator.language?.startsWith("es") ? "es" : "en";

function h(tag, props, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
}
function draw() {
  const t = TEXTS[language], get = id => document.getElementById(id);
  document.documentElement.lang = language;
  document.title = t.title;
  document.querySelectorAll("[data-text]").forEach(node => node.textContent = t[node.dataset.text]);
  get("language").textContent = t.other;
  get("status").textContent = t.resting;
  get("status").hidden = IS_OPEN;
  const known = CONTENT.filter(item => item.author);
  get("thanks").hidden = known.length === 0;
  get("authors").replaceChildren(...known.map(item => h("li", {}, item.link.startsWith("https://") ? h("a", { href: item.link, rel: "noopener noreferrer" }, item.author) : item.author, ` · ${item.name}`)));
}
document.getElementById("language").onclick = () => { language = language === "es" ? "en" : "es"; draw(); };
draw();
