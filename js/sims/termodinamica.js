// Termodinâmica: gás ideal com partículas, transformações gasosas (1ª lei) e condução de calor.
// Tradução linha a linha de sims/termodinamica.py (mesmos nomes, mesma ordem). Os textos, os
// controles e o gráfico de cada simulação vêm de js/dados.js (gerado a partir do Python).
(function () {
  "use strict";

  const R_GAS = 8.314;  // J/(mol·K)

  /** f = 0 (frio, azul) … 1 (quente, vermelho).
   *
   *  O meio da escala é quase branco no tema escuro; no claro ele sumiria no fundo branco,
   *  então vira um cinza médio (contraste ≈ 3:1 com o branco). */
  function cor_temperatura(f) {
    f = Math.min(1.0, Math.max(0.0, f));
    const meio = conforme_tema("#E7E9EC", "#878E9A");
    if (f < 0.5) {
      return misturar("#3B6FD8", meio, f * 2);
    }
    return misturar(meio, "#E0533F", (f - 0.5) * 2);
  }

  /** f"{x:.{casas}e}" do Python (ex.: 1.11e-04: expoente com sinal e pelo menos 2 dígitos).
   *  (Só é usado com as difusividades de MATERIAIS_TERM, que não caem em empate de arredondamento.) */
  function _fmt_e(x, casas) {
    const s = x.toExponential(casas);           // "1.11e-4"
    const i = s.indexOf("e");
    const exp = Number(s.slice(i + 1));
    const dig = String(Math.abs(exp)).padStart(2, "0");
    return s.slice(0, i) + "e" + (exp < 0 ? "-" : "+") + dig;
  }


  // =====================================================================
  class GasIdeal extends Simulacao {
    static id = "gas_ideal";

    RP = 0.014;        // raio das partículas
    LY = 1.0;          // altura da caixa
    KT300 = 1.0;       // kT a 300 K (unidades da simulação, massa = 1)

    kT_alvo() {
      return this.KT300 * this.p.T / 300.0;
    }

    reiniciar() {
      const rnd = py.Random(7);
      const N = py.int(this.p.N);
      this.Lx = this.p.V;
      const kT = this.kT_alvo();
      this.ps = [];
      for (let i = 0; i < N; i++) {
        const x = rnd.uniform(this.RP, this.Lx - this.RP);
        const y = rnd.uniform(this.RP, this.LY - this.RP);
        const v = Math.sqrt(2 * kT) * Math.sqrt(-Math.log(1 - rnd.random()));  // Maxwell 2D
        const a = rnd.uniform(0, 2 * Math.PI);
        this.ps.push([x, y, v * Math.cos(a), v * Math.sin(a)]);
      }
      this.vp = 0.0;
      this.P_med = this.P_prev();
    }

    kT_medido() {
      if (!this.ps.length) {
        return 0.0;
      }
      return py.sum(this.ps.map(p => p[2] * p[2] + p[3] * p[3])) / (2 * this.ps.length);
    }

    P_prev() {
      return this.ps.length * this.kT_medido() / (this.Lx * this.LY);
    }

    passo(dt) {
      if (dt <= 0) {
        return;
      }
      const n = Math.max(1, py.int(Math.ceil(dt / 0.006)));
      const h = dt / n;
      let impulso = 0.0;
      const R = this.RP;
      for (let it = 0; it < n; it++) {
        // pistão anda até o volume pedido
        const alvo = this.p.V;
        this.vp = Math.max(-0.3, Math.min(0.3, (alvo - this.Lx) / h));
        if (Math.abs(alvo - this.Lx) < 1e-4) {
          this.vp = 0.0;
        }
        this.Lx += this.vp * h;
        const Lx = this.Lx, Ly = this.LY;
        for (const p of this.ps) {
          p[0] += p[2] * h;
          p[1] += p[3] * h;
          if (p[0] < R) {
            p[0] = R;
            if (p[2] < 0) {
              impulso += -2 * p[2];
              p[2] = -p[2];
            }
          } else if (p[0] > Lx - R) {
            p[0] = Lx - R;
            if (p[2] > this.vp) {
              impulso += 2 * (p[2] - this.vp);
              p[2] = 2 * this.vp - p[2];
            }
          }
          if (p[1] < R) {
            p[1] = R;
            if (p[3] < 0) {
              impulso += -2 * p[3];
              p[3] = -p[3];
            }
          } else if (p[1] > Ly - R) {
            p[1] = Ly - R;
            if (p[3] > 0) {
              impulso += 2 * p[3];
              p[3] = -p[3];
            }
          }
        }
        if (this.p.colisoes) {
          this._colisoes();
        }
      }
      // termostato
      if (this.p.termo) {
        const kT = this.kT_medido();
        if (kT > 0) {
          const fator = Math.sqrt(1 + (this.kT_alvo() / kT - 1) * Math.min(1.0, dt / 0.3));
          for (const p of this.ps) {
            p[2] *= fator;
            p[3] *= fator;
          }
        }
      }
      const P_inst = impulso / (dt * 2 * (this.Lx + this.LY));
      this.P_med += (P_inst - this.P_med) * Math.min(1.0, dt / 2.0);
    }

    _colisoes() {
      const cel = 2.2 * this.RP;
      const grade = new Map();   // chave "cx,cy" (o Map guarda a ordem de inserção, como o dict)
      this.ps.forEach((p, i) => {
        const chave = `${py.int(p[0] / cel)},${py.int(p[1] / cel)}`;
        if (!grade.has(chave)) grade.set(chave, []);
        grade.get(chave).push(i);
      });
      const d2min = (2 * this.RP) ** 2;
      const ps = this.ps;
      for (const [chave, lista] of grade) {
        const [cx, cy] = chave.split(",").map(Number);
        for (const [dx, dy] of [[0, 0], [1, 0], [0, 1], [1, 1], [1, -1]]) {
          const outra = grade.get(`${cx + dx},${cy + dy}`);
          if (!outra || !outra.length) {
            continue;
          }
          for (const i of lista) {
            const a = ps[i];
            for (const j of outra) {
              if (dx === 0 && dy === 0 && j <= i) {
                continue;
              }
              const b = ps[j];
              const rx = b[0] - a[0], ry = b[1] - a[1];
              const d2 = rx * rx + ry * ry;
              if (d2 >= d2min || d2 === 0) {
                continue;
              }
              const vx = b[2] - a[2], vy = b[3] - a[3];
              const aprox = vx * rx + vy * ry;
              if (aprox >= 0) {
                continue;
              }
              const f = aprox / d2;
              a[2] += f * rx;
              a[3] += f * ry;
              b[2] -= f * rx;
              b[3] -= f * ry;
            }
          }
        }
      }
    }

    desenhar(tela) {
      fundo_padrao(tela);
      const W = tela.W, H = tela.H;
      const histo = this.p.histo;
      const area_w = W * (histo ? 0.6 : 0.9);
      const esc = Math.min((area_w - 40) / 1.5, (H - 70) / this.LY);
      const x0 = 24, y0 = (H - this.LY * esc) / 2 + 10;
      // caixa
      tela.retangulo(x0, y0, this.Lx * esc, this.LY * esc, rgba(COR.superficie, 0.6));
      const cor_par = this.p.termo ? COR.ambar : COR.fraco;
      tela.polilinha([[x0 + this.Lx * esc, y0], [x0, y0], [x0, y0 + this.LY * esc],
        [x0 + this.Lx * esc, y0 + this.LY * esc]], cor_par, 3);
      const xp = x0 + this.Lx * esc;
      tela.retangulo(xp, y0 - 6, 10, this.LY * esc + 12, COR.sup2, COR.texto, 1.5);
      tela.linha(xp + 10, y0 + this.LY * esc / 2, Math.min(W, xp + 60), y0 + this.LY * esc / 2, COR.texto, 4);
      tela.texto("pistão", xp + 14, y0 - 10, COR.fraco, 11, "left", "bottom", { mono: true });
      // partículas, agrupadas por faixa de velocidade (menos chamadas ao canvas)
      const kT = Math.max(this.kT_alvo(), 1e-9);
      const vref = Math.sqrt(2 * kT);
      const faixas = [];
      for (let i = 0; i < 6; i++) faixas.push([]);
      for (const p of this.ps) {
        const v = Math.hypot(p[2], p[3]);
        faixas[Math.min(5, py.int(v / vref * 2.2))].push(p);
      }
      const c = tela.ctx;
      const r = Math.max(2.5, this.RP * esc);
      faixas.forEach((grupo, k) => {
        if (!grupo.length) {
          return;
        }
        c.beginPath();
        for (const p of grupo) {
          const X = x0 + p[0] * esc, Y = y0 + (this.LY - p[1]) * esc;
          c.moveTo(X + r, Y);
          c.arc(X, Y, r, 0, 2 * Math.PI);
        }
        c.fillStyle = cor_temperatura(k / 5);
        c.fill();
      });
      tela.texto("cor = velocidade (azul lenta · vermelha rápida)", x0, H - 14, COR.fraco, 11, { mono: true });
      if (histo) {
        this._histograma(tela, area_w + 10, y0, W - area_w - 30, this.LY * esc);
      }
    }

    _histograma(tela, x, y, w, h) {
      if (w < 80) {
        return;
      }
      const kT_vis = Math.max(this.kT_medido(), 1e-9);
      const vmax = 4.5;  // faixa fixa: o histograma se alarga visivelmente quando T sobe
      const nb = 14;
      const dv = vmax / nb;
      const cont = [];
      for (let i = 0; i < nb; i++) cont.push(0);
      for (const p of this.ps) {
        const k = py.int(Math.hypot(p[2], p[3]) / dv);
        if (k < nb) {
          cont[k] += 1;
        }
      }
      const N = Math.max(this.ps.length, 1);
      // curva de Maxwell-Boltzmann 2D: f(v) = (v/kT) exp(-v²/2kT)
      const curva = [];
      for (let i = 0; i < 81; i++) {
        const v = vmax * i / 80;
        curva.push([v, N * dv * v / kT_vis * Math.exp(-v * v / (2 * kT_vis))]);
      }
      const ymax = Math.max(Math.max(...cont), Math.max(...curva.map(e => e[1])), 1) * 1.15;
      tela.retangulo(x, y, w, h, COR.superficie, COR.linha, 1);
      tela.texto("Velocidades das partículas", x + w / 2, y - 8, COR.texto, 12, "center", "bottom");
      const bw = w / nb;
      cont.forEach((n, k) => {
        const bh = n / ymax * (h - 20);
        tela.retangulo(x + k * bw + 1, y + h - bh, bw - 2, bh, rgba(COR.teal, 0.55));
      });
      tela.polilinha(curva.map(([v, cy]) => [x + v / vmax * w, y + h - cy / ymax * (h - 20)]), COR.ambar, 2);
      tela.texto("v →", x + w - 4, y + h + 14, COR.fraco, 11, "right", "middle", { mono: true });
      tela.texto("Maxwell-Boltzmann", x + w - 6, y + 14, COR.ambar, 11, "right", "middle", { mono: true });
    }

    medidas() {
      const kT = this.kT_medido();
      const T = kT / this.KT300 * 300;
      const V = this.Lx * this.LY;
      const N = this.ps.length;
      const Pp = this.P_prev();
      return [
        ["Partículas N", String(N)],
        ["Temperatura medida", fmt(T, 0, "K")],
        ["Volume V", fmt(V, 3, "u.a.")],
        ["#Pressão", ""],
        ["Medida (choques nas paredes)", fmt(this.P_med, 1, "u.a.")],
        ["Prevista P = NkT/V", fmt(Pp, 1, "u.a.")],
        ["Razão medida / prevista", fmt(Pp ? this.P_med / Pp : 0, 3)],
        ["#Agitação", ""],
        ["Velocidade quadrática média", fmt(Math.sqrt(2 * kT), 2, "u.a.")],
      ];
    }

    amostra() {
      return [this.P_med, this.P_prev()];
    }
  }
  registrar_sim(GasIdeal);


  // =====================================================================
  class Transformacoes extends Simulacao {
    static id = "transformacoes";

    N_MOL = 1.0;
    P0 = 100.0;     // kPa
    T0 = 300.0;     // K
    GAMA = 5 / 3;
    DURACAO = 4.0;  // s

    V0() {
      return this.N_MOL * R_GAS * this.T0 / this.P0;   // kPa·L = J → L
    }

    /** [P kPa, V L, T K, trabalho J, calor J, ΔU J] na fração s do processo. */
    estado(s) {
      const nR = this.N_MOL * R_GAS;
      const V0 = this.V0(), P0 = this.P0, T0 = this.T0;
      const proc = this.p.proc;
      let P, V, T, W;
      if (proc === "isoc") {
        V = V0;
        T = T0 + s * (this.p.Tf - T0);
        P = nR * T / V;
        W = 0.0;
      } else {
        V = V0 + s * (this.p.Vf - V0);
        if (proc === "isot") {
          T = T0;
          P = nR * T / V;
          W = nR * T0 * Math.log(V / V0);
        } else if (proc === "isob") {
          P = P0;
          T = P * V / nR;
          W = P0 * (V - V0);
        } else {
          P = P0 * (V0 / V) ** this.GAMA;
          T = P * V / nR;
          W = (P0 * V0 - P * V) / (this.GAMA - 1);
        }
      }
      const dU = 1.5 * nR * (T - T0);
      return [P, V, T, W, W + dU, dU];
    }

    reiniciar() {
      this.s = 0.0;
      const rnd = py.Random(3);
      this.bolinhas = [];
      for (let i = 0; i < 36; i++) {
        this.bolinhas.push([rnd.random(), rnd.random(), rnd.uniform(-1, 1), rnd.uniform(-1, 1)]);
      }
      this.caminho = [];
      for (let k = 0; k < 101; k++) this.caminho.push(this.estado(k / 100));
    }

    passo(dt) {
      this.s = Math.min(1.0, this.s + dt / this.DURACAO);
      const [P, V, T] = this.estado(this.s);
      const vel = 0.6 * Math.sqrt(T / 300);
      for (const b of this.bolinhas) {
        b[0] += b[2] * vel * dt;
        b[1] += b[3] * vel * dt;
        for (const k of [0, 1]) {
          if (b[k] < 0) {
            [b[k], b[k + 2]] = [-b[k], Math.abs(b[k + 2])];
          } else if (b[k] > 1) {
            [b[k], b[k + 2]] = [2 - b[k], -Math.abs(b[k + 2])];
          }
        }
      }
      if (this.s >= 1.0) {
        this.terminou = true;
      }
    }

    desenhar(tela) {
      fundo_padrao(tela);
      const W = tela.W, H = tela.H;
      const [P, V, T, Wt, Q, dU] = this.estado(this.s);
      const [, , , Wa, Qa] = this.estado(Math.max(0.0, this.s - 0.02));
      const dQ = Q - Qa, dW = Wt - Wa;

      // ---- cilindro (esquerda)
      const cw = Math.min(W * 0.26, 220);
      const cx0 = W * 0.04 + 10;
      const base_y = H - 60;
      const alt_max = H - 140;
      const alt = alt_max * V / 55.0;
      const topo = base_y - alt;
      const adiab = this.p.proc === "adia";
      if (adiab) {
        tela.retangulo(cx0 - 10, 40, cw + 20, base_y - 30, rgba(COR.fraco, 0.15));
        tela.texto("isolado termicamente", cx0 + cw / 2, 34, COR.fraco, 11, "center", "bottom", { mono: true });
      }
      const cor_gas = cor_temperatura((T - 100) / 500);
      tela.retangulo(cx0, topo, cw, alt, rgba(cor_gas, 0.18));
      tela.polilinha([[cx0, 50], [cx0, base_y], [cx0 + cw, base_y], [cx0 + cw, 50]], COR.texto, 2.5);
      tela.retangulo(cx0 + 2, topo - 12, cw - 4, 12, COR.sup2, COR.texto, 1.5);
      tela.linha(cx0 + cw / 2, topo - 12, cx0 + cw / 2, topo - 40, COR.texto, 4);
      const c = tela.ctx;
      c.beginPath();
      for (const b of this.bolinhas) {
        const X = cx0 + 6 + b[0] * (cw - 12), Y = topo + 6 + b[1] * Math.max(alt - 12, 1);
        c.moveTo(X + 3.5, Y);
        c.arc(X, Y, 3.5, 0, 2 * Math.PI);
      }
      c.fillStyle = cor_gas;
      c.fill();
      if (Math.abs(dQ) > 1e-6 && !this.terminou) {
        const corq = dQ > 0 ? COR.vermelho : COR.azul;
        for (let k = 0; k < 3; k++) {
          const xa = cx0 + cw * (0.25 + 0.25 * k);
          if (dQ > 0) {
            tela.seta(xa, base_y + 40, xa, base_y + 8, corq, 3);
          } else {
            tela.seta(xa, base_y + 8, xa, base_y + 40, corq, 3);
          }
        }
        tela.texto(dQ > 0 ? "Q > 0 (recebe calor)" : "Q < 0 (cede calor)", cx0 + cw / 2, base_y + 48,
          corq, 11, "center", "top", { mono: true });
      }
      if (Math.abs(dW) > 1e-6 && !this.terminou) {
        const corw = COR.ambar;
        const xw = cx0 + cw + 18;
        if (dW > 0) {
          tela.seta(xw, topo + 10, xw, topo - 30, corw, 3);
        } else {
          tela.seta(xw, topo - 30, xw, topo + 10, corw, 3);
        }
        tela.texto(dW > 0 ? "τ > 0" : "τ < 0", xw + 8, topo - 10, corw, 12, "left", "middle", { mono: true });
      }
      tela.texto(`T = ${fmt(T, 0)} K`, cx0 + cw / 2, topo + 18, COR.texto, 13, "center", "middle",
        { mono: true, negrito: true, fundo: rgba(COR.fundo, 0.6) });

      // ---- diagrama P×V (direita)
      const gx0 = cx0 + cw + 125;
      const gx1 = W - 20;
      const gy0 = 30, gy1 = H - 50;
      if (gx1 - gx0 < 120) {
        return;
      }
      const Pmax = Math.max(Math.max(...this.caminho.map(e => e[0])), 150.0) * 1.15;
      const Vmax = 55.0;
      const X = v => gx0 + v / Vmax * (gx1 - gx0);
      const Y = p => gy1 - p / Pmax * (gy1 - gy0);
      tela.retangulo(gx0, gy0, gx1 - gx0, gy1 - gy0, rgba(COR.superficie, 0.7), COR.linha, 1);
      const pp = passo_bonito(Pmax, 5);
      let v = 0.0;
      while (v <= Pmax) {
        tela.linha(gx0, Y(v), gx1, Y(v), COR.linha, 1);
        tela.texto(fmt(v, casas_para(pp)), gx0 - 6, Y(v), COR.fraco, 11, "right", "middle", { mono: true });
        v += pp;
      }
      for (let v = 0; v < 56; v += 10) {
        tela.linha(X(v), gy0, X(v), gy1, COR.linha, 1);
        tela.texto(String(v), X(v), gy1 + 6, COR.fraco, 11, "center", "top", { mono: true });
      }
      tela.texto("V (L)", gx1, gy1 + 22, COR.fraco, 11, "right", "top", { mono: true });
      tela.texto("P (kPa)", gx0 + 4, gy0 + 4, COR.fraco, 11, "left", "top", { mono: true });
      const nR = this.N_MOL * R_GAS;
      if (this.p.isotermas) {
        for (const Tiso of [150, 300, 450, 600]) {
          const pts = [];
          for (let k = 0; k < 101; k++) {
            const vv = 5 + k * 0.5;
            if (nR * Tiso / vv <= Pmax) pts.push([X(vv), Y(nR * Tiso / vv)]);
          }
          tela.polilinha(pts, rgba(cor_temperatura((Tiso - 100) / 500), conforme_tema(0.35, 0.7)), 1.2);
          if (pts.length) {
            // no claro a isoterma (mais forte) cortaria os dígitos: o rótulo ganha um fundo
            const ult = pts[pts.length - 1];
            tela.texto(`${Tiso} K`, ult[0] - 2, ult[1] - 6,
              conforme_tema(rgba(COR.fraco, 0.9), COR.fraco), 10,
              "right", "bottom", { mono: true,
                fundo: conforme_tema(null, rgba(COR.superficie, 0.85)) });
          }
        }
      }
      // área = trabalho
      const k = py.int(this.s * 100);
      const trecho = this.caminho.slice(0, k + 1).map(e => [X(e[1]), Y(e[0])]).concat([[X(V), Y(P)]]);
      if (trecho.length > 1 && Math.abs(V - this.V0()) > 1e-6) {
        const area = trecho.concat([[X(V), Y(0)], [X(this.V0()), Y(0)]]);
        tela.polilinha(area, null, 1, { fechar: true,
          preencher: rgba(V > this.V0() ? COR.ambar : COR.vermelho, 0.22) });
      }
      tela.polilinha(this.caminho.map(e => [X(e[1]), Y(e[0])]), rgba(COR.texto, conforme_tema(0.25, 0.45)), 1.5);
      tela.polilinha(trecho, COR.teal, 3);
      tela.circulo(X(this.V0()), Y(this.P0), 5, COR.texto);
      tela.texto("inicial", X(this.V0()) + 8, Y(this.P0) - 8, COR.texto, 11, "left", "bottom", { mono: true });
      tela.circulo(X(V), Y(P), 6, COR.teal, COR.texto, 1.5);
      if (Math.abs(V - this.V0()) > 1e-6) {
        tela.texto(`área = τ = ${fmt(Wt, 0)} J`, (X(V) + X(this.V0())) / 2, Y(P / 3), COR.ambar, 12,
          "center", "middle", { mono: true, fundo: rgba(COR.fundo, conforme_tema(0.6, 0.85)) });
      }
    }

    medidas() {
      const [P, V, T, W, Q, dU] = this.estado(this.s);
      return [
        ["#Estado atual", ""],
        ["Pressão P", fmt(P, 1, "kPa")],
        ["Volume V", fmt(V, 2, "L")],
        ["Temperatura T", fmt(T, 1, "K")],
        ["#Desde o estado inicial", ""],
        ["Trabalho do gás τ", fmt(W, 0, "J")],
        ["Calor recebido Q", fmt(Q, 0, "J")],
        ["Variação de energia interna ΔU", fmt(dU, 0, "J")],
        ["Conferência: Q − τ", fmt(Q - W, 0, "J")],
      ];
    }
  }
  registrar_sim(Transformacoes);


  // =====================================================================
  const MATERIAIS_TERM = {
    "cobre": ["Cobre", 1.11e-4, 385],
    "aluminio": ["Alumínio", 9.7e-5, 205],
    "ferro": ["Ferro", 2.3e-5, 80],
    "inox": ["Aço inox", 4.2e-6, 16],
    "vidro": ["Vidro", 3.4e-7, 0.8],
    "madeira": ["Madeira", 1.5e-7, 0.15],
  };


  class Conducao extends Simulacao {
    static id = "conducao";

    L = 0.5;          // m
    N = 41;
    A = 4e-4;         // m² (2 cm × 2 cm)
    T_INI = 20.0;

    reiniciar() {
      const [nome, alfa, k] = MATERIAIS_TERM[this.p.mat];
      this.alfa = alfa;
      this.k = k;
      this.dx = this.L / (this.N - 1);
      this.Ts = [];
      for (let i = 0; i < this.N; i++) this.Ts.push(this.T_INI);
      this.Ts[0] = this.p.Tq;
      const tau = this.L ** 2 / alfa;
      this.escala_tempo = tau / 60.0;
      if (tau / 60 * 40 < 3 * 3600) {
        this.unidade_tempo = ["min", 1 / 60];
      } else if (tau / 60 * 40 < 4 * 86400) {
        this.unidade_tempo = ["h", 1 / 3600];
      } else {
        this.unidade_tempo = ["dias", 1 / 86400];
      }
      this.acum = 0.0;
      this.termos = [0.25, 0.5, 0.75].map(f => py.int(this.N * f));
    }

    passo(dt) {
      const h = 0.4 * this.dx ** 2 / this.alfa;
      this.acum += dt;
      if (this.acum < h) {
        return;
      }
      const n = py.int(this.acum / h);
      this.acum -= n * h;
      const r = this.alfa * h / this.dx ** 2;
      const Tq = this.p.Tq, Tf = this.p.Tf;
      const isolada = this.p.dir === "isolada";
      let T = this.Ts;
      const N = this.N;
      for (let it = 0; it < Math.min(n, 2000); it++) {
        T[0] = Tq;
        const Tn = T.slice();
        for (let i = 1; i < N - 1; i++) {
          Tn[i] = T[i] + r * (T[i + 1] - 2 * T[i] + T[i - 1]);
        }
        Tn[N - 1] = isolada ? Tn[N - 2] : Tf;
        T = Tn;
      }
      this.Ts = T;
    }

    fluxo_meio() {
      const i = py.div(this.N, 2);
      return this.k * this.A * (this.Ts[i - 1] - this.Ts[i + 1]) / (2 * this.dx);
    }

    desenhar(tela) {
      fundo_padrao(tela);
      const W = tela.W, H = tela.H;
      const x0 = 110, x1 = W - 110;
      const yb = H * 0.30;
      const hb = 34;
      const Tq = this.p.Tq, Tf = this.p.Tf;
      const tmin = Math.min(Tf, this.T_INI, 0.0), tmax = Math.max(Tq, 100.0);
      const wseg = (x1 - x0) / this.N;
      this.Ts.forEach((T, i) => {
        tela.retangulo(x0 + i * wseg, yb, wseg + 0.6, hb, cor_temperatura((T - tmin) / (tmax - tmin)));
      });
      tela.retangulo(x0, yb, x1 - x0, hb, null, COR.texto, 1.5);
      // fonte quente (no tema claro o tom de fundo é mais leve e o °C um pouco mais escuro, para ficar legível)
      const tinta = conforme_tema(0.25, 0.12);
      const txt_q = conforme_tema(COR.vermelho, misturar(COR.vermelho, COR.texto, 0.2));
      tela.retangulo(x0 - 80, yb - 30, 76, hb + 60, rgba(COR.vermelho, tinta), COR.vermelho, 1.5, { raio: 4 });
      tela.texto("quente", x0 - 42, yb + hb / 2 - 9, COR.texto, 12, "center", "middle");
      tela.texto(`${fmt(Tq, 0)} °C`, x0 - 42, yb + hb / 2 + 9, txt_q, 12, "center", "middle", { mono: true });
      // ponta direita
      if (this.p.dir === "fria") {
        const txt_f = conforme_tema(COR.azul, misturar(COR.azul, COR.texto, 0.2));
        tela.retangulo(x1 + 4, yb - 30, 76, hb + 60, rgba(COR.azul, tinta), COR.azul, 1.5, { raio: 4 });
        tela.texto("fria", x1 + 42, yb + hb / 2 - 9, COR.texto, 12, "center", "middle");
        tela.texto(`${fmt(Tf, 0)} °C`, x1 + 42, yb + hb / 2 + 9, txt_f, 12, "center", "middle", { mono: true });
      } else {
        for (let k = 0; k < 6; k++) {
          tela.linha(x1 + 4 + k * 8, yb - 6, x1 + 12 + k * 8, yb + hb + 6, COR.fraco, 1.5);
        }
        tela.texto("isolada", x1 + 28, yb + hb + 22, COR.fraco, 11, "center", "middle", { mono: true });
      }
      // termômetros
      this.termos.forEach((i, idx) => {
        const n = idx + 1;
        const xt = x0 + (i + 0.5) * wseg;
        tela.linha(xt, yb - 4, xt, yb - 30, COR.texto, 2);
        tela.texto(`T${n} = ${fmt(this.Ts[i], 1)} °C`, xt, yb - 36, COR.texto, 12, "center", "bottom", { mono: true });
      });

      // perfil T(x)
      if (this.p.perfil) {
        const gy0 = yb + hb + 60, gy1 = H - 40;
        if (gy1 - gy0 > 60) {
          tela.retangulo(x0, gy0, x1 - x0, gy1 - gy0, rgba(COR.superficie, 0.7), COR.linha, 1);
          const Y = T => gy1 - (T - tmin) / (tmax - tmin) * (gy1 - gy0);
          const pt = passo_bonito(tmax - tmin, 4);
          let v = Math.ceil(tmin / pt) * pt;
          while (v <= tmax) {
            tela.linha(x0, Y(v), x1, Y(v), COR.linha, 1);
            tela.texto(`${fmt(v, 0)} °C`, x0 - 6, Y(v), COR.fraco, 11, "right", "middle", { mono: true });
            v += pt;
          }
          if (this.p.dir === "fria") {
            tela.linha(x0, Y(Tq), x1, Y(Tf), rgba(COR.ambar, conforme_tema(0.6, 0.85)), 1.5, [6, 5]);
            tela.texto("regime permanente", x1 - 4, Y(Tf) - 6, COR.ambar, 11, "right", "bottom", { mono: true });
          }
          const pts = this.Ts.map((T, i) => [x0 + (i + 0.5) * wseg, Y(T)]);
          tela.polilinha(pts, COR.texto, 2.5);
          tela.texto("posição ao longo da barra →", x1, gy1 + 14, COR.fraco, 11, "right", "middle", { mono: true });
        }
      }
      const nome = MATERIAIS_TERM[this.p.mat][0];
      const [un, f] = this.unidade_tempo;
      tela.texto(`${nome}: 1 s na tela = ${fmt(this.escala_tempo * f, 1)} ${un} de verdade`, 16, 24,
        COR.teal, 13, { mono: true, negrito: true });
    }

    medidas() {
      const [nome, alfa, k] = MATERIAIS_TERM[this.p.mat];
      const Tq = this.p.Tq, Tf = this.p.Tf;
      let r = [["Material", nome],
        ["Condutividade k", fmt(k, 2, "W/(m·K)")],
        ["Difusividade α", _fmt_e(alfa, 2).replace(".", ",") + " m²/s"],
        ["Tempo característico L²/α", Conducao._tempo(this.L ** 2 / alfa)],
        ["#Termômetros", ""]];
      this.termos.forEach((i, idx) => {
        const n = idx + 1;
        r.push([`T${n} (a ${fmt(i * this.dx * 100, 1)} cm)`, fmt(this.Ts[i], 1, "°C")]);
      });
      r = r.concat([["#Fluxo de calor (seção 4 cm²)", ""],
        ["No meio da barra agora", fmt(this.fluxo_meio(), 3, "W")]]);
      if (this.p.dir === "fria") {
        r.push(["Regime permanente kA·ΔT/L", fmt(k * this.A * (Tq - Tf) / this.L, 3, "W")]);
      }
      return r;
    }

    static _tempo(s) {
      if (s < 3600) {
        return fmt(s / 60, 1, "min");
      }
      if (s < 86400 * 2) {
        return fmt(s / 3600, 1, "h");
      }
      return fmt(s / 86400, 1, "dias");
    }

    amostra() {
      return this.termos.map(i => this.Ts[i]);
    }
  }
  registrar_sim(Conducao);


  // o que outros módulos podem usar (como "from sims.termodinamica import ..." no Python)
  MODULOS.termodinamica = { cor_temperatura, MATERIAIS_TERM, R_GAS };
})();
