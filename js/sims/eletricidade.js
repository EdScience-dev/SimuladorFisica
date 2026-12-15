// Eletricidade: campo elétrico de cargas, Lei de Ohm com associação de resistores e circuito RC.
// Tradução linha a linha de sims/eletricidade.py (mesmos nomes, mesma ordem). Os textos, os controles
// e o gráfico de cada simulação vêm de js/dados.js (gerado a partir do Python).
(function () {
  "use strict";

  const K = 8.99e9;          // constante eletrostática (N·m²/C²)


  // =====================================================================
  class CampoEletrico extends Simulacao {
    static id = "campo_eletrico";

    Q_M = 1.2e-4;  // carga/massa da carga de prova (C/kg): escolhido para o movimento ser visível

    reiniciar() {
      const c = this.p.config;
      if (c === "uma") {
        this.cargas = [[0.0, 0.0, 2.0]];
      } else if (c === "dipolo") {
        this.cargas = [[-0.6, 0.0, 2.0], [0.6, 0.0, -2.0]];
      } else if (c === "iguais") {
        this.cargas = [[-0.6, 0.0, 2.0], [0.6, 0.0, 2.0]];
      } else if (c === "placas") {
        this.cargas = [];
        for (let k = 0; k < 11; k++) this.cargas.push([-0.5, -0.9 + 0.18 * k, 0.4]);
        for (let k = 0; k < 11; k++) this.cargas.push([0.5, -0.9 + 0.18 * k, -0.4]);
      } else {
        this.cargas = [];
      }
      this.provas = [];
      this.arrastando = null;
      this.mouse = null;
      this._chave = null;
      this._camada = null;
    }

    acao(nome) {
      if (nome === "limpar_prova") {
        this.provas = [];
      } else if (nome === "limpar") {
        this.cargas = [];
        this.provas = [];
      }
    }

    // ----- física -----
    campo(x, y) {
      let ex = 0.0, ey = 0.0, v = 0.0;
      for (const [cx, cy, q] of this.cargas) {
        const dx = x - cx, dy = y - cy;
        let r2 = dx * dx + dy * dy;
        if (r2 < 1e-6) {
          r2 = 1e-6;
        }
        const r = Math.sqrt(r2);
        const kq = K * q * 1e-6;
        const e = kq / (r2 * r);
        ex += e * dx;
        ey += e * dy;
        v += kq / r;
      }
      return [ex, ey, v];
    }

    passo(dt) {
      const [xm, ym] = this._limites !== undefined ? this._limites : [3.0, 2.0];
      const vivas = [];
      for (const p of this.provas) {
        let restante = dt;
        let viva = true;
        while (restante > 0 && viva) {
          const [ex, ey] = this.campo(p[0], p[1]);
          const ax = this.Q_M * ex, ay = this.Q_M * ey;
          const v = Math.hypot(p[2], p[3]) + Math.hypot(ax, ay) * restante;
          const h = Math.min(restante, 0.008 / Math.max(v, 1e-6), 0.02);
          p[2] += ax * h;
          p[3] += ay * h;
          p[0] += p[2] * h;
          p[1] += p[3] * h;
          restante -= h;
          for (const [cx, cy, q] of this.cargas) {
            if (Math.hypot(p[0] - cx, p[1] - cy) < 0.05) {
              viva = false;
            }
          }
          if (Math.abs(p[0]) > xm + 0.5 || Math.abs(p[1]) > ym + 0.5) {
            viva = false;
          }
        }
        const r = p[4];
        if (!r.length || Math.hypot(p[0] - r[r.length - 1][0], p[1] - r[r.length - 1][1]) > 0.01) {
          r.push([p[0], p[1]]);
          if (r.length > 600) {
            r.splice(0, 100);
          }
        }
        if (viva) {
          vivas.push(p);
        }
      }
      this.provas = vivas;
    }

    linhas_de_campo(xm, ym) {
      const pos = this.cargas.filter(c => c[2] > 0);
      const neg = this.cargas.filter(c => c[2] < 0);
      const [inicio, sentido] = pos.length ? [pos, 1.0] : [neg, -1.0];
      const ds = 0.025;
      const linhas = [];
      for (const c of inicio) {
        const n = Math.max(3, py.int(py.round(8 * Math.sqrt(Math.abs(c[2])))));
        for (let k = 0; k < n; k++) {
          const a = 2 * Math.PI * (k + 0.5) / n;
          let x = c[0] + 0.06 * Math.cos(a), y = c[1] + 0.06 * Math.sin(a);
          const pts = [[c[0], c[1]], [x, y]];
          for (let _i = 0; _i < 500; _i++) {
            let [ex, ey] = this.campo(x, y);
            let e = Math.hypot(ex, ey);
            if (e === 0) {
              break;
            }
            const mx = x + sentido * ex / e * ds / 2, my = y + sentido * ey / e * ds / 2;
            [ex, ey] = this.campo(mx, my);
            e = Math.hypot(ex, ey);
            if (e === 0) {
              break;
            }
            x += sentido * ex / e * ds;
            y += sentido * ey / e * ds;
            pts.push([x, y]);
            if (Math.abs(x) > xm + 0.3 || Math.abs(y) > ym + 0.3) {
              break;
            }
            const fim = this.cargas.find(o => o !== c && Math.hypot(x - o[0], y - o[1]) < 0.05);
            if (fim !== undefined) {
              pts.push([fim[0], fim[1]]);
              break;
            }
          }
          linhas.push([pts, sentido]);
        }
      }
      return linhas;
    }

    // ----- desenho -----
    _montar_camada(tela, esc, ox, oy, xm, ym) {
      const cam = tela.nova_camada();
      cam.limpar();
      cam.grade(40);
      if (this.p.potencial && this.cargas.length) {
        const px = this.cargas.length <= 4 ? 5 : 8;   // muitas cargas: resolução menor, para não travar
        const gw = Math.max(2, py.int(tela.W / px)), gh = Math.max(2, py.int(tela.H / px));
        const buf = new Uint8Array(gw * gh * 4);
        // tabela de cores do mapa (lida do tema na hora de montar a camada):
        // no escuro, |V| maior = cor mais viva sobre o fundo escuro;
        // no claro, |V| maior = tom mais forte sobre o fundo quase branco
        const [fundo, vermelho, azul] = conforme_tema(
          [[18, 21, 26], [217, 105, 95], [111, 168, 245]],
          [[249, 250, 251], [222, 106, 88], [82, 136, 222]]);
        const dV = 4000.0;
        let i = 0;
        for (let j = 0; j < gh; j++) {
          const y = (oy - (j + 0.5) * tela.H / gh) / esc;
          for (let k = 0; k < gw; k++) {
            const x = ((k + 0.5) * tela.W / gw - ox) / esc;
            const V = this.campo(x, y)[2];
            let a = Math.tanh(Math.abs(V) / 20000.0) * 0.75;
            const banda = py.mod(Math.abs(V) / dV, 1.0);
            if (banda < 0.1 || banda > 0.95) {
              a = Math.min(1.0, a + 0.25);
            }
            const alvo = V > 0 ? vermelho : azul;
            buf[i] = py.int(fundo[0] + (alvo[0] - fundo[0]) * a);
            buf[i + 1] = py.int(fundo[1] + (alvo[1] - fundo[1]) * a);
            buf[i + 2] = py.int(fundo[2] + (alvo[2] - fundo[2]) * a);
            buf[i + 3] = 255;
            i += 4;
          }
        }
        cam.pixels(buf, gw, gh, 0, 0, tela.W, tela.H);
      }
      if (this.p.linhas && this.cargas.length) {
        for (const [pts, sentido] of this.linhas_de_campo(xm, ym)) {
          const px = pts.map(([x, y]) => [ox + x * esc, oy - y * esc]);
          cam.polilinha(px, rgba(COR.texto, 0.55), 1.3);
          if (px.length > 8) {
            const m = py.div(px.length, 2);
            let [x1, y1] = px[m - 1], [x2, y2] = px[m + 1];
            if (sentido < 0) {
              [x1, y1, x2, y2] = [x2, y2, x1, y1];
            }
            cam.seta(x1, y1, x2, y2, rgba(COR.texto, 0.8), 1.3, 8);
          }
        }
      }
      if (this.p.vetores && this.cargas.length) {
        const passo = 38;
        const forte = this._ambar_forte();
        let y = passo / 2;
        while (y < tela.H) {
          let x = passo / 2;
          while (x < tela.W) {
            const [ex, ey] = this.campo((x - ox) / esc, (oy - y) / esc);
            const e = Math.hypot(ex, ey);
            if (e > 0) {
              const L = 16 * Math.min(1.0, (e / 40000.0) ** 0.35);
              const cor = misturar(COR.linha, forte, Math.min(1.0, (e / 60000.0) ** 0.4));
              cam.seta(x - ex / e * L / 2, y + ey / e * L / 2, x + ex / e * L / 2, y - ey / e * L / 2,
                cor, 1.4, 6);
            }
            x += passo;
          }
          y += passo;
        }
      }
      return cam;
    }

    /** Âmbar dos vetores e da sonda; no tema claro, sobre o mapa do potencial, um tom mais escuro. */
    _ambar_forte() {
      return conforme_tema(COR.ambar, this.p.potencial ? "#8C4A06" : COR.ambar);
    }

    desenhar(tela) {
      const W = tela.W, H = tela.H;
      const esc = Math.min(W, H) / 3.0;
      const ox = W / 2, oy = H / 2;
      const xm = W / 2 / esc, ym = H / 2 / esc;
      this._limites = [xm, ym];
      this._geo = [esc, ox, oy];
      // a chave é comparada como texto (no Python, uma tupla); -0.0 e 0.0 dão o mesmo texto, como lá
      const chave = JSON.stringify([this.cargas, W, H, this.p.linhas, this.p.vetores, this.p.potencial]);
      if (chave !== this._chave) {
        this._camada = this._montar_camada(tela, esc, ox, oy, xm, ym);
        this._chave = chave;
      }
      if (this._camada !== null && this._camada.canvas !== null) {
        tela.desenhar_camada(this._camada);
      } else {
        fundo_padrao(tela);
      }

      // cargas de prova
      for (const p of this.provas) {
        tela.polilinha(p[4].map(([x, y]) => [ox + x * esc, oy - y * esc]), rgba(COR.verde, 0.7), 1.5);
        tela.circulo(ox + p[0] * esc, oy - p[1] * esc, 4.5, COR.verde);
      }

      // cargas fonte
      for (const c of this.cargas) {
        const X = ox + c[0] * esc, Y = oy - c[1] * esc;
        const r = 7 + 4 * Math.sqrt(Math.abs(c[2]));
        const cor = c[2] > 0 ? COR.vermelho : COR.azul;
        tela.circulo(X, Y, r + 5, rgba(cor, 0.25));
        tela.circulo(X, Y, r, cor, c === this.arrastando ? COR.texto : null, 2);
        tela.texto(c[2] > 0 ? "+" : "−", X, Y + 1, COR.fundo, py.int(r * 1.5), "center", "middle",
          { negrito: true });
      }

      // sonda no ponteiro
      if (this.mouse && this.cargas.length && this.arrastando === null) {
        const [mx, my] = this.mouse;
        const [ex, ey, V] = this.campo((mx - ox) / esc, (oy - my) / esc);
        const e = Math.hypot(ex, ey);
        const sonda = this._ambar_forte();
        tela.circulo(mx, my, 3, sonda);
        if (e > 0) {
          const L = 40;
          tela.seta(mx, my, mx + ex / e * L, my - ey / e * L, sonda, 2, { rotulo: "E" });
        }
        const caixa = `E = ${fmt_cient(e, 3)} N/C   V = ${fmt_cient(V, 3)} V`;
        const tx = mx < W - 260 ? mx + 14 : mx - 14;
        tela.texto(caixa, tx, my - 14, COR.texto, 12, mx < W - 260 ? "left" : "right", "bottom",
          { mono: true, fundo: rgba(COR.fundo, 0.85) });
      }

      // régua de 1 m
      tela.linha(W - 20 - esc, 22, W - 20, 22, COR.fraco, 2);
      tela.texto("1 m", W - 20 - esc / 2, 16, COR.fraco, 11, "center", "bottom", {
        mono: true,
        fundo: conforme_tema(null, this.p.potencial ? rgba(COR.fundo, 0.8) : null),
      });
    }

    ponteiro(tipo, x, y) {
      if (this._geo === undefined) {
        return;
      }
      const [esc, ox, oy] = this._geo;
      const wx = (x - ox) / esc, wy = (oy - y) / esc;
      if (tipo === "baixo") {
        const perto = this.cargas.length ? py.min_por(this.cargas, c => Math.hypot(c[0] - wx, c[1] - wy)) : null;
        if (perto !== null && Math.hypot(perto[0] - wx, perto[1] - wy) * esc < 18) {
          this.arrastando = perto;
          this.cursor = "grabbing";
          return;
        }
        const modo = this.p.clique;
        if (modo === "prova") {
          this.provas.push([wx, wy, 0.0, 0.0, [[wx, wy]]]);
        } else {
          const q = { mais: 1.0, menos: -1.0, mais2: 2.0, menos2: -2.0 }[modo];
          this.cargas.push([wx, wy, q]);
        }
      } else if (tipo === "move") {
        this.mouse = [x, y];
        if (this.arrastando !== null) {
          [this.arrastando[0], this.arrastando[1]] = [wx, wy];
        } else {
          const perto = this.cargas.some(c => Math.hypot(c[0] - wx, c[1] - wy) * esc < 18);
          this.cursor = perto ? "grab" : "crosshair";
        }
      } else if (tipo === "cima") {
        if (this.arrastando !== null) {
          const W = 2 * ox, H = 2 * oy;
          if (x < 0 || y < 0 || x > W || y > H) {
            this.cargas = this.cargas.filter(c => c !== this.arrastando);
          }
          this.arrastando = null;
          this.cursor = "grab";
        }
      }
    }

    medidas() {
      let r = [["Cargas no palco", String(this.cargas.length)],
        ["Carga total", fmt(py.sum(this.cargas.map(c => c[2])), 1, "µC")],
        ["Cargas de prova", String(this.provas.length)]];
      if (this.mouse && this._geo !== undefined) {
        const [esc, ox, oy] = this._geo;
        const [mx, my] = this.mouse;
        const wx = (mx - ox) / esc, wy = (oy - my) / esc;
        const [ex, ey, V] = this.campo(wx, wy);
        // campo nulo não tem direção (atan2(0, 0) daria 0°)
        const ang = (ex || ey) ? py.degrees(Math.atan2(ey, ex)) : NaN;
        r = r.concat([["#No ponteiro do mouse", ""],
          ["Posição", `(${fmt(wx, 2)}; ${fmt(wy, 2)}) m`],
          ["Campo E", fmt_cient(Math.hypot(ex, ey), 3, "N/C")],
          ["Direção de E", fmt(ang, 0, "°")],
          ["Potencial V", fmt_cient(V, 3, "V")],
          ["Força em 1 µC", fmt_cient(Math.hypot(ex, ey) * 1e-6, 3, "N")]]);
      }
      return r;
    }
  }
  registrar_sim(CampoEletrico);


  // ---------------------------------------------------------------- desenho de circuitos
  /** Ajuda a desenhar circuitos em coordenadas normalizadas (0..1) dentro de uma margem. */
  class Circuito {
    constructor(tela, mx = 80, my = 60, topo_extra = 0) {
      this.tela = tela;
      // em palcos pequenos as margens encolhem, senão a largura/altura útil fica zero ou negativa
      // (circuito espelhado). Até 360 × 200 px nada muda.
      mx = Math.min(mx, tela.W / 4);
      topo_extra = Math.min(topo_extra, tela.H / 8);
      my = Math.min(my, (tela.H - topo_extra) / 4);
      this.x0 = mx;
      this.y0 = my + topo_extra;
      this.w = tela.W - 2 * mx;
      this.h = tela.H - 2 * my - topo_extra;
    }

    p(u, v) {
      return [this.x0 + u * this.w, this.y0 + v * this.h];
    }

    pts(lista) {
      return lista.map(([u, v]) => this.p(u, v));
    }
  }


  function comprimento(pts) {
    const segs = [];
    for (let i = 0; i + 1 < pts.length; i++) {
      const a = pts[i], b = pts[i + 1];
      segs.push(Math.hypot(b[0] - a[0], b[1] - a[1]));
    }
    return py.sum(segs);
  }

  function ponto_em(pts, s) {
    for (let i = 0; i + 1 < pts.length; i++) {
      const a = pts[i], b = pts[i + 1];
      const seg = Math.hypot(b[0] - a[0], b[1] - a[1]);
      if (s <= seg) {
        const f = seg ? s / seg : 0;
        return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f];
      }
      s -= seg;
    }
    return pts[pts.length - 1];
  }

  /** Bolinhas igualmente espaçadas ao longo de um fio, deslocadas por `fase` (px). */
  function desenhar_cargas(tela, pts, fase, cor, espaco = 24.0) {
    const L = comprimento(pts);
    if (L < 1) return;
    const n = py.int(py.div(L, espaco));
    const c = tela.ctx;
    c.beginPath();
    for (let j = 0; j < n; j++) {
      const s = py.mod(fase + j * espaco, L);
      const [x, y] = ponto_em(pts, s);
      c.moveTo(x + 3.2, y);
      c.arc(x, y, 3.2, 0, 2 * Math.PI);
    }
    c.fillStyle = cor;
    c.fill();
  }

  /** Resistor em zigue-zague entre (x1,y1) e (x2,y2); `brilho` (0..1) = aquecimento. */
  function resistor(tela, x1, y1, x2, y2, brilho = 0.0, rotulo = null, lado = 1) {
    const tam = Math.hypot(x2 - x1, y2 - y1);
    if (tam < 1e-9) return;   // palco degenerado: não há onde desenhar
    const ux = (x2 - x1) / tam, uy = (y2 - y1) / tam;
    const nx = -uy, ny = ux;
    if (brilho > 0.02) {
      tela.linha(x1, y1, x2, y2, rgba(COR.vermelho, 0.35 * brilho), 22 * brilho + 6);
    }
    tela.linha(x1, y1, x2, y2, COR.fundo, 16);
    const pts = [[x1, y1]];
    const n = 8;
    for (let i = 1; i < n; i++) {
      const s = tam * i / n;
      const lado_z = (i % 2) ? 8 : -8;
      pts.push([x1 + ux * s + nx * lado_z, y1 + uy * s + ny * lado_z]);
    }
    pts.push([x2, y2]);
    tela.polilinha(pts, misturar(COR.fraco, COR.ambar, brilho), 2.2);
    if (rotulo) {
      const mx = (x1 + x2) / 2, my = (y1 + y2) / 2;
      const linhas = rotulo.split("\n");
      if (Math.abs(uy) > 0.5) {  // vertical: texto ao lado
        linhas.forEach((txt, k) => {
          tela.texto(txt, mx + 18 * lado, my - 8 * (linhas.length - 1) + 16 * k,
            k === 0 ? COR.texto : COR.fraco, 12,
            lado > 0 ? "left" : "right", "middle", { mono: true });
        });
      } else if (lado > 0) {  // horizontal: texto embaixo (dentro do circuito)
        linhas.forEach((txt, k) => {
          tela.texto(txt, mx, my + 16 + 16 * k, k === 0 ? COR.texto : COR.fraco, 12,
            "center", "top", { mono: true });
        });
      } else {           // horizontal: texto em cima
        linhas.forEach((txt, k) => {
          tela.texto(txt, mx, my - 18 - 16 * (linhas.length - 1 - k),
            k === 0 ? COR.texto : COR.fraco, 12, "center", "bottom", { mono: true });
        });
      }
    }
  }

  /** Bateria vertical: polo + em cima (placa longa), − embaixo. */
  function bateria(tela, x, y1, y2, rotulo) {
    const ym = (y1 + y2) / 2;
    tela.linha(x, y1, x, ym - 8, COR.fraco, 2);
    tela.linha(x, ym + 8, x, y2, COR.fraco, 2);
    tela.linha(x - 18, ym - 8, x + 18, ym - 8, COR.texto, 3);
    tela.linha(x - 10, ym + 8, x + 10, ym + 8, COR.texto, 5);
    tela.texto("+", x + 22, ym - 16, COR.vermelho, 14, "left", "middle", { negrito: true });
    tela.texto("−", x + 22, ym + 16, COR.azul, 14, "left", "middle", { negrito: true });
    tela.texto(rotulo, x - 26, ym, COR.ambar, 13, "right", "middle", { mono: true, negrito: true });
  }

  /** Velocidade visual das cargas (px/s): cresce com a corrente, sem estourar. */
  function velocidade_px(i) {
    return py.copysign(Math.min(90 * Math.pow(Math.abs(i), 0.6), 400), i);
  }


  // =====================================================================
  class LeiDeOhm extends Simulacao {
    static id = "circuito";

    reiniciar() {
      this.fases = {};   // chave "associação,trecho" (no Python, a tupla (chave, k))
    }

    resolver() {
      const U = this.p.U, R1 = this.p.R1, R2 = this.p.R2, R3 = this.p.R3;
      const a = this.p.assoc;
      let Req, I, i1, i2, i3;
      if (a === "serie") {
        Req = R1 + R2 + R3;
        I = U / Req;
        i1 = i2 = i3 = I;
      } else if (a === "paralelo") {
        Req = 1 / (1 / R1 + 1 / R2 + 1 / R3);
        I = U / Req;
        [i1, i2, i3] = [U / R1, U / R2, U / R3];
      } else {
        const Rp = R2 * R3 / (R2 + R3);
        Req = R1 + Rp;
        I = U / Req;
        i1 = I;
        const Up = I * Rp;
        [i2, i3] = [Up / R2, Up / R3];
      }
      return [Req, I, [i1, i2, i3], [i1 * R1, i2 * R2, i3 * R3]];
    }

    /** Fios como (pontos normalizados, corrente no sentido dos pontos). */
    trechos(I, i) {
      const [i1, i2, i3] = i;
      const a = this.p.assoc;
      if (a === "serie") {
        return [[[[0, 0.4], [0, 0], [1, 0], [1, 1], [0, 1], [0, 0.6]], I]];
      }
      if (a === "paralelo") {
        return [
          [[[0, 0.4], [0, 0], [0.35, 0]], I],
          [[[0.35, 0], [0.65, 0]], i2 + i3],
          [[[0.65, 0], [1, 0]], i3],
          [[[0.35, 0], [0.35, 1]], i1],
          [[[0.65, 0], [0.65, 1]], i2],
          [[[1, 0], [1, 1]], i3],
          [[[1, 1], [0.65, 1]], i3],
          [[[0.65, 1], [0.35, 1]], i2 + i3],
          [[[0.35, 1], [0, 1], [0, 0.6]], I],
        ];
      }
      return [
        [[[0, 0.4], [0, 0], [0.6, 0]], I],
        [[[0.6, 0], [1, 0]], i3],
        [[[0.6, 0], [0.6, 1]], i2],
        [[[1, 0], [1, 1]], i3],
        [[[1, 1], [0.6, 1]], i3],
        [[[0.6, 1], [0, 1], [0, 0.6]], I],
      ];
    }

    /** Posição de cada resistor: (u1, v1, u2, v2, lado do texto). */
    resistores() {
      const a = this.p.assoc;
      if (a === "serie") {
        return [[0.18, 0, 0.42, 0, 1], [0.58, 0, 0.82, 0, 1], [1, 0.3, 1, 0.7, -1]];
      }
      if (a === "paralelo") {
        return [[0.35, 0.3, 0.35, 0.7, 1], [0.65, 0.3, 0.65, 0.7, 1], [1, 0.3, 1, 0.7, -1]];
      }
      return [[0.18, 0, 0.42, 0, 1], [0.6, 0.3, 0.6, 0.7, 1], [1, 0.3, 1, 0.7, -1]];
    }

    passo(dt) {
      const [Req, I, i] = this.resolver();
      const sinal = this.p.sentido === "real" ? -1 : 1;
      const chave = this.p.assoc;
      this.trechos(I, i).forEach(([_, corrente], k) => {
        const ck = `${chave},${k}`;
        this.fases[ck] = (this.fases[ck] !== undefined ? this.fases[ck] : 0.0) + sinal * velocidade_px(corrente) * dt;
      });
    }

    desenhar(tela) {
      fundo_padrao(tela);
      const [Req, I, i, U_r] = this.resolver();
      const cir = new Circuito(tela, Math.max(90, tela.W * 0.13), Math.max(50, tela.H * 0.14));
      const chave = this.p.assoc;
      const real = this.p.sentido === "real";
      const cor_carga = real ? COR.azul : COR.ambar;

      const trechos = this.trechos(I, i);
      for (const [pts, _] of trechos) {
        tela.polilinha(cir.pts(pts), COR.fraco, 2);
      }
      trechos.forEach(([pts, _], k) => {
        const ck = `${chave},${k}`;
        desenhar_cargas(tela, cir.pts(pts), this.fases[ck] !== undefined ? this.fases[ck] : 0.0, cor_carga);
      });

      const [x, y1] = cir.p(0, 0.4);
      const y2 = cir.p(0, 0.6)[1];
      tela.linha(x, y1 - 1, x, y2 + 1, COR.fundo, 8);
      bateria(tela, x, y1, y2, fmt(this.p.U, 1, "V"));

      const Rs = [this.p.R1, this.p.R2, this.p.R3];
      this.resistores().forEach(([u1, v1, u2, v2, lado], k) => {
        const n = k + 1, R = Rs[k], ir = i[k], ur = U_r[k];
        const P = ur * ir;
        const brilho = Math.min(1.0, (P / 8.0) ** 0.5);
        let rot = `R${n} = ${py.fixo(R, 0)} Ω`;
        if (this.p.valores) {
          rot += `\nU = ${fmt(ur, 2)} V\ni = ${fmt(ir, 3)} A\nP = ${fmt(P, 2)} W`;
        }
        const [X1, Y1] = cir.p(u1, v1);
        const [X2, Y2] = cir.p(u2, v2);
        resistor(tela, X1, Y1, X2, Y2, brilho, rot, lado);
      });

      tela.texto(`Req = ${fmt(Req, 2)} Ω    i total = ${fmt(I, 3)} A`, 16, 24, COR.teal, 14,
        { mono: true, negrito: true });
      const leg = real ? "● elétrons (sentido real)" : "● cargas positivas (sentido convencional)";
      tela.texto(leg, tela.W - 16, 24, cor_carga, 12, "right", { mono: true });
    }

    medidas() {
      const [Req, I, i, U_r] = this.resolver();
      let r = [["#Circuito", ""],
        ["Resistência equivalente", fmt(Req, 2, "Ω")],
        ["Corrente total", fmt(I, 3, "A")],
        ["Potência total", fmt(this.p.U * I, 2, "W")]];
      for (let k = 0; k < 3; k++) {
        const n = k + 1, ir = i[k], ur = U_r[k];
        r = r.concat([[`#Resistor R${n}`, ""],
          [`Tensão U${n}`, fmt(ur, 2, "V")],
          [`Corrente i${n}`, fmt(ir, 3, "A")],
          [`Potência P${n}`, fmt(ur * ir, 2, "W")]]);
      }
      return r;
    }
  }
  registrar_sim(LeiDeOhm);


  // =====================================================================
  class CircuitoRC extends Simulacao {
    static id = "rc";

    reiniciar() {
      this.Vc = 0.0;
      this.carregando = true;
      this.ultima_troca = 0.0;
      this.fases = [0.0, 0.0, 0.0, 0.0];
    }

    tau() {
      return this.p.R * 1e3 * this.p.C * 1e-6;
    }

    janela_grafico() {
      return Math.max(10 * this.tau(), 0.5);
    }

    acao(nome) {
      if (nome === "chave") {
        this.carregando = !this.carregando;
        this.ultima_troca = this.t;
      }
    }

    corrente() {
      const Es = this.carregando ? this.p.E : 0.0;
      return (Es - this.Vc) / (this.p.R * 1e3);
    }

    passo(dt) {
      const tau = this.tau();
      const Es = this.carregando ? this.p.E : 0.0;
      this.Vc = Es + (this.Vc - Es) * Math.exp(-dt / tau);
      if (this.p.auto && this.t - this.ultima_troca >= 5 * tau) {
        this.acao("chave");
      }
      const i_ma = this.corrente() * 1e3;
      const v = velocidade_px(i_ma);
      // trechos: 0 = do capacitor até a chave, 1 = trilho de baixo, 2 = ramo da bateria, 3 = ramo B
      this.fases[0] += v * dt;
      this.fases[1] += v * dt;
      if (this.carregando) {
        this.fases[2] += v * dt;
      } else {
        this.fases[3] += -v * dt;
      }
    }

    // geometria (normalizada)
    PIVO = [0.42, 0.0];
    A = [0.24, 0.0];
    B = [0.30, 0.34];

    desenhar(tela) {
      fundo_padrao(tela);
      const cir = new Circuito(tela, Math.max(90, tela.W * 0.13), Math.max(50, tela.H * 0.15), 10);
      this._cir = cir;
      const i = this.corrente();
      const E = this.p.E;

      const bat = [[0, 0.4], [0, 0], this.A];                       // bateria (+) até o terminal A
      const ramo_b = [this.B, [this.B[0], 1]];                      // terminal B até o trilho de baixo
      const topo = [this.PIVO, [1, 0], [1, 0.42]];                  // chave → resistor → placa de cima
      const baixo = [[1, 0.58], [1, 1], [this.B[0], 1]];            // placa de baixo → trilho
      const volta = [[this.B[0], 1], [0, 1], [0, 0.6]];             // trilho → bateria (−)

      for (const pts of [bat, ramo_b, topo, baixo, volta]) {
        tela.polilinha(cir.pts(pts), COR.fraco, 2);
      }
      const cor_q = COR.ambar;
      desenhar_cargas(tela, cir.pts(topo), this.fases[0], cor_q);
      desenhar_cargas(tela, cir.pts(baixo), this.fases[1], cor_q);
      desenhar_cargas(tela, cir.pts(volta.concat([])), this.fases[2], cor_q);
      desenhar_cargas(tela, cir.pts(bat), this.fases[2], cor_q);
      desenhar_cargas(tela, cir.pts(ramo_b), this.fases[3], cor_q);

      // bateria
      const [x, y1] = cir.p(0, 0.4);
      const y2 = cir.p(0, 0.6)[1];
      tela.linha(x, y1 - 1, x, y2 + 1, COR.fundo, 8);
      bateria(tela, x, y1, y2, fmt(E, 1, "V"));

      // chave
      const [px, py_] = cir.p(...this.PIVO);
      const [ax, ay] = cir.p(...this.A);
      const [bx, by] = cir.p(...this.B);
      tela.linha(ax + 1, ay, px - 1, py_, COR.fundo, 6);
      const destino = this.carregando ? [ax, ay] : [bx, by];
      tela.linha(px, py_, destino[0], destino[1], COR.texto, 3);
      for (const [[tx, ty], nome] of [[[ax, ay], "A"], [[bx, by], "B"]]) {
        tela.circulo(tx, ty, 5, COR.fundo, COR.texto, 2);
        tela.texto(nome, tx - 10, ty - 8, COR.fraco, 12, "right", "bottom", { mono: true });
      }
      tela.circulo(px, py_, 5, COR.texto);
      const estado = this.carregando ? "CARGA (chave em A)" : "DESCARGA (chave em B)";
      tela.texto(estado, px, py_ - 30, this.carregando ? COR.teal : COR.rosa, 13, "center",
        "bottom", { mono: true, negrito: true });
      this._chave_px = [px, py_, ax, ay, bx, by];

      // resistor
      const r1 = cir.p(0.58, 0);
      const r2 = cir.p(0.84, 0);
      const VR = i * this.p.R * 1e3;
      resistor(tela, r1[0], r1[1], r2[0], r2[1], Math.min(1.0, Math.abs(i) * 1e3 / 2),
        `R = ${py.fixo(this.p.R, 0)} kΩ\nVR = ${fmt(VR, 2)} V`);

      // capacitor
      const [cx, cy1] = cir.p(1, 0.42);
      const cy2 = cir.p(1, 0.58)[1];
      const meia = 34;
      tela.linha(cx - meia, cy1, cx + meia, cy1, COR.texto, 4);
      tela.linha(cx - meia, cy2, cx + meia, cy2, COR.texto, 4);
      const n = py.int(py.round(7 * Math.min(1.0, Math.abs(this.Vc) / Math.max(E, 1e-9))));
      for (let k = 0; k < n; k++) {
        const xx = cx - meia + 6 + k * (2 * meia - 12) / 6;
        tela.texto("+", xx, cy1 - 10, COR.vermelho, 13, "center", "middle", { negrito: true });
        tela.texto("−", xx, cy2 + 11, COR.azul, 13, "center", "middle", { negrito: true });
      }
      tela.texto(`C = ${py.fixo(this.p.C, 0)} µF`, cx - meia - 10, (cy1 + cy2) / 2 - 9, COR.texto, 12,
        "right", "middle", { mono: true });
      tela.texto(`Vc = ${fmt(this.Vc, 2)} V`, cx - meia - 10, (cy1 + cy2) / 2 + 9, COR.fraco, 12,
        "right", "middle", { mono: true });

      tela.texto(`τ = RC = ${fmt(this.tau(), 2)} s`, 16, 24, COR.teal, 14, { mono: true, negrito: true });
      const pct = E ? this.Vc / E * 100 : 0;
      tela.texto(`Vc = ${fmt(pct, 1)}% de E`, 16, 44, COR.fraco, 12, { mono: true });
    }

    ponteiro(tipo, x, y) {
      if (this._chave_px === undefined) {
        return;
      }
      const [px, py_, ax, ay, bx, by] = this._chave_px;
      const perto = Math.min(Math.hypot(x - (px + ax) / 2, y - (py_ + ay) / 2),
        Math.hypot(x - (px + bx) / 2, y - (py_ + by) / 2), Math.hypot(x - px, y - py_)) < 40;
      if (tipo === "baixo" && perto) {
        this.acao("chave");
      } else if (tipo === "move") {
        this.cursor = perto ? "pointer" : "default";
      }
    }

    medidas() {
      const i = this.corrente();
      const R = this.p.R * 1e3;
      const C = this.p.C * 1e-6;
      return [
        ["Chave", this.carregando ? "carga (A)" : "descarga (B)"],
        ["Constante de tempo τ = RC", fmt(this.tau(), 3, "s")],
        ["Tempo desde a última troca", fmt(this.t - this.ultima_troca, 2, "s")],
        ["… em unidades de τ", fmt((this.t - this.ultima_troca) / this.tau(), 2, "τ")],
        ["#Valores", ""],
        ["Tensão no capacitor Vc", fmt(this.Vc, 3, "V")],
        ["Tensão no resistor VR", fmt(i * R, 3, "V")],
        ["Corrente i", fmt(i * 1e3, 3, "mA")],
        ["Carga q = C·Vc", fmt_cient(C * this.Vc, 3, "C")],
        ["Energia U = C·Vc²/2", fmt(0.5 * C * this.Vc ** 2 * 1e3, 3, "mJ")],
      ];
    }

    amostra() {
      return [this.Vc, this.corrente() * this.p.R * 1e3];
    }
  }
  registrar_sim(CircuitoRC);


  // o que outros módulos podem usar (como "from .eletricidade import desenhar_cargas" no Python)
  MODULOS.eletricidade = { K, Circuito, comprimento, ponto_em, desenhar_cargas, resistor, bateria, velocidade_px };
})();
