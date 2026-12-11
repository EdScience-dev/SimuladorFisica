// Mecânica: lançamento oblíquo, pêndulo, massa-mola, plano inclinado e colisões.
// Tradução linha a linha de sims/mecanica.py (mesmos nomes, mesma ordem). Os textos, os controles
// e o gráfico de cada simulação vêm de js/dados.js (gerado a partir do Python).
(function () {
  "use strict";

  // ----- cores que mudam com o tema (sempre calculadas na hora do desenho) -----
  /** Contorno de teto, parede, rampa, chão e marcações do trilho.
   *  No claro, COR.linha quase some no fundo branco e se confunde com a grade. */
  function _estrutura() {
    return conforme_tema(COR.linha, "#A9B3BF");
  }

  /** Faixa do chão / trilho. No claro, COR.sup2 some no fundo quase branco. */
  function _piso() {
    return conforme_tema(COR.sup2, COR.linha);
  }

  const _HALO = [[-1.2, -1.2], [1.2, -1.2], [-1.2, 1.2], [1.2, 1.2]];   // 4 cópias deslocadas = contorno de ~1 px

  /** Rótulo em negrito que pode cair sobre a massa, o bloco ou outra seta.
   *  No tema claro ganha um contorno fino da cor do fundo (só em volta das letras), que o separa
   *  do que está atrás. No escuro é um tela.texto comum, como antes. */
  function _texto_halo(tela, txt, x, y, cor, tam = 12, alinhar = "center", base = "middle") {
    const halo = conforme_tema(null, COR.fundo);
    if (halo) {
      for (const [dx, dy] of _HALO) {
        tela.texto(txt, x + dx, y + dy, halo, tam, alinhar, base, { negrito: true });
      }
    }
    tela.texto(txt, x, y, cor, tam, alinhar, base, { negrito: true });
  }

  /** tela.seta com rótulo. No tema escuro é idêntica a tela.seta; no claro, o rótulo sai com halo. */
  function _seta(tela, x1, y1, x2, y2, cor, larg, cabeca = 9.0, rotulo = null) {
    if (!rotulo || !tema_claro()) {
      tela.seta(x1, y1, x2, y2, cor, larg, cabeca, rotulo);
      return;
    }
    const tam = Math.hypot(x2 - x1, y2 - y1);
    if (tam < 0.5) return;
    tela.seta(x1, y1, x2, y2, cor, larg, cabeca);
    const ux = (x2 - x1) / tam, uy = (y2 - y1) / tam;
    // mesma posição do rótulo em Tela.seta
    _texto_halo(tela, rotulo, x2 + ux * 8 - uy * 10, y2 + uy * 8 + ux * 10, cor);
  }

  /** Eixos com marcações em metros (origem no canto inferior esquerdo da região). */
  function eixos_metros(tela, mapa, xmax, ymax, x0 = 0.0, y0 = 0.0) {
    const px = passo_bonito(xmax - x0, 6);
    const py_ = passo_bonito(ymax - y0, 5);
    const cx = casas_para(px), cy = casas_para(py_);
    const [X0, Y0] = mapa.xy(x0, y0);
    tela.linha(X0, Y0, mapa.x(xmax), Y0, COR.fraco, 1);
    tela.linha(X0, Y0, X0, mapa.y(ymax), COR.fraco, 1);
    let v = Math.ceil(x0 / px) * px;
    while (v <= xmax + 1e-9) {
      const x = mapa.x(v);
      tela.linha(x, Y0, x, Y0 + 5, COR.fraco, 1);
      tela.texto(fmt(v, cx), x, Y0 + 8, COR.fraco, 11, "center", "top", { mono: true });
      v += px;
    }
    v = Math.ceil(y0 / py_) * py_;
    while (v <= ymax + 1e-9) {
      const y = mapa.y(v);
      if (v > y0) {
        tela.linha(X0 - 5, y, X0, y, COR.fraco, 1);
        tela.texto(fmt(v, cy), X0 - 8, y, COR.fraco, 11, "right", "middle", { mono: true });
      }
      v += py_;
    }
    tela.texto("x (m)", mapa.x(xmax), Y0 - 6, COR.fraco, 11, "right", "bottom", { mono: true });
    tela.texto("y (m)", X0 + 6, mapa.y(ymax), COR.fraco, 11, "left", "top", { mono: true });
  }


  // =====================================================================
  class Lancamento extends Simulacao {
    static id = "lancamento";

    K_AR = 0.01;  // coeficiente de arrasto por massa (1/m), da ordem de uma bola de beisebol

    previsto() {
      const v0 = this.p.v0, g = this.p.g, h0 = this.p.h0;
      const th = py.radians(this.p.ang);
      const vx = v0 * Math.cos(th), vy = v0 * Math.sin(th);
      const tv = (vy + Math.sqrt(vy * vy + 2 * g * h0)) / g;
      return [tv, vx * tv, h0 + vy * vy / (2 * g)];
    }

    reiniciar() {
      if (this.anteriores === undefined) {
        this.anteriores = [];
      } else if (this.terminou_antes && this.p.comparar && this.rastro.length > 3) {
        this.anteriores.push([this.rastro, this.rotulo]);
        this.anteriores = this.anteriores.slice(-6);
      }
      const th = py.radians(this.p.ang);
      this.x = 0.0;
      this.y = this.p.h0;
      this.vx = this.p.v0 * Math.cos(th);
      this.vy = this.p.v0 * Math.sin(th);
      this.rastro = [[this.x, this.y]];
      this.marcas = [[this.x, this.y]];
      this.prox_marca = 0.1;
      this.ymax_real = this.y;
      this.rotulo = `${py.fixo(this.p.ang, 0)}°, ${fmt(this.p.v0, 1)} m/s`;
      this.terminou_antes = false;
    }

    acao(nome) {
      if (nome === "limpar") this.anteriores = [];
    }

    _deriv(vx, vy) {
      const g = this.p.g;
      if (this.p.ar) {
        const v = Math.hypot(vx, vy);
        return [-this.K_AR * v * vx, -g - this.K_AR * v * vy];
      }
      return [0.0, -g];
    }

    passo(dt) {
      const n = Math.max(1, Math.trunc(Math.ceil(dt / 0.004)));
      const h = dt / n;
      for (let i = 0; i < n; i++) {
        const x0 = this.x, y0 = this.y, vx0 = this.vx, vy0 = this.vy;
        // Runge-Kutta 4
        const a1 = this._deriv(vx0, vy0);
        const a2 = this._deriv(vx0 + a1[0] * h / 2, vy0 + a1[1] * h / 2);
        const a3 = this._deriv(vx0 + a2[0] * h / 2, vy0 + a2[1] * h / 2);
        const a4 = this._deriv(vx0 + a3[0] * h, vy0 + a3[1] * h);
        const k1 = [vx0, vy0];
        const k2 = [vx0 + a1[0] * h / 2, vy0 + a1[1] * h / 2];
        const k3 = [vx0 + a2[0] * h / 2, vy0 + a2[1] * h / 2];
        const k4 = [vx0 + a3[0] * h, vy0 + a3[1] * h];
        this.x += h / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]);
        this.y += h / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]);
        this.vx += h / 6 * (a1[0] + 2 * a2[0] + 2 * a3[0] + a4[0]);
        this.vy += h / 6 * (a1[1] + 2 * a2[1] + 2 * a3[1] + a4[1]);
        this.ymax_real = Math.max(this.ymax_real, this.y);
        if (this.y < 0 && (this.t > 0 || this.vy < 0)) {
          const f = (y0 !== this.y) ? y0 / (y0 - this.y) : 1.0;
          this.x = x0 + (this.x - x0) * f;
          this.vx = vx0 + (this.vx - vx0) * f;
          this.vy = vy0 + (this.vy - vy0) * f;
          this.y = 0.0;
          this.rastro.push([this.x, this.y]);
          this.terminou = true;
          this.terminou_antes = true;
          return;
        }
      }
      const ult = this.rastro[this.rastro.length - 1];
      if (Math.hypot(this.x - ult[0], this.y - ult[1]) > 0.05) this.rastro.push([this.x, this.y]);
      while (this.t + dt >= this.prox_marca) {
        this.marcas.push([this.x, this.y]);
        this.prox_marca += 0.1;
      }
    }

    desenhar(tela) {
      const W = tela.W, H = tela.H;
      const [tv, A, Hm] = this.previsto();
      let xmax = Math.max(A, 5.0);
      let ymax = Math.max(Hm, this.p.h0, 2.0);
      for (const [r] of this.anteriores) {
        xmax = Math.max(xmax, Math.max(...r.map(p => p[0])));
        ymax = Math.max(ymax, Math.max(...r.map(p => p[1])));
      }
      xmax *= 1.08;
      ymax *= 1.15;
      const esq = 62, base = 46;
      const esc = Math.min((W - esq - 24) / xmax, (H - base - 24) / ymax);
      const m = new Mapa(esc, esq, H - base);

      tela.limpar();
      tela.retangulo(0, H - base, W, base, conforme_tema(COR.superficie, COR.sup2));   // chão
      eixos_metros(tela, m, xmax, ymax);

      // torre de lançamento
      const h0 = this.p.h0;
      if (h0 > 0) {
        tela.retangulo(m.x(0) - 14, m.y(h0), 14, h0 * esc, COR.sup2, _estrutura(), 1);
      }

      // trajetórias anteriores
      this.anteriores.forEach(([r, rot], i) => {
        const pts = r.map(p => m.xy(p[0], p[1]));
        tela.polilinha(pts, rgba(COR.fraco, 0.55), 1.5);
        const [fx, fy] = pts[pts.length - 1];
        tela.texto(rot, fx, fy - 14 - 12 * (i % 2), COR.fraco, 11, "center", "bottom", { mono: true });
      });

      // previsões (sem ar)
      tela.linha(m.x(0), m.y(Hm), m.x(xmax), m.y(Hm), rgba(COR.ambar, 0.5), 1, [5, 5]);
      tela.texto(`H previsto = ${fmt(Hm, 1)} m`, m.x(xmax) - 4, m.y(Hm) - 6, COR.ambar, 11,
        "right", "bottom", { mono: true });
      const ax = m.x(A);
      tela.polilinha([[ax, m.y(0)], [ax - 6, m.y(0) + 10], [ax + 6, m.y(0) + 10]], null, 1,
        { fechar: true, preencher: COR.ambar });
      tela.texto(`A previsto = ${fmt(A, 1)} m`, ax, m.y(0) + 26, COR.ambar, 11, "center", "top", { mono: true });

      // canhão
      const th = py.radians(this.p.ang);
      const [cx, cy] = m.xy(0, h0);
      tela.salvar();
      tela.transladar(cx, cy);
      tela.rotacionar(-th);
      tela.retangulo(-6, -7, 40, 14, COR.sup2, COR.teal, 1.5, { raio: 3 });
      tela.restaurar();
      tela.circulo(cx, cy, 9, COR.linha, COR.teal, 1.5);

      // rastro e marcas a cada 0,1 s
      tela.polilinha(this.rastro.map(p => m.xy(p[0], p[1])), rgba(COR.teal, 0.5), 1.5);
      for (const p of this.marcas) {
        const [X, Y] = m.xy(p[0], p[1]);
        tela.circulo(X, Y, 2.5, COR.teal);
      }

      // projétil
      const [X, Y] = m.xy(this.x, this.y);
      tela.circulo(X, Y, 7, COR.texto, COR.teal, 2);

      if (this.p.vetores) {
        const ev = 70.0 / Math.max(this.p.v0, 1.0);
        tela.seta(X, Y, X + this.vx * ev, Y, COR.teal, 2, { rotulo: "vx" });
        tela.seta(X, Y, X, Y - this.vy * ev, COR.ambar, 2, { rotulo: "vy" });
        tela.seta(X, Y, X + this.vx * ev, Y - this.vy * ev, COR.texto, 2.2, { rotulo: "v" });
      }
    }

    medidas() {
      const [tv, A, Hm] = this.previsto();
      return [
        ["#Agora", ""],
        ["Posição x", fmt(this.x, 2, "m")],
        ["Altura y", fmt(this.y, 2, "m")],
        ["vx", fmt(this.vx, 2, "m/s")],
        ["vy", fmt(this.vy, 2, "m/s")],
        ["|v|", fmt(Math.hypot(this.vx, this.vy), 2, "m/s")],
        ["Altura máxima atingida", fmt(this.ymax_real, 2, "m")],
        ["#Previsto pela teoria (sem ar)", ""],
        ["Tempo de voo", fmt(tv, 2, "s")],
        ["Alcance A", fmt(A, 2, "m")],
        ["Altura máxima H", fmt(Hm, 2, "m")],
      ];
    }

    amostra() {
      return [this.y, this.vy];
    }
  }
  registrar_sim(Lancamento);


  // =====================================================================
  class Pendulo extends Simulacao {
    static id = "pendulo";

    reiniciar() {
      this.th = py.radians(this.p.ang0);
      this.w = 0.0;
      this.arrastando = false;
      this.T_medido = null;
      this.ultimo_cruz = null;
      this.rastro = [];
    }

    _acel(th, w) {
      return -(this.p.g / this.p.L) * Math.sin(th) - this.p.b * w;
    }

    passo(dt) {
      if (this.arrastando) return;
      const n = Math.max(1, Math.trunc(Math.ceil(dt / 0.004)));
      const h = dt / n;
      for (let i = 0; i < n; i++) {
        const th = this.th, w = this.w;
        const k1t = w, k1w = this._acel(th, w);
        const k2t = w + k1w * h / 2, k2w = this._acel(th + k1t * h / 2, w + k1w * h / 2);
        const k3t = w + k2w * h / 2, k3w = this._acel(th + k2t * h / 2, w + k2w * h / 2);
        const k4t = w + k3w * h, k4w = this._acel(th + k3t * h, w + k3w * h);
        this.th += h / 6 * (k1t + 2 * k2t + 2 * k3t + k4t);
        this.w += h / 6 * (k1w + 2 * k2w + 2 * k3w + k4w);
        // período: cruzamentos de θ = 0 subindo
        if (th < 0 && 0 <= this.th) {
          const tc = this.t + h * i + h * (-th) / (this.th - th);
          if (this.ultimo_cruz !== null) {
            this.T_medido = tc - this.ultimo_cruz;
          }
          this.ultimo_cruz = tc;
        }
      }
    }

    _geom(tela) {
      const L = this.p.L;
      const esc = tela.H * 0.78 / Math.max(L, 1.2);
      const px = tela.W / 2, py_ = tela.H * 0.1;
      return [esc, px, py_];
    }

    desenhar(tela) {
      fundo_padrao(tela);
      const W = tela.W, H = tela.H;
      const L = this.p.L, m = this.p.m, g = this.p.g;
      const [esc, px, py_] = this._geom(tela);
      this._ultima_geom = [esc, px, py_];
      const Lp = L * esc;
      const bx = px + Lp * Math.sin(this.th), by = py_ + Lp * Math.cos(this.th);

      // teto
      const estr = _estrutura();
      tela.retangulo(px - 60, py_ - 10, 120, 10, COR.sup2, estr, 1);
      for (let i = 0; i < 7; i++) {
        const x = px - 55 + i * 18;
        tela.linha(x, py_ - 10, x + 8, py_ - 18, estr, 1);
      }
      // vertical e amplitude
      tela.linha(px, py_, px, py_ + Lp + 20, estr, 1, [4, 4]);
      const a0 = py.radians(this.p.ang0);
      tela.arco(px, py_, Lp, Math.PI / 2 - a0, Math.PI / 2 + a0, rgba(COR.fraco, 0.6), 1);
      // ângulo
      if (Math.abs(this.th) > 0.02) {
        const r = Math.min(46, Lp * 0.4);
        const a_ini = Math.PI / 2, a_fim = Math.PI / 2 - this.th;
        tela.arco(px, py_, r, Math.min(a_ini, a_fim), Math.max(a_ini, a_fim), COR.ambar, 1.5);
        const am = Math.PI / 2 - this.th / 2;
        tela.texto("θ", px + (r + 10) * Math.cos(am), py_ + (r + 10) * Math.sin(am), COR.ambar, 13,
          "center", "middle", { negrito: true });
      }
      // fio e massa
      tela.linha(px, py_, bx, by, COR.texto, 1.5);
      tela.circulo(px, py_, 4, COR.texto);
      const rb = 8 + 5 * m ** (1 / 3);
      tela.circulo(bx, by, rb, !this.arrastando ? COR.teal : COR.ambar, COR.texto, 1.5);

      if (this.p.forcas) {
        const P = m * g;
        const T = m * (g * Math.cos(this.th) + L * this.w ** 2);
        const ef = Math.min(70.0, H * 0.14) / P;
        _seta(tela, bx, by, bx, by + P * ef, COR.vermelho, 2.2, undefined, "P");
        const ux = (px - bx) / Lp, uy = (py_ - by) / Lp;
        _seta(tela, bx, by, bx + ux * T * ef, by + uy * T * ef, COR.azul, 2.2, undefined, "T");
        // componente tangencial do peso (restauradora); o rótulo costuma cair sobre a massa
        const Pt = -P * Math.sin(this.th);
        const tx = Math.cos(this.th), ty = -Math.sin(this.th);  // tangente no sentido de θ crescente (tela)
        _seta(tela, bx, by, bx + tx * Pt * ef, by + ty * Pt * ef, COR.ambar, 2, undefined, "P·senθ");
      }

      // régua
      const um = L < 1.5 ? 0.5 : 1.0;
      tela.linha(W - 20 - um * esc, H - 24, W - 20, H - 24, COR.fraco, 2);
      tela.texto(`${fmt(um, 1)} m`, W - 20 - um * esc / 2, H - 30, COR.fraco, 11, "center", "bottom",
        { mono: true });
    }

    ponteiro(tipo, x, y) {
      if (this._ultima_geom === undefined) return;
      const [esc, px, py_] = this._ultima_geom;
      const Lp = this.p.L * esc;
      const bx = px + Lp * Math.sin(this.th), by = py_ + Lp * Math.cos(this.th);
      if (tipo === "baixo" && Math.hypot(x - bx, y - by) < 30) {
        this.arrastando = true;
        this.cursor = "grabbing";
      } else if (tipo === "move") {
        if (this.arrastando) {
          this.th = Math.atan2(x - px, Math.max(y - py_, -1e9));
          this.th = Math.max(-Math.PI * 0.95, Math.min(Math.PI * 0.95, this.th));
          this.w = 0.0;
        } else {
          this.cursor = Math.hypot(x - bx, y - by) < 30 ? "grab" : "default";
        }
      } else if (tipo === "cima" && this.arrastando) {
        this.arrastando = false;
        this.cursor = "grab";
        this.T_medido = null;
        this.ultimo_cruz = null;
        this.definir("ang0", py.round(Math.min(90, Math.max(2, Math.abs(py.degrees(this.th))))));
      }
    }

    medidas() {
      const L = this.p.L, m = this.p.m, g = this.p.g;
      const v = L * Math.abs(this.w);
      const Ec = 0.5 * m * v * v;
      const Ep = m * g * L * (1 - Math.cos(this.th));
      return [
        ["Ângulo θ", fmt(py.degrees(this.th), 1, "°")],
        ["Velocidade", fmt(v, 2, "m/s")],
        ["#Período", ""],
        ["T teórico 2π√(L/g)", fmt(2 * Math.PI * Math.sqrt(L / g), 3, "s")],
        ["T medido", this.T_medido ? fmt(this.T_medido, 3, "s") : "aguardando…"],
        ["#Energia", ""],
        ["Cinética Ec", fmt(Ec, 3, "J")],
        ["Potencial Ep", fmt(Ep, 3, "J")],
        ["Mecânica Em", fmt(Ec + Ep, 3, "J")],
      ];
    }

    amostra() {
      return [py.degrees(this.th)];
    }
  }
  registrar_sim(Pendulo);


  // =====================================================================
  class MassaMola extends Simulacao {
    static id = "massa_mola";

    reiniciar() {
      this.x = this.p.A;
      this.v = 0.0;
      this.arrastando = false;
      this.E_ref = 0.5 * this.p.k * this.x ** 2;
    }

    ao_mudar(nome) {
      if (nome === "k" || nome === "m") {
        this.E_ref = Math.max(this._energia(), 1e-9);
      }
    }

    _energia() {
      return 0.5 * this.p.m * this.v ** 2 + 0.5 * this.p.k * this.x ** 2;
    }

    passo(dt) {
      if (this.arrastando) return;
      const k = this.p.k, m = this.p.m, b = this.p.b;
      const n = Math.max(1, Math.trunc(Math.ceil(dt / 0.002)));
      const h = dt / n;
      for (let i = 0; i < n; i++) {
        // Verlet com velocidade (estável e conserva bem a energia)
        const a = (-k * this.x - b * this.v) / m;
        this.x += this.v * h + 0.5 * a * h * h;
        const a2 = (-k * this.x - b * this.v) / m;
        this.v += 0.5 * (a + a2) * h;
      }
    }

    _geom(tela) {
      const W = tela.W, H = tela.H;
      const esc = W * 0.3 / 0.5;
      const x_eq = W * 0.55;
      const y_chao = H * 0.45;
      return [esc, x_eq, y_chao];
    }

    desenhar(tela) {
      fundo_padrao(tela);
      const W = tela.W, H = tela.H;
      const [esc, x_eq, y_chao] = this._geom(tela);
      const k = this.p.k, m = this.p.m;
      const lado = 36 + 14 * m ** (1 / 3);
      this._g = [esc, x_eq, y_chao, lado];
      const parede = x_eq - 0.62 * esc;
      const bx = x_eq + this.x * esc;  // centro do bloco

      tela.retangulo(0, y_chao, W, 6, _piso());
      tela.retangulo(parede - 16, y_chao - 120, 16, 120, COR.sup2, _estrutura(), 1);
      tela.linha(x_eq, y_chao - lado - 26, x_eq, y_chao + 22, COR.fraco, 1, [4, 4]);
      tela.texto("x = 0", x_eq, y_chao + 26, COR.fraco, 11, "center", "top", { mono: true });
      const A = this.p.A;
      for (const s of [-1, 1]) {
        const xa = x_eq + s * A * esc;
        tela.linha(xa, y_chao + 2, xa, y_chao + 14, rgba(COR.fraco, 0.6), 1);
      }
      tela.mola(parede, y_chao - lado / 2, bx - lado / 2, y_chao - lado / 2,
        { espiras: 14, largura: 10 + k / 12, cor: COR.fraco, larg: 2 });
      const cor_bloco = this.arrastando ? COR.ambar : COR.teal;
      tela.retangulo(bx - lado / 2, y_chao - lado, lado, lado, rgba(cor_bloco, 0.25), cor_bloco, 2, { raio: 3 });
      tela.texto(`${fmt(m, 1)} kg`, bx, y_chao - lado / 2, COR.texto, 12, "center", "middle", { mono: true });

      if (this.p.forca) {
        const F = -k * this.x;
        const yF = y_chao - lado - 16;
        tela.seta(bx, yF, bx + F * 4, yF, COR.vermelho, 2.2, { rotulo: Math.abs(F) > 2 ? "F" : null });
        const yv = y_chao - lado - 36;
        tela.seta(bx, yv, bx + this.v * 60, yv, COR.azul, 2.2, { rotulo: Math.abs(this.v) > 0.15 ? "v" : null });
      }

      if (this.p.energia) {
        const Ec = 0.5 * m * this.v ** 2;
        const Ep = 0.5 * k * this.x ** 2;
        const ref = Math.max(this.E_ref, Ec + Ep, 1e-9);
        const x0 = 140, larg = W - 200;
        const y0 = H * 0.62;
        [["Cinética", Ec, COR.teal], ["Potencial", Ep, COR.ambar],
          ["Mecânica", Ec + Ep, COR.texto]].forEach(([nome, val, cor], i) => {
          const y = y0 + i * 34;
          tela.texto(nome, x0 - 12, y + 9, COR.texto, 13, "right", "middle");
          tela.retangulo(x0, y, larg, 18, COR.superficie, COR.linha, 1);
          tela.retangulo(x0, y, larg * Math.min(val / ref, 1.0), 18, cor);
          tela.texto(fmt(val, 3, "J"), x0 + larg + 8, y + 9, COR.fraco, 12, "left", "middle", { mono: true });
        });
      }
    }

    ponteiro(tipo, x, y) {
      if (this._g === undefined) return;
      const [esc, x_eq, y_chao, lado] = this._g;
      const bx = x_eq + this.x * esc;
      const dentro = Math.abs(x - bx) < lado / 2 + 8 && y_chao - lado - 8 < y && y < y_chao + 8;
      if (tipo === "baixo" && dentro) {
        this.arrastando = true;
        this.cursor = "grabbing";
        this._dx = x - bx;
      } else if (tipo === "move") {
        if (this.arrastando) {
          this.x = Math.max(-0.55, Math.min(0.55, (x - this._dx - x_eq) / esc));
          this.v = 0.0;
        } else {
          this.cursor = dentro ? "grab" : "default";
        }
      } else if (tipo === "cima" && this.arrastando) {
        this.arrastando = false;
        this.cursor = "grab";
        this.E_ref = Math.max(this._energia(), 1e-9);
      }
    }

    medidas() {
      const k = this.p.k, m = this.p.m;
      const Ec = 0.5 * m * this.v ** 2;
      const Ep = 0.5 * k * this.x ** 2;
      const T = 2 * Math.PI * Math.sqrt(m / k);
      return [
        ["Posição x", fmt(this.x, 3, "m")],
        ["Velocidade v", fmt(this.v, 3, "m/s")],
        ["Aceleração a", fmt((-k * this.x - this.p.b * this.v) / m, 2, "m/s²")],
        ["Força da mola F = −kx", fmt(-k * this.x, 2, "N")],
        ["#MHS", ""],
        ["Período T = 2π√(m/k)", fmt(T, 3, "s")],
        ["Frequência f", fmt(1 / T, 3, "Hz")],
        ["#Energia", ""],
        ["Cinética", fmt(Ec, 3, "J")],
        ["Potencial elástica", fmt(Ep, 3, "J")],
        ["Mecânica", fmt(Ec + Ep, 3, "J")],
      ];
    }

    amostra() {
      return [this.x, this.v];
    }
  }
  registrar_sim(MassaMola);


  // =====================================================================
  class PlanoInclinado extends Simulacao {
    static id = "plano_inclinado";

    G = 9.8;
    LR = 6.0;      // comprimento da rampa (m)
    LADO = 0.8;    // lado do bloco (m)

    reiniciar() {
      this.s = 0.3;
      this.v = 0.0;
      this.movendo = false;
      this._forcas();
    }

    _forcas() {
      const th = py.radians(this.p.ang);
      const m = this.p.m;
      this.P = m * this.G;
      this.Px = this.P * Math.sin(th);
      this.N = this.P * Math.cos(th);
      this.fe_max = this.p.mue * this.N;
      if (this.movendo) {
        this.fat = this.p.muc * this.N;
      } else if (this.Px > this.fe_max + 1e-12 && this.Px > this.p.muc * this.N) {
        this.movendo = true;
        this.fat = this.p.muc * this.N;
      } else {
        this.fat = this.Px;
      }
      this.a = (this.Px - this.fat) / m;
    }

    passo(dt) {
      if (this.terminou) return;
      this._forcas();
      if (!this.movendo) return;
      this.v += this.a * dt;
      if (this.v <= 0) {
        this.v = 0.0;
        this.movendo = false;
        this._forcas();
        return;
      }
      this.s += this.v * dt;
      const fim = this.LR - this.LADO * 0.6;
      if (this.s >= fim) {
        this.s = fim;
        this.terminou = true;
      }
    }

    desenhar(tela) {
      fundo_padrao(tela);
      const W = tela.W, H = tela.H;
      const th = py.radians(this.p.ang);
      const c = Math.cos(th), s_ = Math.sin(th);
      let Lpx = W * 0.8 / c;
      if (s_ > 1e-6) {
        Lpx = Math.min(Lpx, H * 0.62 / s_);
      }
      const esc = Lpx / this.LR;
      const Ax = (W - Lpx * c) / 2;
      const Cy = H * 0.86;
      const Ay = Cy - Lpx * s_;
      const Cx = Ax + Lpx * c;
      const estr = _estrutura();
      tela.polilinha([[Ax, Ay], [Ax, Cy], [Cx, Cy]], estr, 1.5,
        { fechar: true, preencher: conforme_tema(COR.superficie, COR.sup2) });
      tela.linha(Ax, Ay, Cx, Cy, COR.fraco, 2);
      tela.linha(0, Cy, W, Cy, estr, 1);
      if (th > 0.01) {
        tela.arco(Cx, Cy, 50, Math.PI, Math.PI + th, COR.ambar, 1.5);
        tela.texto(`θ = ${py.fixo(this.p.ang, 0)}°`, Cx - 62, Cy - 10, COR.ambar, 13, "right", "bottom", { mono: true });
      }

      // bloco
      const ux = c, uy = s_;
      const nx = s_, ny = -c;                    // normal para fora da rampa (tela)
      const lado = this.LADO * esc;
      const sx = Ax + ux * this.s * esc, sy = Ay + uy * this.s * esc;
      const gx = sx + nx * lado / 2, gy = sy + ny * lado / 2;  // centro do bloco
      tela.salvar();
      tela.transladar(sx, sy);
      tela.rotacionar(th);
      let cor = this.movendo ? COR.teal : COR.azul;
      tela.retangulo(-lado / 2, -lado, lado, lado, rgba(cor, 0.25), cor, 2, { raio: 2 });
      tela.restaurar();

      // forças
      const ef = Math.min(110.0, H * 0.22) / this.P;
      const val = this.p.valores;
      _seta(tela, gx, gy, gx, gy + this.P * ef, COR.vermelho, 2.4, undefined,
        val ? `P = ${fmt(this.P, 1)} N` : "P");
      _seta(tela, gx, gy, gx + nx * this.N * ef, gy + ny * this.N * ef, COR.azul, 2.4, undefined,
        val ? `N = ${fmt(this.N, 1)} N` : "N");
      if (this.fat > 1e-6) {
        const bx = sx, by = sy;
        _seta(tela, bx, by, bx - ux * this.fat * ef, by - uy * this.fat * ef, COR.ambar, 2.4, undefined,
          val ? `Fat = ${fmt(this.fat, 1)} N` : "Fat");
      }
      if (this.p.comp) {
        const px_ = gx + ux * this.Px * ef, py_ = gy + uy * this.Px * ef;
        tela.seta(gx, gy, px_, py_, rgba(COR.vermelho, 0.75), 1.6, 7);
        tela.seta(gx, gy, gx - nx * this.N * ef, gy - ny * this.N * ef, rgba(COR.vermelho, 0.75), 1.6, 7);
        const tracejado = rgba(COR.vermelho, conforme_tema(0.4, 0.55));
        tela.linha(px_, py_, gx, gy + this.P * ef, tracejado, 1, [4, 4]);
        tela.linha(gx - nx * this.N * ef, gy - ny * this.N * ef, gx, gy + this.P * ef, tracejado, 1, [4, 4]);
        _texto_halo(tela, "Px", px_ + 6, py_, COR.vermelho, 12, "left", "middle");
      }

      // estado
      let txt;
      if (this.terminou) {
        txt = "Chegou à base da rampa"; cor = COR.teal;
      } else if (this.movendo) {
        txt = "Deslizando (atrito cinético)"; cor = COR.teal;
      } else {
        txt = "Em repouso (atrito estático segura o bloco)"; cor = COR.azul;
      }
      tela.texto(txt, 16, 24, cor, 14, { negrito: true });
    }

    medidas() {
      const crit = py.degrees(Math.atan(this.p.mue));
      return [
        ["Peso P = m·g", fmt(this.P, 2, "N")],
        ["Px = P·sen θ", fmt(this.Px, 2, "N")],
        ["Py = P·cos θ", fmt(this.N, 2, "N")],
        ["Normal N", fmt(this.N, 2, "N")],
        ["Atrito estático máximo μe·N", fmt(this.fe_max, 2, "N")],
        ["Atrito atual", fmt(this.fat, 2, "N")],
        ["Resultante", fmt(this.Px - this.fat, 2, "N")],
        ["#Movimento", ""],
        ["Aceleração", fmt(this.a, 2, "m/s²")],
        ["Velocidade", fmt(this.v, 2, "m/s")],
        ["Posição na rampa", fmt(this.s, 2, "m")],
        ["Ângulo crítico arctg μe", fmt(crit, 1, "°")],
      ];
    }

    amostra() {
      return [this.v, this.s];
    }
  }
  registrar_sim(PlanoInclinado);


  // =====================================================================
  class Colisoes extends Simulacao {
    static id = "colisoes";

    LIM = 10.0;

    _larg(m) {
      return 1.3 * m ** (1 / 3);
    }

    reiniciar() {
      this.x1 = -5.0; this.x2 = 3.0;
      this.v1 = this.p.v1; this.v2 = this.p.v2;
      this.colidiu = false;
      const m1 = this.p.m1, m2 = this.p.m2;
      this.Ec0 = 0.5 * m1 * this.v1 ** 2 + 0.5 * m2 * this.v2 ** 2;
      this.p0 = m1 * this.v1 + m2 * this.v2;
    }

    passo(dt) {
      const m1 = this.p.m1, m2 = this.p.m2, e = this.p.e;
      this.x1 += this.v1 * dt;
      this.x2 += this.v2 * dt;
      const dist = (this._larg(m1) + this._larg(m2)) / 2;
      if (this.x2 - this.x1 <= dist && this.v1 > this.v2) {
        const u1 = this.v1, u2 = this.v2;
        const pt = m1 * u1 + m2 * u2;
        this.v1 = (pt - m2 * e * (u1 - u2)) / (m1 + m2);
        this.v2 = (pt + m1 * e * (u1 - u2)) / (m1 + m2);
        const meio = (this.x1 + this.x2) / 2;
        this.x1 = meio - dist / 2; this.x2 = meio + dist / 2;
        this.colidiu = true;
      }
      const fora = x => Math.abs(x) > this.LIM + 1.5;
      if ((fora(this.x1) && fora(this.x2)) || this.t > 15) {
        this.terminou = true;
      }
    }

    desenhar(tela) {
      fundo_padrao(tela);
      const W = tela.W, H = tela.H;
      const esc = (W - 40) / (2 * this.LIM);
      const m = new Mapa(esc, W / 2, H * 0.4);
      const y = m.oy;
      tela.retangulo(m.x(-this.LIM), y, 2 * this.LIM * esc, 6, _piso());
      const estr = _estrutura();
      for (let xm = -10; xm < 11; xm += 2) {
        tela.linha(m.x(xm), y + 6, m.x(xm), y + 12, estr, 1);
        tela.texto(String(xm), m.x(xm), y + 14, COR.fraco, 10, "center", "top", { mono: true });
      }
      for (const [xc, v, mass, cor, nome] of [[this.x1, this.v1, this.p.m1, COR.teal, "1"],
        [this.x2, this.v2, this.p.m2, COR.ambar, "2"]]) {
        const w = this._larg(mass) * esc;
        const h = 22 + 10 * mass ** (1 / 3);
        const X = m.x(xc);
        tela.retangulo(X - w / 2, y - h, w, h, rgba(cor, 0.25), cor, 2, { raio: 3 });
        tela.circulo(X - w * 0.28, y - 1, 4, COR.fraco);
        tela.circulo(X + w * 0.28, y - 1, 4, COR.fraco);
        tela.texto(`${fmt(mass, 1)} kg`, X, y - h / 2, COR.texto, 11, "center", "middle", { mono: true });
        if (Math.abs(v) > 0.05) {
          tela.seta(X, y - h - 14, X + v * 9, y - h - 14, cor, 2.2);
        }
        tela.texto(`v${nome} = ${fmt(v, 2)} m/s`, X, y - h - 26, cor, 12, "center", "bottom", { mono: true });
      }

      if (this.p.barras) {
        const m1 = this.p.m1, m2 = this.p.m2;
        const p1 = m1 * this.v1, p2 = m2 * this.v2;
        const E1 = 0.5 * m1 * this.v1 ** 2, E2 = 0.5 * m2 * this.v2 ** 2;
        const topo = H * 0.56;
        const cx = W * 0.27;
        const escp = (W * 0.2) / Math.max(Math.abs(p1), Math.abs(p2), Math.abs(this.p0), 1e-6,
          Math.abs(m1 * this.p.v1), Math.abs(m2 * this.p.v2));
        tela.texto("Quantidade de movimento p (kg·m/s)", cx, topo, COR.fraco, 12, "center", "top");
        tela.linha(cx, topo + 20, cx, topo + 120, _estrutura(), 1);
        [["p1", p1, COR.teal], ["p2", p2, COR.ambar],
          ["total", p1 + p2, COR.texto]].forEach(([rot, val, cor], i) => {
          const yy = topo + 26 + i * 32;
          const [x0, x1] = [cx, cx + val * escp].sort((a, b) => a - b);
          tela.retangulo(x0, yy, x1 - x0, 20, cor);
          tela.texto(`${rot}: ${fmt(val, 1)}`, Math.max(cx, cx + val * escp) + 6, yy + 10, COR.texto, 11,
            "left", "middle", { mono: true });
        });
        const cx2 = W * 0.56;
        const escE = (W * 0.24) / Math.max(this.Ec0, E1 + E2, 1e-6);
        tela.texto("Energia cinética (J)", cx2 + W * 0.12, topo, COR.fraco, 12, "center", "top");
        [["Ec1", E1, COR.teal], ["Ec2", E2, COR.ambar],
          ["total", E1 + E2, COR.texto],
          ["inicial", this.Ec0, COR.fraco]].forEach(([rot, val, cor], i) => {
          const yy = topo + 26 + i * 26;
          tela.retangulo(cx2, yy, val * escE, 18, cor);
          tela.texto(`${rot}: ${fmt(val, 1)}`, cx2 + val * escE + 6, yy + 9, COR.texto, 11,
            "left", "middle", { mono: true });
        });
      }
    }

    medidas() {
      const m1 = this.p.m1, m2 = this.p.m2;
      const Ec = 0.5 * m1 * this.v1 ** 2 + 0.5 * m2 * this.v2 ** 2;
      const e = this.p.e;
      const tipo = e >= 0.999 ? "elástica" : (e <= 0.001 ? "perfeitamente inelástica" : "parcialmente elástica");
      const perdida = this.Ec0 > 1e-9 ? (this.Ec0 - Ec) / this.Ec0 * 100 : 0.0;
      return [
        ["Tipo de colisão", tipo],
        ["Já colidiram?", this.colidiu ? "sim" : "ainda não"],
        ["#Momento (kg·m/s)", ""],
        ["p1 = m1·v1", fmt(m1 * this.v1, 2)],
        ["p2 = m2·v2", fmt(m2 * this.v2, 2)],
        ["p total", fmt(m1 * this.v1 + m2 * this.v2, 2)],
        ["#Energia cinética", ""],
        ["Inicial", fmt(this.Ec0, 2, "J")],
        ["Atual", fmt(Ec, 2, "J")],
        ["Dissipada", fmt(perdida, 1, "%")],
      ];
    }

    amostra() {
      return [this.v1, this.v2, this.p.m1 * this.v1 + this.p.m2 * this.v2];
    }
  }
  registrar_sim(Colisoes);


  // o que outros módulos podem usar (como "from sims.mecanica import eixos_metros" no Python)
  MODULOS.mecanica = { eixos_metros, _estrutura, _piso, _texto_halo, _seta };
})();
