// Camada de desenho: tradução de nucleo/tela.py para JavaScript.
//
// As simulações nunca falam com o <canvas> diretamente: recebem uma Tela e chamam métodos
// como circulo, seta, texto. Os nomes, os argumentos e a ordem das chamadas ao canvas são os
// mesmos da versão Python — o teste de paridade (testes/paridade.py) confere isso.
//
// Argumentos com nome: onde o Python escreve  tela.texto(t, x, y, cor, 11, mono=True),
// o JS escreve  tela.texto(t, x, y, cor, 11, {mono: true}). Um objeto simples no fim da lista
// de argumentos é lido como os argumentos com nome. `undefined` = valor padrão; `null` = None.
"use strict";

var ESCURO = {
  fundo: "#12151A",
  superficie: "#1A1F26",
  sup2: "#202631",
  linha: "#2B323D",
  grade: "#1C2129",
  texto: "#E7E9EC",
  fraco: "#8A94A6",
  ambar: "#E8A33D",
  teal: "#5FC9C0",
  vermelho: "#D9695F",
  azul: "#6FA8F5",
  verde: "#8BC97A",
  roxo: "#B48EF0",
  rosa: "#E58FB6",
  branco: "#FFFFFF",
};

// Tema claro: mesmos nomes; os tons de destaque são mais escuros para ter contraste (≥ 4,5:1) no branco.
var CLARO = {
  fundo: "#F9FAFB",
  superficie: "#FFFFFF",
  sup2: "#EEF1F5",
  linha: "#D3D9E1",
  grade: "#E8ECF0",
  texto: "#1C2129",
  fraco: "#5E6978",
  ambar: "#A65E08",
  teal: "#0F7A71",
  vermelho: "#C2412F",
  azul: "#2B63C6",
  verde: "#357D26",
  roxo: "#7A4BC4",
  rosa: "#B8457A",
  branco: "#FFFFFF",
};

var TEMAS = { claro: CLARO, escuro: ESCURO };

// COR é o objeto que todas as simulações usam. Ao trocar de tema, o conteúdo dele é substituído
// no lugar (mesmo objeto), então toda consulta COR.x feita durante o desenho já sai na paleta nova.
var COR = Object.assign({}, CLARO);
var _TEMA = { nome: "claro" };

// cores de destaque que podem ter sido guardadas fora do desenho (ex.: séries do gráfico)
var _DESTAQUES = ["texto", "fraco", "ambar", "teal", "vermelho", "azul", "verde", "roxo", "rosa"];
var _INVERSO = {};
for (const pal of [CLARO, ESCURO]) for (const k of _DESTAQUES) _INVERSO[pal[k]] = k;

/** Troca a paleta ('claro' ou 'escuro'). Depois disso, chame sim.tema_mudou(). */
function definir_tema(nome) {
  if (!(nome in TEMAS)) nome = "claro";
  for (const k of Object.keys(COR)) delete COR[k];
  Object.assign(COR, TEMAS[nome]);
  _TEMA.nome = nome;
}

function tema() { return _TEMA.nome; }
function tema_claro() { return _TEMA.nome === "claro"; }

/** Escolhe um valor (cor fixa, tabela de cores…) de acordo com o tema atual. */
function conforme_tema(escuro, claro) { return _TEMA.nome === "claro" ? claro : escuro; }

/** Converte uma cor de destaque de qualquer paleta para a paleta atual (outras cores passam direto). */
function cor_atual(cor) {
  const k = _INVERSO[cor];
  return k ? COR[k] : cor;
}

var FONTE_SANS = "'IBM Plex Sans', 'Segoe UI', sans-serif";
var FONTE_MONO = "'IBM Plex Mono', Consolas, monospace";

var _SOBRESCRITO = { "-": "⁻", "0": "⁰", "1": "¹", "2": "²", "3": "³", "4": "⁴", "5": "⁵", "6": "⁶", "7": "⁷", "8": "⁸", "9": "⁹" };

