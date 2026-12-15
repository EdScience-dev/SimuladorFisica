// Ondas e Óptica: onda em uma corda, interferência de duas fontes, refração e lentes.
// Tradução linha a linha de sims/ondas.py (mesmos nomes, mesma ordem). Os textos, os controles
// e o gráfico de cada simulação vêm de js/dados.js (gerado a partir do Python).
(function () {
  "use strict";

  // =====================================================================
  class Corda extends Simulacao {
    static id = "corda";

    L = 8.0;
    N = 241;
    VMAX = 5.0;

    reiniciar() {
      this.dx = this.L / (this.N - 1);
      this.dt_int = 0.9 * this.dx / this.VMAX;
      this.y = new Array(this.N).fill(0.0);
      this.yo = new Array(this.N).fill(0.0);
      this.acum = 0.0;
      this.fase = 0.0;
      this.tl = 0.0;
      this.t_pulso = this.p.fonte === "pulso" ? 0.0 : null;
      this.esc_y = null;
      this.i_ponto = Math.trunc(this.N * 0.6);
    }

    acao(nome) {
      if (nome === "pulso") {
        this.t_pulso = this.tl;
      }
    }

    _fonte() {
      const A = this.p.A / 100;
      if (this.p.fonte === "continua") {
        return A * Math.sin(this.fase);
      }
      if (this.t_pulso === null) {
        return 0.0;
      }
      const w = 1 / (2 * this.p.f);
      const s = this.tl - this.t_pulso;
      if (0 <= s && s <= w) {
        return A * Math.sin(Math.PI * s / w) ** 2;
      }
      return 0.0;
    }

    passo(dt) {
      this.acum += dt;
      const h = this.dt_int;
      const r = this.p.v * h / this.dx;
      const r2 = r * r;
      const amort = 1 - this.p.gama * h;
      const N = this.N;
      const ponta = this.p.ponta;
      while (this.acum >= h) {
        this.acum -= h;
        this.tl += h;
        if (this.p.fonte === "continua") {
          this.fase += 2 * Math.PI * this.p.f * h;
        }
        const y = this.y, yo = this.yo;
        const yn = new Array(N).fill(0.0);
        for (let i = 1; i < N - 1; i++) {
          const yi = y[i];
          yn[i] = yi + (yi - yo[i]) * amort + r2 * (y[i + 1] - 2 * yi + y[i - 1]);
        }
        yn[0] = this._fonte();
        if (ponta === "fixa") {
          yn[N - 1] = 0.0;
        } else if (ponta === "livre") {
          yn[N - 1] = yn[N - 2];
        } else {
          yn[N - 1] = y[N - 2] + (r - 1) / (r + 1) * (yn[N - 2] - y[N - 1]);
        }
        this.yo = y;
        this.y = yn;
      }
    }

    desenhar(tela) {
      fundo_padrao(tela);
      const W = tela.W, H = tela.H;
      const x0 = 70, x1 = W - 50;
      const yc = H * 0.5;
      const ex = (x1 - x0) / this.L;
      const base = (H * 0.3) / 0.2;
      let maior = Math.abs(this.y[0]);
      for (let i = 1; i < this.y.length; i++) {
        const a = Math.abs(this.y[i]);
        if (a > maior) maior = a;
      }
      const pico = Math.max(maior, this.p.A / 100, 1e-6);
      const alvo = Math.min(base, H * 0.4 / pico);
      this.esc_y = this.esc_y === null ? alvo : this.esc_y + (alvo - this.esc_y) * 0.08;
      const ey = Math.min(this.esc_y, alvo);

      // no tema claro, "linha"/"sup2" quase somem no fundo branco: haste e parede ficam mais escuras
      const haste = conforme_tema(COR.linha, "#B3BCC8");
      tela.linha(x0, yc, x1, yc, haste, 1, [4, 4]);
      // oscilador
      const y0 = yc - this.y[0] * ey;
      tela.retangulo(x0 - 50, y0 - 14, 36, 28, COR.sup2, COR.teal, 1.5, { raio: 3 });
      tela.linha(x0 - 14, y0, x0, y0, COR.teal, 2);
      tela.linha(x0 - 32, y0 + 14, x0 - 32, H - 20, haste, 3);
      // ponta direita
      const ponta = this.p.ponta;
      const yN = yc - this.y[this.y.length - 1] * ey;
      if (ponta === "fixa") {
        const borda = conforme_tema(COR.linha, "#8E98A6");
        tela.retangulo(x1, yc - 80, 14, 160, conforme_tema(COR.sup2, "#DDE2E9"), borda, 1);
        for (let k = 0; k < 8; k++) {
          tela.linha(x1 + 14, yc - 80 + k * 20, x1 + 24, yc - 70 + k * 20, borda, 1);
        }
      } else if (ponta === "livre") {
        tela.linha(x1 + 6, yc - 120, x1 + 6, yc + 120, COR.fraco, 3);
        tela.circulo(x1 + 6, yN, 7, null, COR.ambar, 2);
      } else {
        tela.texto("→ continua…", x1 + 4, yc - 16, COR.fraco, 11, "left", "bottom", { mono: true });
      }

      // corda
      const pts = this.y.map((v, i) => [x0 + i * this.dx * ex, yc - v * ey]);
      tela.polilinha(pts, COR.texto, 2.2);
      const [px, py_] = pts[this.i_ponto];
      tela.linha(px, yc - 6, px, yc + 6, rgba(COR.vermelho, 0.6), 1);
      tela.circulo(px, py_, 6, COR.vermelho);

      // régua de λ
      if (this.p.regua && this.p.fonte === "continua") {
        const lam = this.p.v / this.p.f;
        if (lam < this.L) {
          const ya = H * 0.13;
          const xa = x0, xb = x0 + lam * ex;
          tela.linha(xa, ya, xb, ya, COR.ambar, 2);
          tela.linha(xa, ya - 6, xa, ya + 6, COR.ambar, 2);
          tela.linha(xb, ya - 6, xb, ya + 6, COR.ambar, 2);
          tela.texto(`λ = ${fmt(lam, 2)} m`, (xa + xb) / 2, ya - 8, COR.ambar, 13, "center", "bottom",
            { mono: true, negrito: true });
        }
      }
      // régua vertical
      const ref = ey * 0.1 < H * 0.35 ? 0.1 : 0.05;
      tela.linha(20, yc, 20, yc - ref * ey, COR.fraco, 2);
      tela.texto(`${fmt(ref * 100, 0)} cm`, 26, yc - ref * ey / 2, COR.fraco, 11, "left", "middle", { mono: true });
      // régua horizontal
      tela.linha(x0, H - 18, x0 + ex, H - 18, COR.fraco, 2);
      tela.texto("1 m", x0 + ex / 2, H - 24, COR.fraco, 11, "center", "bottom", { mono: true });
    }

    medidas() {
      const v = this.p.v, f = this.p.f;
      const r = [["Velocidade v", fmt(v, 2, "m/s")],
        ["Frequência f", fmt(f, 2, "Hz")],
        ["Período T = 1/f", fmt(1 / f, 2, "s")],
        ["Comprimento de onda λ = v/f", fmt(v / f, 2, "m")],
        ["Comprimento da corda L", fmt(this.L, 1, "m")]];
      if (this.p.ponta === "livre") {
        r.push(["#Ressonâncias (ponta livre)", ""]);
        for (const n of [1, 2, 3]) {
          r.push([`f${n} = ${2 * n - 1}v/4L`, fmt((2 * n - 1) * v / (4 * this.L), 3, "Hz")]);
        }
      } else {
        r.push(["#Ressonâncias (duas pontas presas)", ""]);
        for (const n of [1, 2, 3, 4]) {
          r.push([`f${n} = ${n}v/2L`, fmt(n * v / (2 * this.L), 3, "Hz")]);
        }
      }
      return r;
    }

    amostra() {
      return [this.y[this.i_ponto] * 100];
    }
  }
  registrar_sim(Corda);


  // =====================================================================
  /** Valor de 2 dígitos hexadecimais de uma cor '#RRGGBB' (int(cor[i:i + 2], 16) do Python). */
  function _hex(cor, i) {
    return parseInt(cor.slice(i, i + 2), 16);
  }

  /** max(lista) do Python para uma lista de números (sem NaN). */
  function _maximo(lista) {
    let m = lista[0];
    for (let i = 1; i < lista.length; i++) if (lista[i] > m) m = lista[i];
    return m;
  }

  /** chave == self._chave do Python (tupla de números/booleanos comparada item a item). */
  function _mesma_chave(a, b) {
    if (!b || a.length !== b.length) return false;
    for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return false;
    return true;
  }

  class Interferencia extends Simulacao {
    static id = "interferencia";

    LARG_CM = 40.0;
    GW = 160;
    F = 1.0;  // frequência visual (Hz)

    // Cuba de ondas. Escuro: água escura com cristas claras. Claro: água clara com cristas escuras.
    // (vale, repouso, crista) para as ondas; (zero, meio, máximo, expoente) para a intensidade média.
    // No claro a curva é mais íngreme (expoente menor): as franjas fracas, longe das fontes, continuam
    // visíveis sobre o fundo creme.
    CUBA_ESCURO = ["#0E2236", "#123E5E", "#BFF3EE"];
    CUBA_CLARO = ["#F4FAFD", "#BFDCEA", "#0B4568"];
    INTENS_CLARO = ["#FBF7EF", "#D98522", "#6E3604", 0.5];

    reiniciar() {
      this._chave = null;
      this.mouse = null;
      if (this._lut_tema !== tema()) {
        this._montar_luts();
      }
    }

    tema_mudou() {
      this._montar_luts();
      this._chave = null;          // refaz também a imagem da intensidade (buf_int)
    }

    /** Tabelas de cor (uma vez por tema): onda instantânea (_lut) e intensidade média (_lut2).
     *  Em JS cada tabela é um Uint8Array com 257 cores RGBA seguidas (4 bytes por cor). */
    _montar_luts() {
      const [vale, repouso, crista] = conforme_tema(this.CUBA_ESCURO, this.CUBA_CLARO);
      const lut = new Uint8Array(257 * 4);
      for (let k = 0; k < 257; k++) {
        const v = (k - 128) / 128.0;           // -1..1
        let cor;
        if (v < 0) {
          cor = misturar(vale, repouso, 1 + v);
        } else {
          cor = misturar(repouso, crista, v ** 0.8);
        }
        lut.set([_hex(cor, 1), _hex(cor, 3), _hex(cor, 5), 255], k * 4);
      }
      this._lut = lut;
      const [zero, meio, maximo, expo] = conforme_tema(["#0B0E12", COR.ambar, "#FFF4DD", 0.7], this.INTENS_CLARO);
      const lut2 = new Uint8Array(257 * 4);
      for (let k = 0; k < 257; k++) {
        const f = Math.min(1.0, k / 256);
        const cor = f < 0.75 ? misturar(zero, meio, f ** expo)
          : misturar(meio, maximo, (f - 0.75) / 0.25);
        lut2.set([_hex(cor, 1), _hex(cor, 3), _hex(cor, 5), 255], k * 4);
      }
      this._lut2 = lut2;
      this._lut_tema = tema();
    }

    fontes(Hcm) {
      const d = this.p.d;
      const xs = 5.0;
      return [[xs, Hcm / 2 - d / 2], [xs, Hcm / 2 + d / 2]];
    }

    _preparar(W, H) {
      const gw = this.GW;
      const gh = Math.max(2, py.round(gw * H / W));
      const cm_px = this.LARG_CM / gw;
      const Hcm = gh * cm_px;
      const [[x1, y1], [x2, y2]] = this.fontes(Hcm);
      const k = 2 * Math.PI / this.p.lam;
      const fase = py.radians(this.p.fase);
      const liga2 = this.p.fonte2;
      const n = gw * gh;
      const CR = new Float64Array(n), CI = new Float64Array(n), I = new Float64Array(n);
      let m = 0;
      for (let j = 0; j < gh; j++) {
        const y = (j + 0.5) * cm_px;
        for (let i = 0; i < gw; i++) {
          const x = (i + 0.5) * cm_px;
          const r1 = Math.hypot(x - x1, y - y1);
          const a1 = 1 / Math.sqrt(1 + r1 / 2);
          let cr = a1 * Math.cos(k * r1);
          let ci = -a1 * Math.sin(k * r1);
          if (liga2) {
            const r2 = Math.hypot(x - x2, y - y2);
            const a2 = 1 / Math.sqrt(1 + r2 / 2);
            cr += a2 * Math.cos(k * r2 + fase);
            ci -= a2 * Math.sin(k * r2 + fase);
          }
          CR[m] = cr;
          CI[m] = ci;
          I[m] = cr * cr + ci * ci;
          m++;
        }
      }
      this.CR = CR;
      this.CI = CI;
      this.I = I;
      this.gw = gw;
      this.gh = gh;
      this.cm_px = cm_px;
      this.Hcm = Hcm;
      const imax = Math.max(_maximo(I), 1e-9);
      const lut2 = this._lut2;
      const buf = new Uint8ClampedArray(n * 4);
      for (let q = 0; q < n; q++) {
        const c = Math.min(256, Math.trunc(I[q] / imax * 256)) * 4;
        const b = q * 4;
        buf[b] = lut2[c];
        buf[b + 1] = lut2[c + 1];
        buf[b + 2] = lut2[c + 2];
        buf[b + 3] = lut2[c + 3];
      }
      this.buf_int = buf;
    }

    desenhar(tela) {
      const W = tela.W, H = tela.H;
      const chave = [this.p.lam, this.p.d, this.p.fase, this.p.fonte2, W, H];
      if (!_mesma_chave(chave, this._chave)) {
        this._preparar(W, H);
        this._chave = chave;
      }
      tela.limpar(conforme_tema("#0E2236", this.CUBA_CLARO[1]));
      const esc = W / this.LARG_CM;          // px por cm
      let buf;
      if (this.p.modo === "onda") {
        const w = 2 * Math.PI * this.F * this.t;
        const c = Math.cos(w), s = Math.sin(w);
        const lut = this._lut;
        const CR = this.CR, CI = this.CI, n = CR.length;
        buf = new Uint8ClampedArray(n * 4);
        for (let q = 0; q < n; q++) {
          const e = Math.trunc((CR[q] * c - CI[q] * s) * 63.0 + 128.0) * 4;
          const b = q * 4;
          buf[b] = lut[e];
          buf[b + 1] = lut[e + 1];
          buf[b + 2] = lut[e + 2];
          buf[b + 3] = lut[e + 3];
        }
      } else {
        buf = this.buf_int;
      }
      tela.pixels(buf, this.gw, this.gh, 0, 0, W, this.gh * this.cm_px * esc);

      // anteparo: intensidade na última coluna
      const faixa = 46;
      tela.retangulo(W - faixa, 0, faixa, H, rgba(COR.fundo, 0.85));
      const gw = this.gw;
      const imax = Math.max(_maximo(this.I), 1e-9);
      const pts = [];
      for (let j = 0; j < this.gh; j++) {
        const v = this.I[j * gw + gw - 1] / imax;
        pts.push([W - faixa + 4 + v * (faixa - 8), (j + 0.5) * this.cm_px * esc]);
      }
      tela.polilinha(pts, COR.ambar, 2);
      tela.texto("anteparo", W - faixa / 2, 12, COR.fraco, 10, "center", "middle", { mono: true });

      // fontes
      const [[x1, y1], [x2, y2]] = this.fontes(this.Hcm);
      tela.circulo(x1 * esc, y1 * esc, 6, COR.ambar, COR.texto, 1.5);
      tela.texto("S1", x1 * esc - 10, y1 * esc, COR.texto, 12, "right", "middle", { negrito: true });
      if (this.p.fonte2) {
        tela.circulo(x2 * esc, y2 * esc, 6, COR.ambar, COR.texto, 1.5);
        tela.texto("S2", x2 * esc - 10, y2 * esc, COR.texto, 12, "right", "middle", { negrito: true });
      }

      if (this.mouse) {
        const [mx, my] = this.mouse;
        tela.linha(x1 * esc, y1 * esc, mx, my, rgba(COR.texto, 0.7), 1.2, [5, 4]);
        if (this.p.fonte2) {
          tela.linha(x2 * esc, y2 * esc, mx, my, rgba(COR.texto, 0.7), 1.2, [5, 4]);
        }
        tela.circulo(mx, my, 4, COR.vermelho);
        const info = this._info_ponto(mx / esc, my / esc);
        if (info) {
          tela.texto(`Δ = ${fmt(info[1], 2)} λ  →  ${info[2]}`, mx + 12, my - 12, COR.texto, 12,
            mx < W - 280 ? "left" : "right", "bottom", { mono: true, fundo: rgba(COR.fundo, 0.85) });
        }
      }
      tela.linha(14, 26, 14 + 5 * esc, 26, COR.texto, 2);
      tela.texto("5 cm", 14 + 2.5 * esc, 20, COR.texto, 11, "center", "bottom", { mono: true });
    }

    _info_ponto(x, y) {
      if (!this.p.fonte2) {
        return null;
      }
      const [[x1, y1], [x2, y2]] = this.fontes(this.Hcm);
      const delta = Math.abs(Math.hypot(x - x1, y - y1) - Math.hypot(x - x2, y - y2));
      const em_l = delta / this.p.lam;
      const frac = py.mod(em_l, 1.0);
      let dist_int = Math.min(frac, 1 - frac);
      let construtiva, destrutiva;
      if (this.p.fase === 180) {
        dist_int = Math.abs(frac - 0.5);
        construtiva = Math.abs(frac - 0.5) < 0.12;
        destrutiva = dist_int > 0.38;
      } else {
        construtiva = dist_int < 0.12;
        destrutiva = Math.abs(frac - 0.5) < 0.12;
      }
      const tipo = construtiva ? "construtiva" : (destrutiva ? "destrutiva" : "intermediária");
      return [delta, em_l, tipo];
    }

    ponteiro(tipo, x, y) {
      this.mouse = [x, y];
      this.cursor = "crosshair";
    }

    medidas() {
      const lam = this.p.lam, d = this.p.d;
      let r = [["Comprimento de onda λ", fmt(lam, 1, "cm")],
        ["Distância entre fontes d", fmt(d, 1, "cm")],
        ["d / λ", fmt(d / lam, 2)],
        ["Linhas de máximo (em fase) ≈ 2·⌊d/λ⌋ + 1", this.p.fonte2 ? String(2 * Math.trunc(d / lam) + 1) : "—"]];
      if (this.mouse && this._chave) {
        const esc = this._chave[4] / this.LARG_CM;
        const info = this._info_ponto(this.mouse[0] / esc, this.mouse[1] / esc);
        if (info) {
          r = r.concat([["#No ponteiro do mouse", ""],
            ["Diferença de caminho Δ", fmt(info[0], 2, "cm")],
            ["Δ em comprimentos de onda", fmt(info[1], 2, "λ")],
            ["Interferência", info[2]]]);
        }
      }
      return r;
    }
  }
  registrar_sim(Interferencia);

  // =====================================================================
  const MATERIAIS = [[1.00, "ar"], [1.33, "água"], [1.36, "álcool"], [1.47, "glicerina"], [1.50, "vidro"],
    [1.65, "vidro denso"], [2.42, "diamante"]];


  function nome_material(n) {
    const m = py.min_por(MATERIAIS, a => Math.abs(a[0] - n));
    return Math.abs(m[0] - n) <= 0.02 ? m[1] : null;
  }

  class Refracao extends Simulacao {
    static id = "refracao";

    calcular() {
      const n1 = this.p.n1, n2 = this.p.n2;
      const t1 = py.radians(this.p.th1);
      const s2 = n1 * Math.sin(t1) / n2;
      if (s2 >= 1) {
        return [t1, null, 1.0];
      }
      const t2 = Math.asin(s2);
      const ci = Math.cos(t1), ct = Math.cos(t2);
      const rs = (n1 * ci - n2 * ct) / (n1 * ci + n2 * ct);
      const rp = (n2 * ci - n1 * ct) / (n2 * ci + n1 * ct);
      return [t1, t2, (rs * rs + rp * rp) / 2];
    }

    desenhar(tela) {
      const W = tela.W, H = tela.H;
      const n1 = this.p.n1, n2 = this.p.n2;
      tela.limpar();
      // meio menos refringente → quase o fundo; mais refringente → azul (escuro no tema escuro, claro no claro).
      // No claro o azul máximo fica suave (luminância ~0,58) para os arcos θ e o rótulo "normal", que não têm
      // caixa de fundo, manterem ~3:1 mesmo no diamante.
      const [m0, m1] = conforme_tema(["#141A22", "#1F4A6B"], ["#F5F7FA", "#ADCDE8"]);
      const cor1 = misturar(m0, m1, (n1 - 1) / 1.5);
      const cor2 = misturar(m0, m1, (n2 - 1) / 1.5);
      const ox = W / 2, oy = H / 2;
      tela.retangulo(0, 0, W, oy, cor1);
      tela.retangulo(0, oy, W, H - oy, cor2);
      tela.linha(0, oy, W, oy, COR.fraco, 1.5);
      tela.linha(ox, 10, ox, H - 10, COR.fraco, 1, [6, 5]);
      tela.texto("normal", ox + 6, 14, COR.fraco, 11, "left", "top", { mono: true });
      for (const [n, y, base] of [[n1, 14, "top"], [n2, H - 14, "bottom"]]) {
        const nome = nome_material(n);
        const txt = `n = ${fmt(n, 2)}` + (nome ? ` (${nome})` : "");
        tela.texto((base === "top" ? "Meio 1: " : "Meio 2: ") + txt, 14, y, COR.texto, 13, "left", base,
          { mono: true });
      }

      const [t1, t2, R] = this.calcular();
      const comp = Math.min(W, H) * 0.46;
      const lx = ox - comp * Math.sin(t1), ly = oy - comp * Math.cos(t1);
      this._laser = [lx, ly, ox, oy];
      // feixe = faixa vermelha translúcida + traços que andam (claros no escuro, vermelho escuro no claro,
      // senão o raio fraco some no fundo branco)
      const [luz, nucleo] = conforme_tema(["#FF5A4F", "#FFD2CC"], ["#E0352B", "#A3160D"]);
      const andar = -this.t * 90;

      const raio = (xa, ya, xb, yb, forca) => {
        if (forca < 0.01) {
          return;
        }
        tela.linha(xa, ya, xb, yb, rgba(luz, 0.25 + 0.35 * forca), 1 + 5 * forca);
        tela.linha(xa, ya, xb, yb, rgba(nucleo, 0.5 + 0.5 * forca), 1.2 + 1.5 * forca, [12, 16], andar);
      };

      raio(lx, ly, ox, oy, 1.0);
      if (this.p.refl || t2 === null) {
        raio(ox, oy, ox + comp * Math.sin(t1), oy - comp * Math.cos(t1), R);
      }
      if (t2 !== null) {
        raio(ox, oy, ox + comp * Math.sin(t2), oy + comp * Math.cos(t2), 1 - R);
      }

      // laser
      tela.salvar();
      tela.transladar(lx, ly);
      tela.rotacionar(Math.atan2(oy - ly, ox - lx));
      tela.retangulo(-34, -9, 40, 18, COR.sup2, COR.texto, 1.5, { raio: 3 });
      tela.retangulo(2, -4, 6, 8, luz);
      tela.restaurar();

      if (this.p.angulos) {
        const r = 60;
        tela.arco(ox, oy, r, -Math.PI / 2 - t1, -Math.PI / 2, COR.ambar, 2);
        tela.texto(`θ1 = ${fmt(py.degrees(t1), 1)}°`, ox - 10, oy - r - 12, COR.ambar, 13, "right",
          "bottom", { mono: true, negrito: true, fundo: rgba(COR.fundo, 0.8) });
        if (this.p.refl) {
          tela.arco(ox, oy, r - 14, -Math.PI / 2, -Math.PI / 2 + t1,
            rgba(COR.ambar, conforme_tema(0.6, 0.8)), 1.5);
        }
        if (t2 !== null) {
          tela.arco(ox, oy, r, Math.PI / 2 - t2, Math.PI / 2, COR.teal, 2);
          tela.texto(`θ2 = ${fmt(py.degrees(t2), 1)}°`, ox - 10, oy + r + 12, COR.teal, 13, "right",
            "top", { mono: true, negrito: true, fundo: rgba(COR.fundo, 0.8) });
        }
      }
      if (t2 === null) {
        tela.texto("REFLEXÃO TOTAL", ox + 20, oy + 40, COR.vermelho, 16, "left", "top", { negrito: true,
          mono: true });
      }
    }

    ponteiro(tipo, x, y) {
      if (this._laser === undefined) {
        return;
      }
      const [lx, ly, ox, oy] = this._laser;
      if (tipo === "baixo") {
        this._arr = Math.hypot(x - lx, y - ly) < 40 || (y < oy && x < ox);
      } else if (tipo === "move") {
        const perto = Math.hypot(x - lx, y - ly) < 40;
        if ((this._arr || false) && y < oy) {
          const ang = py.degrees(Math.atan2(Math.abs(ox - x), oy - y));
          this.definir("th1", py.round(Math.min(89, Math.max(0, ang))));
        }
        this.cursor = (this._arr || false) ? "grabbing" : (perto ? "grab" : "default");
      } else if (tipo === "cima") {
        this._arr = false;
      }
    }

    medidas() {
      const n1 = this.p.n1, n2 = this.p.n2;
      const [t1, t2, R] = this.calcular();
      const c = 3.0e8;
      const r = [["Ângulo de incidência θ1", fmt(py.degrees(t1), 1, "°")],
        ["Ângulo de reflexão", fmt(py.degrees(t1), 1, "°")],
        ["Ângulo de refração θ2", t2 !== null ? fmt(py.degrees(t2), 1, "°") : "não há (reflexão total)"],
        ["Ângulo limite θL", n1 > n2 ? fmt(py.degrees(Math.asin(n2 / n1)), 1, "°") : "não existe (n1 ≤ n2)"],
        ["#Velocidade da luz", ""],
        ["No meio 1: c/n1", fmt(c / n1 / 1e8, 2, "× 10⁸ m/s")],
        ["No meio 2: c/n2", fmt(c / n2 / 1e8, 2, "× 10⁸ m/s")],
        ["#Energia da luz", ""],
        ["Refletida", fmt(R * 100, 1, "%")],
        ["Transmitida", fmt((1 - R) * 100, 1, "%")]];
      return r;
    }
  }
  registrar_sim(Refracao);


  // =====================================================================
  class Lentes extends Simulacao {
    static id = "lentes";

    MEIA = 58.0;  // meia-largura visível (cm)

    imagem() {
      const fs = this.p.tipo === "conv" ? this.p.f : -this.p.f;
      const p = this.p.p;
      if (Math.abs(p - fs) < 0.05) {
        return [fs, null, null];
      }
      const q = 1 / (1 / fs - 1 / p);
      return [fs, q, -q / p];
    }

    desenhar(tela) {
      fundo_padrao(tela);
      const W = tela.W, H = tela.H;
      const esc = W / (2 * this.MEIA);
      const cx = W / 2, cy = H * 0.55;
      this._geo = [esc, cx, cy];
      const X = x => cx + x * esc;
      const Y = y => cy - y * esc;
      const [fs, q, A] = this.imagem();
      const p = this.p.p, o = this.p.o;
      const f = this.p.f;

      tela.linha(0, cy, W, cy, COR.fraco, 1.2);
      for (const [xf, nome] of [[-f, "F"], [f, "F'"], [-2 * f, "2F"], [2 * f, "2F'"]]) {
        if (Math.abs(xf) < this.MEIA) {
          tela.circulo(X(xf), cy, 3.5, !nome.includes("2") ? COR.teal : COR.fraco);
          tela.texto(nome, X(xf), cy + 8, !nome.includes("2") ? COR.teal : COR.fraco, 12,
            "center", "top", { mono: true });
        }
      }
      // lente
      const hl = Math.min(H * 0.42, 18 * esc);
      const conv = this.p.tipo === "conv";
      const c = tela.ctx;
      c.beginPath();
      if (conv) {
        c.ellipse(cx, cy, 9, hl, 0, 0, 2 * Math.PI);
      } else {
        c.moveTo(cx - 10, cy - hl);
        c.lineTo(cx + 10, cy - hl);
        c.quadraticCurveTo(cx + 2, cy, cx + 10, cy + hl);
        c.lineTo(cx - 10, cy + hl);
        c.quadraticCurveTo(cx - 2, cy, cx - 10, cy - hl);
      }
      c.fillStyle = rgba(COR.azul, 0.18);
      c.fill();
      c.strokeStyle = rgba(COR.azul, 0.7);
      c.lineWidth = 1.5;
      c.stroke();
      tela.linha(cx, cy - hl, cx, cy + hl, COR.azul, 1.5);
      for (const s of [-1, 1]) {
        const yb = cy + s * hl;
        const d = conv ? -s * 10 : s * 10;
        tela.linha(cx, yb, cx - 8, yb + d, COR.azul, 1.5);
        tela.linha(cx, yb, cx + 8, yb + d, COR.azul, 1.5);
      }

      // objeto
      tela.seta(X(-p), cy, X(-p), Y(o), COR.ambar, 3, 12);
      tela.texto("objeto", X(-p), cy + 22, COR.ambar, 12, "center", "top", { mono: true });

      // raios
      if (this.p.raios) {
        const borda = this.MEIA;
        const cores = [COR.vermelho, COR.verde, COR.roxo];
        // cada raio: ponto na lente (0, yl) e direção de saída (dx, dy)
        const raios = [[o, conv ? [fs, -o] : [-fs, o]],
          [0.0, [p, -o]]];
        if (Math.abs(p - fs) > 0.05) {
          const yl = -o * fs / (p - fs);
          raios.push([yl, [1.0, 0.0]]);
        }
        raios.forEach(([yl, [dx, dy]], k) => {
          const cor = cores[k];
          tela.linha(X(-p), Y(o), X(0), Y(yl), cor, 1.8);
          const norma = Math.hypot(dx, dy);
          dx = dx / norma;
          dy = dy / norma;
          const t_fim = dx > 1e-9 ? (borda - 0) / dx : 200;
          const xe = 0 + dx * t_fim, ye = yl + dy * t_fim;
          tela.linha(X(0), Y(yl), X(xe), Y(ye), cor, 1.8);
          if (q !== null && q < 0) {   // prolongamento até a imagem virtual
            const tvirt = Math.abs(dx) > 1e-9 ? q / dx : 0;
            tela.linha(X(0), Y(yl), X(dx * tvirt), Y(yl + dy * tvirt), rgba(cor, conforme_tema(0.6, 0.8)),
              1.3, [6, 5]);
          }
        });
      }
      // imagem
      if (q !== null) {
        const hi = A * o;
        const real = q > 0;
        if (Math.abs(q) < this.MEIA * 1.5) {
          const cor = real ? COR.teal : rgba(COR.teal, 0.75);
          if (real) {
            tela.seta(X(q), cy, X(q), Y(hi), cor, 3, 12);
          } else {
            tela.linha(X(q), cy, X(q), Y(hi), cor, 2.5, [6, 4]);
            tela.seta(X(q), Y(hi * 0.6), X(q), Y(hi), cor, 2.5, 12);
          }
          tela.texto("imagem " + (real ? "real" : "virtual"), X(q), cy + (hi > 0 ? 22 : -22),
            COR.teal, 12, "center", hi > 0 ? "top" : "bottom", { mono: true });
        } else {
          tela.texto("imagem muito distante (fora da tela)", W - 14, 24, COR.teal, 13, "right", { mono: true });
        }
      } else {
        tela.texto("Objeto no foco: os raios saem paralelos e a imagem vai para o infinito",
          14, 24, COR.teal, 13, { mono: true });
      }
      tela.linha(W - 14 - 10 * esc, H - 16, W - 14, H - 16, COR.fraco, 2);
      tela.texto("10 cm", W - 14 - 5 * esc, H - 22, COR.fraco, 11, "center", "bottom", { mono: true });
    }

    ponteiro(tipo, x, y) {
      if (this._geo === undefined) {
        return;
      }
      const [esc, cx, cy] = this._geo;
      const xo = cx - this.p.p * esc;
      const perto = Math.abs(x - xo) < 20 && cy - (this.p.o * esc + 15) < y && y < cy + 15;
      if (tipo === "baixo" && perto) {
        this._arr = true;
      } else if (tipo === "move") {
        if (this._arr || false) {
          const p = (cx - x) / esc;
          this.definir("p", py.round(Math.min(60, Math.max(3, p)) * 2) / 2);
        }
        this.cursor = (this._arr || false) ? "grabbing" : (perto ? "grab" : "default");
      } else if (tipo === "cima") {
        this._arr = false;
      }
    }

    medidas() {
      const [fs, q, A] = this.imagem();
      let r = [["Distância focal f", fmt(fs, 1, "cm")],
        ["Vergência V = 1/f", fmt(100 / fs, 2, "di")],
        ["Distância do objeto p", fmt(this.p.p, 1, "cm")]];
      if (q === null) {
        r = r.concat([["Distância da imagem p'", "infinita"], ["Natureza", "imagem imprópria (no infinito)"]]);
        return r;
      }
      const nat = [q > 0 ? "real" : "virtual", A < 0 ? "invertida" : "direita",
        Math.abs(A) > 1.005 ? "maior" : (Math.abs(A) < 0.995 ? "menor" : "do mesmo tamanho")];
      r = r.concat([["Distância da imagem p'", fmt(q, 1, "cm")],
        ["Aumento A = −p'/p", fmt(A, 2)],
        ["Altura da imagem", fmt(A * this.p.o, 1, "cm")],
        ["Natureza", nat.join(", ")]]);
      return r;
    }
  }
  registrar_sim(Lentes);


  // o que outros módulos podem usar (como "from sims.ondas import nome_material" no Python)
  MODULOS.ondas = { MATERIAIS, nome_material };
})();
