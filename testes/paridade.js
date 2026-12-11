// Lado JavaScript do teste de paridade (testes/paridade.py).
// Roda um cenário numa simulação JS com um canvas falso que grava cada chamada, exatamente como
// o lado Python faz, e devolve o registro em JSON.
"use strict";

function _num_reg(v) {
  if (Number.isNaN(v)) return "NaN";
  if (v === Infinity) return "Infinity";
  if (v === -Infinity) return "-Infinity";
  return v;
}

function _valor_reg(v) {
  if (typeof v === "boolean") return v;
  if (typeof v === "number") return _num_reg(v);
  if (typeof v === "string") return v;
  if (v === null || v === undefined) return null;
  if (Array.isArray(v)) return v.map(_valor_reg);
  if (v instanceof Tela) return `<camada ${v._num !== undefined ? v._num : "?"}>`;
  if (v && v.__gravador_num !== undefined) return `<canvas ${v.__gravador_num}>`;
  return `<${v.constructor ? v.constructor.name : typeof v}>`;
}

/** Largura falsa (igual nas duas versões): 7 px por caractere. */
function _largura_texto(txt) {
  return 7.0 * py.len(String(txt));
}

function CtxGravador(log, num) {
  const alvo = {};
  return new Proxy(alvo, {
    get(_, nome) {
      if (nome === "__gravador_num") return num;
      if (nome === "__log") return log;
      if (typeof nome === "symbol" || nome === "then" || nome === "toJSON") return undefined;
      return function (...args) {
        log.push([nome].concat(args.map(_valor_reg)));
        if (nome === "measureText") return { width: _largura_texto(args[0]) };
        return undefined;
      };
    },
    set(_, nome, valor) {
      log.push(["=" + String(nome), _valor_reg(valor)]);
      return true;
    },
  });
}

class TelaGravadora extends Tela {
  constructor(ctx, largura, altura, dpr = 1.0, gravador = null) {
    super(ctx, largura, altura, dpr);
    this._grav = gravador;
  }

  nova_camada(w, h) {
    w = (w === undefined || w === null) ? this.W : w;
    h = (h === undefined || h === null) ? this.H : h;
    const g = this._grav;
    g.camadas += 1;
    const num = g.camadas;
    this.ctx.__log.push(["nova_camada", num, w, h].map(_valor_reg));
    const t = new TelaGravadora(CtxGravador(this.ctx.__log, num), w, h, this.dpr, g);
    t._num = num;
    t.canvas = `<camada ${num}>`;
    return t;
  }

  desenhar_camada(camada, x = 0, y = 0) {
    this.ctx.__log.push(["desenhar_camada", camada._num !== undefined ? camada._num : -1, x, y, camada.W, camada.H]
      .map(_valor_reg));
  }

  pixels(buf, w, h, x, y, dw, dh, suavizar = true) {
    if (typeof suavizar === "object" && suavizar !== null) suavizar = suavizar.suavizar !== false;
    const b = buf;
    const n = b.length;
    let soma = 0;
    for (let i = 0; i < n; i++) soma += b[i];
    let pond = 0;
    for (let i = 0; i < n; i += 7) pond += b[i] * ((i % 251) + 1);
    this.ctx.__log.push(["pixels", _num_reg(w), _num_reg(h), _num_reg(x), _num_reg(y), _num_reg(dw), _num_reg(dh),
      Boolean(suavizar), n, soma, pond]);
  }
}

function Gravador() {
  this.log = [];
  this.camadas = 0;
  this.tela = (W, H) => new TelaGravadora(CtxGravador(this.log, 0), W, H, 1.0, this);
}

/** Roda um cenário (mesma descrição usada no Python) e devolve JSON com o registro. */
function executar_paridade(ident, cen) {
  try {
    const Classe = SIMS_JS[ident];
    definir_tema(cen.tema);
    const g = new Gravador();
    const tela = g.tela(cen.W, cen.H);
    const gt = new Gravador();
    const tela_g = gt.tela(cen.W, 240);
    const graf = new Grafico();
    graf.configurar(DADOS.sims[ident].grafico);
    const sim = nova_sim(Classe);
    let vel = 1.0;
    const reg = [];

    const foto = rotulo => {
      g.log.length = 0;
      sim.desenhar(tela);
      const desenho = g.log.slice();
      gt.log.length = 0;
      if (sim.grafico !== null) graf.desenhar(tela_g, sim.t, sim.janela_grafico(), sim.unidade_tempo);
      const a = sim.amostra();
      const p = {};
      for (const k of Object.keys(sim.p).sort()) p[k] = _valor_reg(sim.p[k]);
      reg.push({
        rotulo,
        t: _num_reg(sim.t),
        terminou: Boolean(sim.terminou),
        cursor: sim.cursor,
        tempo: sim.texto_tempo(),
        medidas: sim.medidas().map(([r, v]) => [r, v]),
        amostra: (a === null || a === undefined) ? null : Array.from(a).map(v => (v === null || v === undefined) ? null : _num_reg(v)),
        p,
        desenho,
        grafico: gt.log.slice(),
      });
    };

    cen.acoes.forEach((a, i) => {
      const tipo = a[0];
      if (tipo === "rodar") {
        const [, n, cada] = a;
        for (let k = 0; k < n; k++) {
          if (!sim.terminou) {
            const h = (1 / 60) * vel * sim.escala_tempo;
            const m = Math.max(1, Math.trunc(sim.subpassos));
            for (let j = 0; j < m; j++) {
              sim.passo(h / m);
              sim.t += h / m;
              if (sim.terminou) break;
            }
            if (sim.grafico !== null) graf.adicionar(sim.t, sim.amostra(), sim.janela_grafico());
          }
          if ((k + 1) % cada === 0 || k === n - 1) foto(`a${i}.q${k}`);
        }
      } else if (tipo === "definir") {
        const [, nome, v] = a;
        const par = sim._params.find(q => q.nome === nome);
        sim.p[nome] = v;
        if (par.reinicia) {
          sim.reset();
          graf.limpar();
        } else {
          sim.ao_mudar(nome);
        }
        foto(`a${i}.definir`);
      } else if (tipo === "acao") {
        sim.acao(a[1]);
        foto(`a${i}.acao`);
      } else if (tipo === "ponteiro") {
        sim.ponteiro(a[1], a[2], a[3]);
        if (a[1] !== "move") foto(`a${i}.ponteiro_${a[1]}`);
      } else if (tipo === "tema") {
        definir_tema(a[1]);
        sim.tema_mudou();
        foto(`a${i}.tema`);
      } else if (tipo === "vel") {
        vel = a[1];
      } else if (tipo === "reiniciar") {
        sim.reset();
        graf.limpar();
        foto(`a${i}.reiniciar`);
      } else {
        throw new Error(`ação desconhecida no cenário: ${JSON.stringify(a)}`);
      }
    });
    definir_tema("claro");
    return JSON.stringify({ registro: reg });
  } catch (ex) {
    definir_tema("claro");
    return JSON.stringify({ erro: `${ex && ex.stack ? ex.stack : ex}` });
  }
}

window.PARIDADE_PRONTA = true;