function _valido(x) {
  return x !== null && x !== undefined && !(typeof x === "number" && !Number.isFinite(x));
}

/** Número no formato brasileiro (vírgula decimal). */
function fmt(x, casas = 2, unidade = "") {
  let s;
  if (!_valido(x)) {
    s = "—";
  } else {
    if (Math.abs(x) < 0.5 * Math.pow(10, -casas)) x = 0.0;
    s = py.fixo(x, casas).replace(".", ",");
  }
  if (unidade === "°") {   // grau de ângulo vai junto do número (45°); sem valor, só o traço
    return s !== "—" ? s + unidade : s;
  }
  return unidade ? `${s} ${unidade}` : s;
}

/** Notação científica legível: 1,23 × 10⁻⁵. */
function fmt_cient(x, sig = 3, unidade = "") {
  if (!_valido(x)) return fmt(x, 0, unidade);
  let s;
  if (x === 0) {
    s = "0";
  } else {
    let exp = Math.floor(Math.log10(Math.abs(x)));
    if (exp >= -3 && exp <= 4) {
      const casas = Math.max(0, sig - 1 - exp);
      s = py.fixo(x, casas).replace(".", ",");
    } else {
      let mant = x / Math.pow(10, exp);
      if (Math.abs(py.round(mant, sig - 1)) >= 10) {
        mant /= 10;
        exp += 1;
      }
      s = py.fixo(mant, sig - 1).replace(".", ",") + " × 10" +
        String(exp).split("").map(ch => _SOBRESCRITO[ch] || ch).join("");
    }
  }
  return unidade ? `${s} ${unidade}` : s;
}

/** Interpola duas cores '#RRGGBB' (f=0 → c1, f=1 → c2). */
function misturar(c1, c2, f) {
  f = Math.min(1.0, Math.max(0.0, f));
  let s = "#";
  for (const i of [1, 3, 5]) {
    const x = parseInt(c1.slice(i, i + 2), 16), y = parseInt(c2.slice(i, i + 2), 16);
    s += py.round(x + (y - x) * f).toString(16).padStart(2, "0");
  }
  return s;
}

function rgba(cor, alfa) {
  const r = parseInt(cor.slice(1, 3), 16), g = parseInt(cor.slice(3, 5), 16), b = parseInt(cor.slice(5, 7), 16);
  return `rgba(${r},${g},${b},${py.fixo(alfa, 3)})`;
}

/** Lê os argumentos de uma chamada no estilo do Python: posicionais + objeto final com nomes. */
function _args(nomes, padroes, a) {
  const r = Object.assign({}, padroes);
  let n = a.length;
  const ult = a[n - 1];
  if (n > 0 && ult !== null && typeof ult === "object" && Object.getPrototypeOf(ult) === Object.prototype) {
    n -= 1;
    for (const k of Object.keys(ult)) {
      if (!(k in padroes)) throw new Error(`argumento desconhecido: ${k}`);
      if (ult[k] !== undefined) r[k] = ult[k];
    }
  }
  for (let i = 0; i < n; i++) {
    if (a[i] !== undefined) r[nomes[i]] = a[i];
  }
  return r;
}

/** Converte coordenadas do mundo (metros, y para cima) em pixels (y para baixo). */
class Mapa {
  constructor(escala, ox, oy) {
    this.escala = escala;
    this.ox = ox;
    this.oy = oy;
  }
  x(m) { return this.ox + m * this.escala; }
  y(m) { return this.oy - m * this.escala; }
  xy(mx, my) { return [this.ox + mx * this.escala, this.oy - my * this.escala]; }
  inv(px, py_) { return [(px - this.ox) / this.escala, (this.oy - py_) / this.escala]; }
}

class Tela {
  constructor(ctx, largura, altura, dpr = 1.0) {
    this.ctx = ctx;
    this.W = largura;
    this.H = altura;
    this.dpr = dpr;
    this.canvas = null;
  }

