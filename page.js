// The list is in content.js, which fastdl.py writes. Names and authors are always put as text, never as HTML.
"use strict";

const TEXTS = {
  en: {
    other: "Español", sign: "Left 4 Dead 2", title: "The custom files of my server", lead: "Characters, dances and sounds that the game downloads by itself when you join. There is nothing to install.",
    facts: (n, files, size) => `${n} things · ${files} files · ${size}`, resting: "The server is resting for now. It will come back.", has: "What there is", all: "All", kinds: { character: "Characters", animation: "Animations", sound: "Sounds", map: "Maps", other: "Other" },
    by: "By", pending: "Credit pending", tell: "Do you know who made it?", files: n => n === 1 ? "1 file" : `${n} files`,
    creditsTitle: "Made by others", credits1: "I did not make these files. They were made by other people, who shared them in public, and they belong to them.",
    credits2: "Here they are only for playing on my server. It is free: I do not sell them and I do not charge for using them.",
    credits3: "If something is yours and you want your name on it, another link, or to have it taken down, tell me and I will do it.", contact: "Tell me about a file",
    helpTitle: "Do you see errors or no textures?", help1: "Type this in the console of the game and join again:", help2: "The first time takes a little longer. Afterwards, they are already on your computer.",
    footer: "A fan project without profit. It is not affiliated with Valve or with the owners of the characters, whose names and brands belong to them.",
  },
  es: {
    other: "English", sign: "Left 4 Dead 2", title: "Los archivos de mi servidor", lead: "Personajes, bailes y sonidos que el juego descarga solo al entrar. No tienes que instalar nada.",
    facts: (n, files, size) => `${n} cosas · ${files} archivos · ${size}`, resting: "El servidor está en pausa por ahora. Volverá.", has: "Qué hay", all: "Todo", kinds: { character: "Personajes", animation: "Animaciones", sound: "Sonidos", map: "Mapas", other: "Otros" },
    by: "De", pending: "Crédito pendiente", tell: "¿Sabes quién lo hizo?", files: n => n === 1 ? "1 archivo" : `${n} archivos`,
    creditsTitle: "Hechos por otras personas", credits1: "Yo no hice estos archivos. Los hicieron otras personas, que los compartieron en público, y son suyos.",
    credits2: "Aquí están solo para jugar en mi servidor. Es gratis: no los vendo ni cobro por usarlos.",
    credits3: "Si algo es tuyo y quieres que ponga tu nombre, otro enlace o que lo quite, dímelo y lo hago.", contact: "Avisar sobre un archivo",
    helpTitle: "¿Ves errores o faltan texturas?", help1: "Escribe esto en la consola del juego y vuelve a entrar:", help2: "La primera vez tarda un poco más. Después ya los tienes en tu equipo.",
    footer: "Un proyecto de fans, sin ánimo de lucro. No está afiliado a Valve ni a los dueños de los personajes, cuyos nombres y marcas son suyos.",
  },
};
const ISSUES = "https://github.com/Gitnameb/fast-dl/issues/new";
// Whether the server is open. Without players, the page says that it is resting.
const IS_OPEN = false;
let language = navigator.language?.startsWith("es") ? "es" : "en", kind = "";

function h(tag, props, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
}
function size(bytes) {
  const [value, unit] = bytes < 1e6 ? [bytes / 1e3, "KB"] : [bytes / 1e6, "MB"];
  return `${value.toLocaleString(language, { maximumFractionDigits: unit === "MB" ? 1 : 0 })} ${unit}`;
}
function draw() {
  const t = TEXTS[language];
  document.documentElement.lang = language;
  document.title = `${t.title} · Left 4 Dead 2`;
  document.querySelectorAll("[data-text]").forEach(node => node.textContent = t[node.dataset.text]);
  document.getElementById("language").textContent = t.other;
  document.getElementById("status").textContent = t.resting;
  document.getElementById("status").hidden = IS_OPEN;
  const total = key => CONTENT.reduce((sum, item) => sum + item[key], 0);
  document.getElementById("facts").textContent = t.facts(CONTENT.length, total("files"), size(total("size")));
  const kinds = Object.keys(t.kinds).filter(k => CONTENT.some(item => item.kind === k));
  document.getElementById("filters").replaceChildren(...["", ...kinds].map(k => {
    const button = h("button", { type: "button", onclick: () => { kind = k; draw(); } }, k ? t.kinds[k] : t.all);
    button.setAttribute("aria-pressed", k === kind);
    return button;
  }));
  document.getElementById("items").replaceChildren(...CONTENT.filter(item => !kind || item.kind === kind).map(item => {
    const link = (href, text) => h("a", { href, rel: "noopener noreferrer" }, text);
    const credit = item.author ? [`${t.by} `, item.link.startsWith("https://") ? link(item.link, item.author) : item.author]
      : [h("span", { className: "pending" }, t.pending), h("small", {}, link(`${ISSUES}?title=${encodeURIComponent(item.name)}`, t.tell))];
    return h("li", {}, h("div", {}, h("b", {}, item.name), h("small", {}, item.from)), h("div", { className: "kind" }, t.kinds[item.kind]), h("div", { className: "credit" }, ...credit), h("div", { className: "size" }, size(item.size), " ", h("small", {}, t.files(item.files))));
  }));
}
document.getElementById("language").onclick = () => { language = language === "es" ? "en" : "es"; draw(); };
draw();