  // ---------- básicos ----------
  limpar(...a) {
    let { cor } = _args(["cor"], { cor: undefined }, a);
    if (cor === undefined) cor = COR.fundo;
    const c = this.ctx;
    c.fillStyle = cor;
    c.fillRect(0, 0, this.W, this.H);
  }

  grade(...a) {
    let { passo, cor, ox, oy } = _args(["passo", "cor", "ox", "oy"], { passo: 40, cor: undefined, ox: 0.0, oy: 0.0 }, a);
    if (cor === undefined) cor = COR.grade;
    const c = this.ctx;
    c.beginPath();
    let x = py.mod(ox, passo);
    while (x < this.W) {
      c.moveTo(x, 0);
      c.lineTo(x, this.H);
      x += passo;
    }
    let y = py.mod(oy, passo);
    while (y < this.H) {
      c.moveTo(0, y);
      c.lineTo(this.W, y);
      y += passo;
    }
    c.strokeStyle = cor;
    c.lineWidth = 1;
    c.stroke();
  }

  linha(...a) {
    let { x1, y1, x2, y2, cor, larg, tracejado, desloc } = _args(
      ["x1", "y1", "x2", "y2", "cor", "larg", "tracejado", "desloc"],
      { x1: 0, y1: 0, x2: 0, y2: 0, cor: undefined, larg: 1.5, tracejado: null, desloc: 0.0 }, a);
    if (cor === undefined) cor = COR.texto;
    const c = this.ctx;
    c.beginPath();
    if (tracejado) {
      const tam = Math.hypot(x2 - x1, y2 - y1);
      if (tam < 1e-9) return;
      const ux = (x2 - x1) / tam, uy = (y2 - y1) / tam;
      const [on, off] = tracejado;
      const per = on + off;
      let s = -py.mod(desloc, per);
      while (s < tam) {
        const aa = Math.max(s, 0.0), bb = Math.min(s + on, tam);
        if (bb > aa) {
          c.moveTo(x1 + ux * aa, y1 + uy * aa);
          c.lineTo(x1 + ux * bb, y1 + uy * bb);
        }
        s += per;
      }
    } else {
      c.moveTo(x1, y1);
      c.lineTo(x2, y2);
    }
    c.strokeStyle = cor;
    c.lineWidth = larg;
    c.stroke();
  }

  polilinha(...a) {
    let { pts, cor, larg, fechar, preencher } = _args(
      ["pts", "cor", "larg", "fechar", "preencher"],
      { pts: [], cor: undefined, larg: 1.5, fechar: false, preencher: null }, a);
    if (cor === undefined) cor = COR.texto;
    if (pts.length < 2) return;
    const c = this.ctx;
    c.beginPath();
    c.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i < pts.length; i++) c.lineTo(pts[i][0], pts[i][1]);
    if (fechar) c.closePath();
    if (preencher) {
      c.fillStyle = preencher;
      c.fill();
    }
    if (cor) {
      c.strokeStyle = cor;
      c.lineWidth = larg;
      c.lineJoin = "round";
      c.stroke();
    }
  }

  circulo(...a) {
    const { x, y, r, preencher, borda, larg } = _args(
      ["x", "y", "r", "preencher", "borda", "larg"],
      { x: 0, y: 0, r: 1, preencher: null, borda: null, larg: 1.5 }, a);
    const c = this.ctx;
    c.beginPath();
    c.arc(x, y, Math.max(r, 0.1), 0, 2 * Math.PI);
    if (preencher) {
      c.fillStyle = preencher;
      c.fill();
    }
    if (borda) {
      c.strokeStyle = borda;
      c.lineWidth = larg;
      c.stroke();
    }
  }

  /** Ângulos em radianos, medidos no sentido da tela (y para baixo). */
  arco(...a) {
    let { x, y, r, a0, a1, cor, larg, anti_horario } = _args(
      ["x", "y", "r", "a0", "a1", "cor", "larg", "anti_horario"],
      { x: 0, y: 0, r: 1, a0: 0, a1: 0, cor: undefined, larg: 1.5, anti_horario: false }, a);
    if (cor === undefined) cor = COR.texto;
    const c = this.ctx;
    c.beginPath();
    c.arc(x, y, Math.max(r, 0.1), a0, a1, anti_horario);
    c.strokeStyle = cor;
    c.lineWidth = larg;
    c.stroke();
  }

  retangulo(...a) {
    const { x, y, w, h, preencher, borda, larg, raio } = _args(
      ["x", "y", "w", "h", "preencher", "borda", "larg", "raio"],
      { x: 0, y: 0, w: 0, h: 0, preencher: null, borda: null, larg: 1.5, raio: 0 }, a);
    const c = this.ctx;
    c.beginPath();
    if (raio > 0) {
      const r = Math.min(raio, Math.abs(w) / 2, Math.abs(h) / 2);
      c.moveTo(x + r, y);
      c.arcTo(x + w, y, x + w, y + h, r);
      c.arcTo(x + w, y + h, x, y + h, r);
      c.arcTo(x, y + h, x, y, r);
      c.arcTo(x, y, x + w, y, r);
      c.closePath();
    } else {
      c.rect(x, y, w, h);
    }
    if (preencher) {
      c.fillStyle = preencher;
      c.fill();
    }
    if (borda) {
      c.strokeStyle = borda;
      c.lineWidth = larg;
      c.stroke();
    }
  }

  texto(...a) {
    let { txt, x, y, cor, tam, alinhar, base, mono, negrito, fundo } = _args(
      ["txt", "x", "y", "cor", "tam", "alinhar", "base", "mono", "negrito", "fundo"],
      { txt: "", x: 0, y: 0, cor: undefined, tam: 13, alinhar: "left", base: "alphabetic",
        mono: false, negrito: false, fundo: null }, a);
    if (cor === undefined) cor = COR.texto;
    const c = this.ctx;
    c.font = `${negrito ? "600" : "400"} ${tam}px ${mono ? FONTE_MONO : FONTE_SANS}`;
    c.textAlign = alinhar;
    c.textBaseline = base;
    if (fundo) {
      const w = c.measureText(txt).width;
      const x0 = x - (alinhar === "center" ? w / 2 : (alinhar === "right" ? w : 0));
      const y0 = y - (base === "middle" ? tam / 2 : (base === "top" ? 0 : tam * 0.85));
      c.fillStyle = fundo;
      c.fillRect(x0 - 4, y0 - 3, w + 8, tam + 6);
    }
    c.fillStyle = cor;
    c.fillText(txt, x, y);
  }

  seta(...a) {
    let { x1, y1, x2, y2, cor, larg, cabeca, rotulo, tam_rotulo } = _args(
      ["x1", "y1", "x2", "y2", "cor", "larg", "cabeca", "rotulo", "tam_rotulo"],
      { x1: 0, y1: 0, x2: 0, y2: 0, cor: undefined, larg: 2.0, cabeca: 9.0, rotulo: null, tam_rotulo: 12 }, a);
    if (cor === undefined) cor = COR.texto;
    const tam = Math.hypot(x2 - x1, y2 - y1);
    if (tam < 0.5) return;
    const ux = (x2 - x1) / tam, uy = (y2 - y1) / tam;
    const cab = Math.min(cabeca, tam * 0.6);
    const bx = x2 - ux * cab, by = y2 - uy * cab;
    this.linha(x1, y1, bx, by, cor, larg);
    const c = this.ctx;
    c.beginPath();
    c.moveTo(x2, y2);
    c.lineTo(bx - uy * cab * 0.5, by + ux * cab * 0.5);
    c.lineTo(bx + uy * cab * 0.5, by - ux * cab * 0.5);
    c.closePath();
    c.fillStyle = cor;
    c.fill();
    if (rotulo) {
      this.texto(rotulo, x2 + ux * 8 - uy * 10, y2 + uy * 8 + ux * 10, cor, tam_rotulo,
        "center", "middle", { negrito: true });
    }
  }

  mola(...a) {
    let { x1, y1, x2, y2, espiras, largura, cor, larg } = _args(
      ["x1", "y1", "x2", "y2", "espiras", "largura", "cor", "larg"],
      { x1: 0, y1: 0, x2: 0, y2: 0, espiras: 12, largura: 10, cor: undefined, larg: 2 }, a);
    if (cor === undefined) cor = COR.fraco;
    const tam = Math.hypot(x2 - x1, y2 - y1);
    if (tam < 1) return;
    const ux = (x2 - x1) / tam, uy = (y2 - y1) / tam;
    const nx = -uy, ny = ux;
    const ponta = Math.min(12.0, tam * 0.15);
    const pts = [[x1, y1], [x1 + ux * ponta, y1 + uy * ponta]];
    const util = tam - 2 * ponta;
    const n = espiras * 2;
    for (let i = 1; i < n; i++) {
      const s = ponta + util * i / n;
      const lado = (i % 2) ? largura : -largura;
      pts.push([x1 + ux * s + nx * lado, y1 + uy * s + ny * lado]);
    }
    pts.push([x2 - ux * ponta, y2 - uy * ponta], [x2, y2]);
    this.polilinha(pts, cor, larg);
  }

  // ---------- estado / transformações ----------
  salvar() { this.ctx.save(); }
  restaurar() { this.ctx.restore(); }
  transladar(x, y) { this.ctx.translate(x, y); }
  rotacionar(ang) { this.ctx.rotate(ang); }
  transparencia(alfa) { this.ctx.globalAlpha = alfa; }

  recortar(x, y, w, h) {
    const c = this.ctx;
    c.beginPath();
    c.rect(x, y, w, h);
    c.clip();
  }

  // ---------- camadas e pixels ----------
  /** Canvas fora da tela, para desenhar uma vez e reaproveitar a cada quadro. */
  nova_camada(w, h) {
    w = (w === undefined || w === null) ? this.W : w;
    h = (h === undefined || h === null) ? this.H : h;
    const cv = document.createElement("canvas");
    cv.width = Math.max(1, Math.trunc(w * this.dpr));
    cv.height = Math.max(1, Math.trunc(h * this.dpr));
    const ctx = cv.getContext("2d");
    ctx.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
    const t = new this.constructor(ctx, w, h, this.dpr);
    t.canvas = cv;
    return t;
  }

  desenhar_camada(camada, x = 0, y = 0) {
    if (camada.canvas !== null) {
      this.ctx.drawImage(camada.canvas, x, y, camada.W, camada.H);
    }
  }

  /** Desenha um buffer RGBA (Uint8Array/Uint8ClampedArray, w×h) ampliado para (dw×dh) em (x, y). */
  pixels(buf, w, h, x, y, dw, dh, suavizar = true) {
    if (typeof suavizar === "object" && suavizar !== null) suavizar = suavizar.suavizar !== false;
    if (this._px_chave !== `${w}x${h}`) {
      const cv = document.createElement("canvas");
      cv.width = w;
      cv.height = h;
      this._px_cv = cv;
      this._px_ctx = cv.getContext("2d");
      this._px_chave = `${w}x${h}`;
    }
    const dados = (buf instanceof Uint8ClampedArray) ? buf
      : new Uint8ClampedArray(buf.buffer, buf.byteOffset, buf.byteLength);
    this._px_ctx.putImageData(new ImageData(dados, w, h), 0, 0);
    const c = this.ctx;
    c.imageSmoothingEnabled = suavizar;
    c.drawImage(this._px_cv, x, y, dw, dh);
    c.imageSmoothingEnabled = true;
  }
}
