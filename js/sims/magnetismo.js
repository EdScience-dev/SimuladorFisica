// Magnetismo: ímãs e bússolas, campo de correntes (Oersted), força em fios e em cargas.
// Tradução linha a linha de sims/magnetismo.py (mesmos nomes, mesma ordem). Os textos, os controles
// e o gráfico de cada simulação vêm de js/dados.js (gerado a partir do Python).
(function () {
  "use strict";

  // "from .eletricidade import desenhar_cargas, velocidade_px": lidas na hora da chamada
  function desenhar_cargas(...a) { return MODULOS.eletricidade.desenhar_cargas(...a); }
  function velocidade_px(i) { return MODULOS.eletricidade.velocidade_px(i); }

  const MU0 = 4e-7 * Math.PI;
  const K_FIO = 2e-7;         // μ0 / 2π
  const B_TERRA = 23e-6;      // campo da Terra no Brasil (ordem de grandeza), em T
  const E_CARGA = 1.602e-19;
  const U_MASSA = 1.661e-27;


  // ---------------------------------------------------------------- utilidades de desenho
  /** Agulhas de bússola: lista de [X, Y, ux, uy], com (ux, uy) unitário na tela. Ponta vermelha = norte. */
  function desenhar_bussolas(tela, lista, L = 10.0, w = 2.6) {
    const c = tela.ctx;
    // metade sul: cinza claro no fundo escuro; no claro, um cinza médio (o claro sumiria no branco)
    for (const [cor, sinal] of [[COR.vermelho, 1], [conforme_tema("#C9CED6", "#858F9F"), -1]]) {
      c.beginPath();
      for (const [X, Y, ux, uy] of lista) {
        c.moveTo(X + sinal * ux * L, Y + sinal * uy * L);
        c.lineTo(X - uy * w, Y + ux * w);
        c.lineTo(X + uy * w, Y - ux * w);
        c.closePath();
      }
      c.fillStyle = cor;
      c.fill();
    }
  }

  /** Bússola maior que acompanha o ponteiro do mouse, com o valor do campo. */
  function bussola_de_teste(tela, X, Y, bx, by, texto) {
    const b = Math.hypot(bx, by);
    tela.circulo(X, Y, 19, rgba(COR.fundo, 0.85), COR.texto, 1.5);
    if (b > 0) {
      desenhar_bussolas(tela, [[X, Y, bx / b, -by / b]], 15, 4.5);
    }
    tela.circulo(X, Y, 2.5, COR.texto);
    const direita = X < tela.W - 200;
    tela.texto(texto, X + (direita ? 26 : -26), Y - 14, COR.texto, 12, direita ? "left" : "right",
      "bottom", { mono: true, fundo: rgba(COR.fundo, 0.85) });
  }

  /** Grade de ⊙ (sinal > 0, campo saindo da tela) ou ⊗ (sinal < 0, entrando). */
  function simbolos_b(tela, x0, y0, x1, y1, sinal, cor, passo = 40, r = 6) {
    if (sinal === 0) {
      return;
    }
    const centros = [];
    let y = y0 + passo / 2;
    while (y < y1) {
      let x = x0 + passo / 2;
      while (x < x1) {
        centros.push([x, y]);
        x += passo;
      }
      y += passo;
    }
    const c = tela.ctx;
    c.beginPath();
    for (const [x, y] of centros) {
      c.moveTo(x + r, y);
      c.arc(x, y, r, 0, 2 * Math.PI);
      if (sinal < 0) {
        const d = r * 0.65;
        c.moveTo(x - d, y - d);
        c.lineTo(x + d, y + d);
        c.moveTo(x - d, y + d);
        c.lineTo(x + d, y - d);
      }
    }
    c.strokeStyle = cor;
    c.lineWidth = 1.3;
    c.stroke();
    if (sinal > 0) {
      c.beginPath();
      for (const [x, y] of centros) {
        c.moveTo(x + r * 0.3, y);
        c.arc(x, y, r * 0.3, 0, 2 * Math.PI);
      }
      c.fillStyle = cor;
      c.fill();
    }
  }

  /** Fio perpendicular à tela: ⊙ corrente saindo, ⊗ corrente entrando. */
  function simbolo_fio(tela, X, Y, sinal, r = 10, destaque = false) {
    tela.circulo(X, Y, r + 4, rgba(COR.ambar, 0.2));
    tela.circulo(X, Y, r, COR.sup2, destaque ? COR.texto : COR.ambar, 2);
    if (sinal > 0) {
      tela.circulo(X, Y, r * 0.3, COR.ambar);
    } else {
      const d = r * 0.6;
      tela.linha(X - d, Y - d, X + d, Y + d, COR.ambar, 2);
      tela.linha(X - d, Y + d, X + d, Y - d, COR.ambar, 2);
    }
  }


  // =====================================================================
  class Imas extends Simulacao {
    static id = "imas";

    VISTA = 0.4;      // metros na menor dimensão do palco
    KP = 5e-6;        // "carga" de cada polo (T·m²): B ≈ 50 mT a 1 cm do polo
    R_TERRA = 0.11;

    reiniciar() {
      const c = this.p.config;
      if (c === "um") {
        this.imas = [["barra", 0.0, 0.0, 0.0]];
      } else if (c === "atracao") {
        this.imas = [["barra", -0.09, 0.0, 0.0], ["barra", 0.09, 0.0, 0.0]];
      } else if (c === "repulsao") {
        this.imas = [["barra", -0.09, 0.0, 0.0], ["barra", 0.09, 0.0, Math.PI]];
      } else if (c === "u") {
        this.imas = [["u", 0.0, -0.03, Math.PI / 2]];
      } else {
        this.imas = [["terra", 0.0, 0.0, -Math.PI / 2 + py.radians(11)]];
      }
      this.ultimo = 0;
      this.arrastando = null;
      this.mouse = null;
      this._chave = null;
      this._camada = null;
    }

    acao(nome) {
      if (!this.imas.length) {
        return;
      }
      const k = Math.min(this.ultimo, this.imas.length - 1);
      if (nome === "inverter") {
        this.imas[k][3] += Math.PI;
      } else if (nome === "girar") {
        this.imas[k][3] += Math.PI / 2;
      }
    }

    // ----- física (modelo de polos: cada polo cria B = KP / r², radial) -----
    polos(m) {
      const [tipo, x, y, a] = m;
      const ux = Math.cos(a), uy = Math.sin(a);
      const q = this.KP * this.p.intens;
      if (tipo === "barra") {
        const d = 0.045;
        return [[x + ux * d, y + uy * d, q], [x - ux * d, y - uy * d, -q]];
      }
      if (tipo === "u") {
        const vx = -uy, vy = ux;
        const tx = x + ux * 0.045, ty = y + uy * 0.045;
        return [[tx + vx * 0.03, ty + vy * 0.03, q], [tx - vx * 0.03, ty - vy * 0.03, -q]];
      }
      const d = 0.03;
      return [[x + ux * d, y + uy * d, 2 * q], [x - ux * d, y - uy * d, -2 * q]];
    }

    todos_polos(ignorar = null) {
      const r = [];
      this.imas.forEach((m, k) => {
        if (k !== ignorar) for (const p of this.polos(m)) r.push(p);
      });
      return r;
    }

    static campo_de(polos, x, y) {
      let bx = 0.0, by = 0.0;
      for (const [px, py_, q] of polos) {
        const dx = x - px, dy = y - py_;
        let r2 = dx * dx + dy * dy;
        if (r2 < 4e-6) {
          r2 = 4e-6;
        }
        const f = q / (r2 * Math.sqrt(r2));
        bx += f * dx;
        by += f * dy;
      }
      return [bx, by];
    }

    // self.campo_de(...) do Python (staticmethod chamado pela instância)
    campo_de(polos, x, y) { return Imas.campo_de(polos, x, y); }

    dentro(x, y, folga = 0.0, imas = null) {
      for (const [tipo, mx, my, a] of (imas === null ? this.imas : imas)) {
        const dx = x - mx, dy = y - my;
        if (tipo === "terra") {
          if (dx * dx + dy * dy < (this.R_TERRA + folga) ** 2) {
            return true;
          }
          continue;
        }
        const lx = dx * Math.cos(a) + dy * Math.sin(a);
        const ly = -dx * Math.sin(a) + dy * Math.cos(a);
        if (tipo === "barra" && Math.abs(lx) < 0.06 + folga && Math.abs(ly) < 0.016 + folga) {
          return true;
        }
        if (tipo === "u") {
          const braco = (-0.025 - folga < lx && lx < 0.065 + folga) &&
            (0.017 - folga < Math.abs(ly) && Math.abs(ly) < 0.043 + folga);
          const base = (-0.045 - folga < lx && lx < -0.02 + folga) && Math.abs(ly) < 0.043 + folga;
          if (braco || base) {
            return true;
          }
        }
      }
      return false;
    }

    /** Força (N) sobre o ímã k devida aos outros. Polo q (T·m²) ↔ q·4π/μ0 (A·m). */
    forca(k) {
      const outros = this.todos_polos(k);
      let fx = 0.0, fy = 0.0;
      for (const [px, py_, q] of this.polos(this.imas[k])) {
        const [bx, by] = this.campo_de(outros, px, py_);
        fx += q * 4 * Math.PI / MU0 * bx;
        fy += q * 4 * Math.PI / MU0 * by;
      }
      return [fx, fy];
    }

    // ----- camada estática (linhas, limalha, bússolas) -----
    /** Linhas que saem dos polos norte; e, traçadas de trás para frente, as que chegam aos polos
     *  sul vindas de fora da tela (sem elas, o lado do sul ficaria vazio). */
    _linhas(xm, ym) {
      const polos = this.todos_polos();
      const rapido = this.arrastando !== null;          // enquanto arrasta, traçado mais grosseiro
      const ds = rapido ? 0.008 : 0.004;
      const raio_fim = rapido ? 0.007 : 0.005;
      const passos = rapido ? 230 : 450;
      const linhas = [];
      for (const sentido of [1, -1]) {
        const alvos = polos.filter(p => p[2] * sentido < 0);
        for (const [px, py_, q] of polos) {
          if (q * sentido <= 0) {
            continue;
          }
          const n = Math.abs(q) > this.KP * this.p.intens * 1.5 ? 18 : 14;
          for (let k = 0; k < n; k++) {
            const ang = 2 * Math.PI * (k + 0.5) / n;
            let x = px + 0.006 * Math.cos(ang), y = py_ + 0.006 * Math.sin(ang);
            const pts = [[px, py_], [x, y]];
            let chegou = false;
            for (let _ = 0; _ < passos; _++) {
              let [bx, by] = this.campo_de(polos, x, y);
              let b = Math.hypot(bx, by) * sentido;
              if (b === 0) {
                break;
              }
              const mx_ = x + bx / b * ds / 2, my_ = y + by / b * ds / 2;
              [bx, by] = this.campo_de(polos, mx_, my_);
              b = Math.hypot(bx, by) * sentido;
              if (b === 0) {
                break;
              }
              x += bx / b * ds;
              y += by / b * ds;
              pts.push([x, y]);
              if (Math.abs(x) > xm + 0.05 || Math.abs(y) > ym + 0.05) {
                break;
              }
              let fim = null;                         // next((s for s in alvos if ...), None)
              for (const s of alvos) {
                if ((x - s[0]) ** 2 + (y - s[1]) ** 2 < raio_fim ** 2) {
                  fim = s;
                  break;
                }
              }
              if (fim) {
                pts.push([fim[0], fim[1]]);
                chegou = true;
                break;
              }
            }
            if (sentido > 0) {
              linhas.push(pts);
            } else if (!chegou) {                   // as que ligam N a S já foram traçadas
              linhas.push(pts.slice().reverse());
            }
          }
        }
      }
      return linhas;
    }

    _montar_camada(tela, esc, ox, oy, xm, ym) {
      const cam = tela.nova_camada();
      cam.limpar();
      cam.grade(40);
      const polos = this.todos_polos();
      const W = tela.W, H = tela.H;
      if (this.p.limalha) {
        const rnd = py.Random(11);
        const grupos = [[], [], []];
        const total = Math.trunc(W * H / 330);
        for (let _ = 0; _ < total; _++) {
          const X = rnd.uniform(0, W), Y = rnd.uniform(0, H);
          const x = (X - ox) / esc, y = (oy - Y) / esc;
          if (this.dentro(x, y, 0.004)) {
            continue;
          }
          const [bx, by] = this.campo_de(polos, x, y);
          const b = Math.hypot(bx, by);
          if (b === 0) {
            continue;
          }
          const nivel = Math.log10(Math.max(b, 1e-6) / 1e-5) / 3.5;
          const g = nivel < 0.35 ? 0 : (nivel < 0.7 ? 1 : 2);
          grupos[g].push([X, Y, bx / b * 4, -by / b * 4]);
        }
        const c = cam.ctx;
        const grao = conforme_tema("#B9C0CB", "#2E3540");      // limalha: grãos claros no escuro, escuros no claro
        const alfas = [0.3, 0.55, 0.85];
        grupos.forEach((g, i) => {
          const alfa = alfas[i];
          c.beginPath();
          for (const [X, Y, dx, dy] of g) {
            c.moveTo(X - dx, Y - dy);
            c.lineTo(X + dx, Y + dy);
          }
          c.strokeStyle = rgba(grao, alfa);
          c.lineWidth = 1.4;
          c.stroke();
        });
      }
      if (this.p.linhas) {
        const cor_linha = rgba(COR.teal, conforme_tema(0.6, 0.75));   // no branco, um pouco mais opaca
        for (const pts of this._linhas(xm, ym)) {
          const px = pts.map(([x, y]) => [ox + x * esc, oy - y * esc]);
          cam.polilinha(px, cor_linha, 1.3);
          if (px.length > 12) {
            const m = Math.floor(px.length / 2);
            cam.seta(px[m - 1][0], px[m - 1][1], px[m + 1][0], px[m + 1][1], rgba(COR.teal, 0.9), 1.3, 8);
          }
        }
      }
      if (this.p.bussolas) {
        const lista = [];
        const passo = 34;
        let Y = passo / 2;
        while (Y < H) {
          let X = passo / 2;
          while (X < W) {
            const x = (X - ox) / esc, y = (oy - Y) / esc;
            if (!this.dentro(x, y, 0.008)) {
              const [bx, by] = this.campo_de(polos, x, y);
              const b = Math.hypot(bx, by);
              if (b > 0) {
                lista.push([X, Y, bx / b, -by / b]);
              }
            }
            X += passo;
          }
          Y += passo;
        }
        desenhar_bussolas(cam, lista);
      }
      return cam;
    }

    // ----- desenho -----
    _desenhar_ima(tela, m, esc, ox, oy, destaque) {
      const [tipo, x, y, a] = m;
      const X = ox + x * esc, Y = oy - y * esc;
      const borda = destaque ? COR.texto : COR.linha;
      if (tipo === "barra") {
        const L = 0.12 * esc, w = 0.032 * esc;
        tela.salvar();
        tela.transladar(X, Y);
        tela.rotacionar(-a);
        tela.retangulo(-L / 2, -w / 2, L / 2, w, COR.azul);
        tela.retangulo(0, -w / 2, L / 2, w, COR.vermelho);
        tela.retangulo(-L / 2, -w / 2, L, w, null, borda, 2);
        tela.restaurar();
        const ux = Math.cos(a), uy = Math.sin(a);         // letras sempre em pé, mesmo com o ímã girado
        for (const [letra, s] of [["N", 1], ["S", -1]]) {
          tela.texto(letra, X + s * ux * L / 4, Y - s * uy * L / 4 + 1, COR.fundo, Math.trunc(w * 0.6),
            "center", "middle", { negrito: true });
        }
      } else if (tipo === "u") {
        tela.salvar();
        tela.transladar(X, Y);
        tela.rotacionar(-a);
        const e = 0.026 * esc;
        const c = tela.ctx;
        c.beginPath();
        c.moveTo(0.065 * esc, -0.03 * esc);
        c.lineTo(-0.032 * esc, -0.03 * esc);
        c.lineTo(-0.032 * esc, 0.03 * esc);
        c.lineTo(0.065 * esc, 0.03 * esc);
        c.strokeStyle = "#7C8595";
        c.lineWidth = e;
        c.lineJoin = "miter";
        c.stroke();
        // pontas coloridas (local: +y da tela = −v do mundo, por isso o norte fica em y negativo)
        tela.retangulo(0.035 * esc, -0.03 * esc - e / 2, 0.03 * esc, e, COR.vermelho);
        tela.retangulo(0.035 * esc, 0.03 * esc - e / 2, 0.03 * esc, e, COR.azul);
        if (destaque) {
          tela.circulo(0.0, 0.0, 0.055 * esc, null, rgba(COR.texto, 0.5), 1);
        }
        tela.restaurar();
        const ux = Math.cos(a), uy = Math.sin(a);
        const vx = -uy, vy = ux;                            // norte em +v, sul em −v (ver polos())
        for (const [letra, s] of [["N", 1], ["S", -1]]) {
          const px = ux * 0.05 + s * vx * 0.03, py_ = uy * 0.05 + s * vy * 0.03;
          tela.texto(letra, X + px * esc, Y - py_ * esc + 1, COR.fundo, Math.trunc(e * 0.6), "center", "middle",
            { negrito: true });
        }
      } else {
        const R = this.R_TERRA * esc;
        // oceano: azul-petróleo escuro no tema escuro; azul-claro translúcido no claro
        tela.circulo(X, Y, R, conforme_tema(rgba("#2D6A8E", 0.55), rgba("#5B9BD5", 0.22)), COR.azul, 2);
        tela.linha(X - R, Y, X + R, Y, rgba(COR.texto, 0.3), 1, [5, 5]);
        tela.linha(X, Y - R - 24, X, Y + R + 24, rgba(COR.texto, 0.6), 1.5);
        tela.texto("Norte geográfico", X, Y - R - 28, COR.texto, 12, "center", "bottom", { negrito: true });
        tela.texto("Sul geográfico", X, Y + R + 28, COR.texto, 12, "center", "top", { negrito: true });
        const ux = Math.cos(a), uy = Math.sin(a);
        const d = 0.045 * esc;
        tela.linha(X - ux * d, Y + uy * d, X + ux * d, Y - uy * d, rgba(COR.texto, 0.5), 6);
        const selo = conforme_tema(null, rgba(COR.fundo, 0.75));   // no claro, fundo claro sob o rótulo (contraste)
        tela.texto("N mag.", X + ux * d * 1.6, Y - uy * d * 1.6, COR.vermelho, 11, "center", "middle",
          { mono: true, negrito: true, fundo: selo });
        tela.texto("S mag.", X - ux * d * 1.6, Y + uy * d * 1.6, COR.azul, 11, "center", "middle",
          { mono: true, negrito: true, fundo: selo });
      }
    }

    desenhar(tela) {
      const W = tela.W, H = tela.H;
      const esc = Math.min(W, H) / this.VISTA;
      const ox = W / 2, oy = H / 2;
      const xm = W / 2 / esc, ym = H / 2 / esc;
      this._geo = [esc, ox, oy];
      // a tupla do Python vira um texto (JSON): iguais exatamente quando as tuplas são iguais
      const chave = JSON.stringify([this.imas, W, H, this.p.intens, this.p.linhas,
        this.p.limalha, this.p.bussolas]);
      if (chave !== this._chave) {
        this._camada = this._montar_camada(tela, esc, ox, oy, xm, ym);
        this._chave = chave;
      }
      if (this._camada !== null && this._camada.canvas !== null) {
        tela.desenhar_camada(this._camada);
      } else {
        fundo_padrao(tela);
      }

      this.imas.forEach((m, k) => {
        this._desenhar_ima(tela, m, esc, ox, oy, k === this.ultimo && this.imas.length > 1);
      });

      if (this.p.forcas && this.imas.length > 1) {
        this.imas.forEach((m, k) => {
          const [fx, fy] = this.forca(k);
          const f = Math.hypot(fx, fy);
          if (f > 1e-4) {
            let L = Math.min(110.0, 28 + 1200 * f);
            // a seta sai da borda do ímã, na direção da força, para não ficar escondida no corpo
            const ux = fx / f, uy = fy / f;
            let t = 0.0;
            while (t < 0.2 && this.dentro(m[1] + ux * t, m[2] + uy * t, 0.003, [m])) {
              t += 0.003;
            }
            const X = ox + (m[1] + ux * t) * esc, Y = oy - (m[2] + uy * t) * esc;
            // se outro ímã está no caminho, a seta para antes da metade da distância até ele:
            // não entra no outro ímã (o contorno cobriria as letras S/N) e, na atração, as duas
            // setas ficam cada uma na sua metade do espaço, sem se sobrepor
            const outros = this.imas.filter(o => o !== m);
            let s = 0.0;
            const s_max = 2 * L + 8;
            while (s < s_max && !this.dentro(m[1] + ux * (t + s / esc), m[2] + uy * (t + s / esc),
              0.0, outros)) {
              s += 2.0;
            }
            if (s < s_max) {
              L = Math.max(12.0, s / 2 - 4);
            }
            const X2 = X + ux * L, Y2 = Y - uy * L;
            tela.linha(X, Y, X2, Y2, COR.fundo, 8);
            tela.seta(X, Y, X2, Y2, COR.verde, 3, 11, { rotulo: "F" });
          }
        });
      }

      if (this.mouse && this.arrastando === null) {
        const [mx, my] = this.mouse;
        const x = (mx - ox) / esc, y = (oy - my) / esc;
        if (!this.dentro(x, y)) {
          const [bx, by] = this.campo_de(this.todos_polos(), x, y);
          bussola_de_teste(tela, mx, my, bx, by, `B = ${fmt_cient(Math.hypot(bx, by) * 1e3, 3)} mT`);
        }
      }
      tela.linha(W - 20 - 0.05 * esc, 22, W - 20, 22, COR.fraco, 2);
      tela.texto("5 cm", W - 20 - 0.025 * esc, 16, COR.fraco, 11, "center", "bottom", { mono: true });
    }

    ponteiro(tipo, x, y) {
      if (this._geo === undefined) {
        return;
      }
      const [esc, ox, oy] = this._geo;
      const wx = (x - ox) / esc, wy = (oy - y) / esc;
      if (tipo === "baixo") {
        for (let k = this.imas.length - 1; k > -1; k--) {
          const m = this.imas[k];
          const antes = this.imas;
          this.imas = [m];
          const acertou = this.dentro(wx, wy, 0.008);
          this.imas = antes;
          if (acertou) {
            this.arrastando = [k, wx - m[1], wy - m[2]];
            this.ultimo = k;
            this.cursor = "grabbing";
            return;
          }
        }
      } else if (tipo === "move") {
        this.mouse = [x, y];
        if (this.arrastando !== null) {
          const [k, dx, dy] = this.arrastando;
          [this.imas[k][1], this.imas[k][2]] = [wx - dx, wy - dy];
        } else {
          this.cursor = this.dentro(wx, wy, 0.008) ? "grab" : "crosshair";
        }
      } else if (tipo === "cima" && this.arrastando !== null) {
        this.arrastando = null;
        this.cursor = "grab";
      }
    }

    medidas() {
      const r = [["Ímãs no palco", String(this.imas.length)]];
      if (this.imas.length > 1) {
        const [fx, fy] = this.forca(0);
        const dx = this.imas[1][1] - this.imas[0][1], dy = this.imas[1][2] - this.imas[0][2];
        const tipo = fx * dx + fy * dy > 0 ? "atração" : "repulsão";
        r.push(["#Entre os ímãs", ""],
          ["Força em cada ímã", fmt_cient(Math.hypot(fx, fy), 3, "N")],
          ["Tipo de interação", tipo],
          ["Distância entre os centros", fmt(Math.hypot(dx, dy) * 100, 1, "cm")]);
      }
      if (this.mouse && this._geo !== undefined) {
        const [esc, ox, oy] = this._geo;
        const x = (this.mouse[0] - ox) / esc, y = (oy - this.mouse[1]) / esc;
        const [bx, by] = this.campo_de(this.todos_polos(), x, y);
        const b = Math.hypot(bx, by);
        r.push(["#Na bússola de teste", ""],
          ["Campo B", fmt_cient(b * 1e3, 3, "mT")],
          ["Direção de B", fmt(py.degrees(Math.atan2(by, bx)), 0, "°")]);
        if (this.p.config !== "terra") {
          r.push(["Comparado ao campo da Terra", fmt_cient(b / B_TERRA, 2, "×")]);
        }
      }
      return r;
    }
  }
  registrar_sim(Imas);


  // =====================================================================
  class CampoCorrentes extends Simulacao {
    static id = "campo_corrente";

    VISTA = 0.3;

    reiniciar() {
      const c = this.p.config;
      if (c === "fio") {
        this.fios = [[0.0, 0.0, 1]];
      } else if (c === "mesmo") {
        this.fios = [[-0.04, 0.0, 1], [0.04, 0.0, 1]];
      } else if (c === "opostos") {
        this.fios = [[-0.04, 0.0, 1], [0.04, 0.0, -1]];
      } else if (c === "espira") {
        this.fios = [[0.0, 0.05, 1], [0.0, -0.05, -1]];
      } else if (c === "solenoide") {
        this.fios = [];
        for (let k = 0; k < 9; k++) this.fios.push([-0.08 + 0.02 * k, 0.035, 1]);
        for (let k = 0; k < 9; k++) this.fios.push([-0.08 + 0.02 * k, -0.035, -1]);
      } else {
        this.fios = [];
      }
      this.arrastando = null;
      this.mouse = null;
      this._chave = null;
      this._camada = null;
    }

    acao(nome) {
      if (nome === "inverter") {
        for (const f of this.fios) {
          f[2] = -f[2];
        }
      }
    }

    campo(x, y) {
      const k = K_FIO * this.p.i;
      let bx = 0.0, by = 0.0;
      for (const [fx, fy, s] of this.fios) {
        const dx = x - fx, dy = y - fy;
        let r2 = dx * dx + dy * dy;
        if (r2 < 4e-6) {
          r2 = 4e-6;
        }
        bx -= s * k * dy / r2;
        by += s * k * dx / r2;
      }
      if (this.p.terra) {
        by += B_TERRA;
      }
      return [bx, by];
    }

    /** Linhas de campo = curvas de nível do potencial vetor A_z = −(μ0/2π)·Σ i·ln r (− B_Terra·x). */
    _contornos(cam, esc, ox, oy) {
      const W = cam.W, H = cam.H;
      const g = this.arrastando !== null ? 11.0 : 7.0;     // grade mais grossa enquanto arrasta
      const nx = Math.trunc(W / g) + 2, ny = Math.trunc(H / g) + 2;
      const xs = [];
      for (let i = 0; i < nx; i++) xs.push((i * g - ox) / esc);
      let k = K_FIO * this.p.i;
      const A = [];
      for (let j = 0; j < ny; j++) {
        const y = (oy - j * g) / esc;
        const linha = this.p.terra ? xs.map(x => -B_TERRA * x) : new Array(nx).fill(0.0);
        for (const [fx, fy, s] of this.fios) {
          const cte = -s * k * 0.5, dy2 = (y - fy) ** 2;
          for (let i = 0; i < nx; i++) {
            const x = xs[i];
            linha[i] += cte * Math.log(Math.max((x - fx) ** 2 + dy2, 1e-8));
          }
        }
        A.push(linha);
      }
      // mesmo espaçamento ΔA em toda a tela: linhas mais juntas = campo mais forte.
      // Com muitos fios (solenoide) o campo soma, então espaça mais para não virar um borrão.
      let delta = k * 0.45 * Math.max(1.0, this.fios.length / 8);
      if (this.p.terra) {
        delta = Math.max(delta, B_TERRA * 0.012);
      }
      const c = cam.ctx;
      c.beginPath();
      for (let j = 0; j < ny - 1; j++) {
        const la = A[j], lb = A[j + 1];
        for (let i = 0; i < nx - 1; i++) {
          const a = la[i], b = la[i + 1], cc = lb[i + 1], d = lb[i];
          const lo = Math.min(a, b, cc, d), hi = Math.max(a, b, cc, d);
          const k0 = Math.ceil(lo / delta), k1 = Math.floor(hi / delta);
          if (k1 < k0 || k1 - k0 > 3) {
            continue;
          }
          const x0 = i * g, y0 = j * g;
          for (k = k0; k < k1 + 1; k++) {
            const L = k * delta;
            const pts = [];
            if ((a - L) * (b - L) < 0) {
              pts.push([x0 + (L - a) / (b - a) * g, y0]);
            }
            if ((b - L) * (cc - L) < 0) {
              pts.push([x0 + g, y0 + (L - b) / (cc - b) * g]);
            }
            if ((d - L) * (cc - L) < 0) {
              pts.push([x0 + (L - d) / (cc - d) * g, y0 + g]);
            }
            if ((a - L) * (d - L) < 0) {
              pts.push([x0, y0 + (L - a) / (d - a) * g]);
            }
            // zip(pts[::2], pts[1::2]): pares (0, 1) e (2, 3); um ponto sobrando fica de fora
            for (let q = 0; q + 1 < pts.length; q += 2) {
              const p1 = pts[q], p2 = pts[q + 1];
              c.moveTo(p1[0], p1[1]);
              c.lineTo(p2[0], p2[1]);
            }
          }
        }
      }
      c.strokeStyle = rgba(COR.teal, conforme_tema(0.6, 0.75));
      c.lineWidth = 1.3;
      c.stroke();
    }

    _montar_camada(tela, esc, ox, oy) {
      const cam = tela.nova_camada();
      cam.limpar();
      cam.grade(40);
      if (this.p.linhas && (this.fios.length || this.p.terra)) {
        this._contornos(cam, esc, ox, oy);
      }
      if (this.p.bussolas && (this.fios.length || this.p.terra)) {
        const lista = [];
        const passo = 42;
        let Y = passo / 2;
        while (Y < tela.H) {
          let X = passo / 2;
          while (X < tela.W) {
            const x = (X - ox) / esc, y = (oy - Y) / esc;
            if (this.fios.every(f => (x - f[0]) ** 2 + (y - f[1]) ** 2 > (16 / esc) ** 2)) {
              const [bx, by] = this.campo(x, y);
              const b = Math.hypot(bx, by);
              if (b > 0) {
                lista.push([X, Y, bx / b, -by / b]);
              }
            }
            X += passo;
          }
          Y += passo;
        }
        desenhar_bussolas(cam, lista);
      }
      return cam;
    }

    desenhar(tela) {
      const W = tela.W, H = tela.H;
      const esc = Math.min(W, H) / this.VISTA;
      const ox = W / 2, oy = H / 2;
      this._geo = [esc, ox, oy];
      // a tupla do Python vira um texto (JSON): iguais exatamente quando as tuplas são iguais
      const chave = JSON.stringify([this.fios, W, H, this.p.i, this.p.linhas, this.p.bussolas,
        this.p.terra]);
      if (chave !== this._chave) {
        this._camada = this._montar_camada(tela, esc, ox, oy);
        this._chave = chave;
      }
      if (this._camada !== null && this._camada.canvas !== null) {
        tela.desenhar_camada(this._camada);
      } else {
        fundo_padrao(tela);
      }

      const cfg = this.p.config;
      if (cfg === "espira" && this.fios.length === 2) {
        const [[x1, y1], [x2, y2]] = this.fios.slice(0, 2);
        const mx = ox + (x1 + x2) / 2 * esc, my = oy - (y1 + y2) / 2 * esc;
        const ry = Math.hypot(x2 - x1, y2 - y1) * esc / 2;
        const c = tela.ctx;
        c.beginPath();
        c.ellipse(mx, my, ry * 0.28, ry, Math.atan2(-(y2 - y1), x2 - x1) - Math.PI / 2, 0, 2 * Math.PI);
        c.strokeStyle = rgba(COR.ambar, conforme_tema(0.45, 0.6));
        c.lineWidth = 2;
        c.stroke();
      }
      if (cfg === "solenoide" && this.fios.length) {
        const xs = this.fios.map(f => f[0]);
        const x0 = ox + (Math.min(...xs) - 0.012) * esc, x1 = ox + (Math.max(...xs) + 0.012) * esc;
        tela.retangulo(x0, oy - 0.05 * esc, x1 - x0, 0.1 * esc, null,
          rgba(COR.ambar, conforme_tema(0.35, 0.5)), 1.5);
        const [bx] = this.campo(0.0, 0.0);
        if (Math.abs(bx) > 0) {
          const norte_dir = bx > 0;
          for (const [txt, xx, al] of [[norte_dir ? "N" : "S", x1 + 14, "left"],
            [norte_dir ? "S" : "N", x0 - 14, "right"]]) {
            tela.texto(txt, xx, oy, txt === "N" ? COR.vermelho : COR.azul, 22, al, "middle",
              { negrito: true });
          }
        }
      }

      for (const f of this.fios) {
        simbolo_fio(tela, ox + f[0] * esc, oy - f[1] * esc, f[2], 9, f === this.arrastando);
      }

      if (this.mouse && this.arrastando === null) {
        const [mx, my] = this.mouse;
        const [bx, by] = this.campo((mx - ox) / esc, (oy - my) / esc);
        bussola_de_teste(tela, mx, my, bx, by, `B = ${fmt_cient(Math.hypot(bx, by) * 1e6, 3)} µT`);
      }
      tela.retangulo(W - 28 - 0.05 * esc, 4, 0.05 * esc + 16, 24, rgba(COR.fundo, 0.85));
      tela.linha(W - 20 - 0.05 * esc, 22, W - 20, 22, COR.fraco, 2);
      tela.texto("5 cm", W - 20 - 0.025 * esc, 16, COR.fraco, 11, "center", "bottom", { mono: true });
      tela.texto(`i = ${fmt(this.p.i, 1)} A`, 14, 24, COR.ambar, 14,
        { mono: true, negrito: true, fundo: rgba(COR.fundo, 0.85) });
    }

    ponteiro(tipo, x, y) {
      if (this._geo === undefined) {
        return;
      }
      const [esc, ox, oy] = this._geo;
      const wx = (x - ox) / esc, wy = (oy - y) / esc;
      if (tipo === "baixo") {
        const perto = this.fios.length
          ? py.min_por(this.fios, f => (f[0] - wx) ** 2 + (f[1] - wy) ** 2) : null;
        if (perto !== null && Math.hypot(perto[0] - wx, perto[1] - wy) * esc < 15) {
          this.arrastando = perto;
          this.cursor = "grabbing";
          return;
        }
        this.fios.push([wx, wy, this.p.clique === "sai" ? 1 : -1]);
      } else if (tipo === "move") {
        this.mouse = [x, y];
        if (this.arrastando !== null) {
          [this.arrastando[0], this.arrastando[1]] = [wx, wy];
        } else {
          const perto = this.fios.some(f => Math.hypot(f[0] - wx, f[1] - wy) * esc < 15);
          this.cursor = perto ? "grab" : "crosshair";
        }
      } else if (tipo === "cima" && this.arrastando !== null) {
        if (x < 0 || y < 0 || x > 2 * ox || y > 2 * oy) {
          this.fios = this.fios.filter(f => f !== this.arrastando);
        }
        this.arrastando = null;
        this.cursor = "grab";
      }
    }

    medidas() {
      const i = this.p.i;
      const r = [["Corrente em cada fio", fmt(i, 1, "A")],
        ["Fios no palco", String(this.fios.length)]];
      if (this.p.config === "solenoide" && this.fios.length === 18) {
        const [bx, by] = this.campo(0.0, 0.0);
        r.push(["#Solenoide", ""],
          ["Espiras por metro n", "50"],
          ["B ideal μ0·n·i (muito longo)", fmt(MU0 * 50 * i * 1e6, 0, "µT")],
          ["B simulado no centro", fmt(Math.hypot(bx, by) * 1e6, 0, "µT")]);
      }
      if (this.mouse && this._geo !== undefined) {
        const [esc, ox, oy] = this._geo;
        const x = (this.mouse[0] - ox) / esc, y = (oy - this.mouse[1]) / esc;
        const [bx, by] = this.campo(x, y);
        const b = Math.hypot(bx, by);
        r.push(["#Na bússola de teste", ""],
          ["Campo B", fmt_cient(b * 1e6, 3, "µT")],
          ["Direção de B", fmt(py.degrees(Math.atan2(by, bx)), 0, "°")],
          ["Comparado ao campo da Terra", fmt_cient(b / B_TERRA, 2, "×")]);
        if (this.fios.length) {
          const d = Math.min(...this.fios.map(f => Math.hypot(x - f[0], y - f[1])));
          r.push(["Distância ao fio mais próximo", fmt(d * 100, 2, "cm")],
            ["Um fio isolado: μ0·i/(2π·d)", fmt_cient(K_FIO * i / Math.max(d, 1e-6) * 1e6, 3, "µT")]);
        }
      }
      return r;
    }
  }
  registrar_sim(CampoCorrentes);


  // =====================================================================
  class ForcaFio extends Simulacao {
    static id = "forca_fio";

    XMAX = 1.5;
    X0 = 0.15;
    G = 9.8;

    reiniciar() {
      this.x = this.X0;
      this.v = 0.0;
      this.fase = 0.0;
      if (this.sentido === undefined) {
        this.sentido = 1;
      }
    }

    acao(nome) {
      if (nome === "inverter") {
        this.sentido = -this.sentido;
      }
    }

    /** Força na direção x. Corrente na barra: para baixo (−y) se sentido = +1. */
    forca_mag() {
      return -this.sentido * this.p.i * this.p.L * this.p.B;
    }

    atrito_max() {
      return this.p.mu * this.p.m * this.G;
    }

    aceleracao() {
      const F = this.forca_mag(), fat = this.atrito_max(), m = this.p.m;
      if (this.v === 0) {
        if (Math.abs(F) <= fat) {
          return 0.0;
        }
        return (F - py.copysign(fat, F)) / m;
      }
      return (F - py.copysign(fat, this.v)) / m;
    }

    passo(dt) {
      this.fase += this.sentido * velocidade_px(this.p.i) * dt;
      const a = this.aceleracao();
      let v_novo = this.v + a * dt;
      if (this.v !== 0 && v_novo * this.v < 0) {
        v_novo = 0.0;          // o atrito para a barra; não a empurra para trás
      }
      this.v = v_novo;
      this.x += this.v * dt;
      if (this.x <= 0.02) {
        [this.x, this.v] = [0.02, 0.0];
      }
      if (this.x >= this.XMAX) {
        this.x = this.XMAX;
        this.terminou = true;
      }
    }

    desenhar(tela) {
      fundo_padrao(tela);
      const W = tela.W, H = tela.H;
      const L = this.p.L;
      const esc = Math.min((W - 50) / (this.XMAX + 0.25), (H - 120) / 0.42);
      const ox = 30 + 0.15 * esc, oy = H / 2 + 24;
      const X = x => ox + x * esc;
      const Y = y => oy - y * esc;
      const B = this.p.B;
      simbolos_b(tela, X(0), Y(L / 2 + 0.07), X(this.XMAX), Y(-L / 2 - 0.07),
        B > 0 ? 1 : (B < 0 ? -1 : 0),
        rgba(COR.teal, conforme_tema(0.2 + 0.5 * Math.abs(B), 0.3 + 0.6 * Math.abs(B))), 38);
      const yt = Y(L / 2), yb = Y(-L / 2);
      // trilhos
      for (const yy of [yt, yb]) {
        tela.linha(X(0), yy, X(this.XMAX + 0.05), yy, "#8A94A6", 5);
      }
      // bateria e fios
      const xb = X(-0.09);
      tela.linha(xb, yt, X(0), yt, COR.fraco, 2);
      tela.linha(xb, yb, X(0), yb, COR.fraco, 2);
      const ym = (yt + yb) / 2;
      tela.linha(xb, yt, xb, ym - 8, COR.fraco, 2);
      tela.linha(xb, ym + 8, xb, yb, COR.fraco, 2);
      const s = this.sentido;
      tela.linha(xb - 16, ym - 8 * s, xb + 16, ym - 8 * s, COR.texto, 3);
      tela.linha(xb - 9, ym + 8 * s, xb + 9, ym + 8 * s, COR.texto, 5);
      tela.texto("+", xb - 22, ym - 14 * s, COR.vermelho, 14, "right", "middle", { negrito: true });
      tela.texto("−", xb - 22, ym + 14 * s, COR.azul, 14, "right", "middle", { negrito: true });
      // barra
      const xr = X(this.x);
      tela.retangulo(xr - 6, yt - 10, 12, yb - yt + 20, "#C7834A", conforme_tema("#F0B27A", "#A8642E"), 1.5,
        { raio: 3 });                                  // barra de cobre (borda escura no tema claro)
      const caminho = [[xb, yt], [xr, yt], [xr, yb], [xb, yb]];
      desenhar_cargas(tela, caminho, this.fase, COR.ambar, 22);
      // seta da corrente na barra (do lado oposto ao da força)
      const F = this.forca_mag();
      const lado_i = F > 0 ? -1 : 1;
      const [y1, y2] = s > 0 ? [yt + 12, yb - 12] : [yb - 12, yt + 12];
      if (this.p.i > 0) {
        tela.seta(xr + lado_i * 18, y1, xr + lado_i * 18, y2, COR.ambar, 2, 9);
        tela.texto("i", xr + lado_i * 27, ym, COR.ambar, 14, lado_i > 0 ? "left" : "right", "middle",
          { negrito: true });
      }
      // força
      if (Math.abs(F) > 1e-6) {
        let Lf = 25 + Math.min(120.0, 300 * Math.abs(F));
        Lf = Math.max(14.0, Math.min(Lf, F > 0 ? (W - 8 - xr) : (xr - 8)));     // não sai do palco
        tela.seta(xr, ym, xr + py.copysign(Lf, F), ym, COR.verde, 4, 12);
        const xt = Math.min(Math.max(xr + py.copysign(Lf / 2 + 8, F), 60.0), W - 60.0);
        tela.texto(`F = ${fmt(Math.abs(F), 3)} N`, xt, yt - 14, COR.verde, 13,
          "center", "bottom", { mono: true, negrito: true, fundo: rgba(COR.fundo, 0.7) });
      }
      // régua de x
      for (const xm of [0.0, 0.5, 1.0, 1.5]) {
        tela.linha(X(xm), yb + 14, X(xm), yb + 20, COR.fraco, 1);
        tela.texto(fmt(xm, 1), X(xm), yb + 24, COR.fraco, 10, "center", "top", { mono: true });
      }
      const estreito = W < 600;
      let sentido_b = (B < 0 ? "⊗" : (B > 0 ? "⊙" : ""));
      if (!estreito && B !== 0) {
        sentido_b += B < 0 ? " entrando na tela" : " saindo da tela";
      }
      tela.texto(`B = ${fmt(Math.abs(B), 2)} T ${sentido_b}`, 14, 24, COR.teal, 13, { mono: true, negrito: true });
      if (this.p.regra) {
        if (estreito) {
          this._regra(tela, W - 112, 8, 104, 92, F, 0.8);
        } else {
          this._regra(tela, W - 150, 12, 136, 112, F);
        }
      }
    }

    _regra(tela, x, y, w, h, F, k = 1.0) {
      tela.retangulo(x, y, w, h, rgba(COR.superficie, 0.92), COR.linha, 1, { raio: 3 });
      const cx = x + w / 2, cy = y + h / 2 + 6;
      const s = this.sentido;
      tela.seta(cx, cy, cx, cy + 34 * k * s, COR.ambar, 2.5, 8, { rotulo: "i" });
      const B = this.p.B;
      if (B !== 0) {
        const simbolo = B > 0 ? 1 : -1;
        tela.circulo(cx, cy, 8, COR.fundo, COR.teal, 2);
        if (simbolo > 0) {
          tela.circulo(cx, cy, 2.5, COR.teal);
        } else {
          tela.linha(cx - 5, cy - 5, cx + 5, cy + 5, COR.teal, 2);
          tela.linha(cx - 5, cy + 5, cx + 5, cy - 5, COR.teal, 2);
        }
        tela.texto("B", cx - 14, cy - 10, COR.teal, 13, "right", "middle", { negrito: true });
      }
      if (Math.abs(F) > 1e-9) {
        tela.seta(cx, cy, cx + py.copysign(40 * k, F), cy, COR.verde, 2.5, 8, { rotulo: "F" });
      }
      tela.texto(k < 1 ? "mão direita" : "regra da mão direita", cx, y + 12, COR.fraco, 10, "center",
        "middle", { mono: true });
    }

    medidas() {
      const F = this.forca_mag();
      const fat = this.atrito_max();
      let fat_atual;
      if (this.v === 0) {
        fat_atual = Math.min(Math.abs(F), fat);
      } else {
        fat_atual = fat;
      }
      return [
        ["Força magnética F = B·i·L", fmt(Math.abs(F), 4, "N")],
        ["Sentido da força", F > 0 ? "→ direita" : (F < 0 ? "← esquerda" : "—")],
        ["Atrito máximo μ·m·g", fmt(fat, 4, "N")],
        ["Atrito atual", fmt(fat_atual, 4, "N")],
        ["Corrente mínima para andar", this.p.B !== 0
          ? fmt(fat / Math.max(Math.abs(this.p.B) * this.p.L, 1e-9), 2, "A") : "—"],
        ["#Movimento", ""],
        ["Aceleração", fmt(this.aceleracao(), 3, "m/s²")],
        ["Velocidade", fmt(this.v, 3, "m/s")],
        ["Posição x", fmt(this.x, 3, "m")],
      ];
    }

    amostra() {
      return [this.v, this.x];
    }
  }
  registrar_sim(ForcaFio);


  // =====================================================================
  class FiosParalelos extends Simulacao {
    static id = "fios_paralelos";

    reiniciar() {
      this.curva = 0.0;
      this.f1 = 0.0;
      this.f2 = 0.0;
    }

    forca_por_metro() {
      return K_FIO * this.p.i1 * this.p.i2 / (this.p.d / 100);
    }

    passo(dt) {
      const fpm = this.forca_por_metro();            // > 0: atração
      const gap_px = this._gap !== undefined ? this._gap : 200.0;
      const limite = fpm > 0 ? Math.min(38.0, gap_px / 2 - 8) : 38.0;
      const alvo = fpm ? -py.copysign(1, fpm) * Math.max(0.0, limite) * Math.tanh(Math.abs(fpm) / 3e-4) : 0.0;
      this.curva += (alvo - this.curva) * Math.min(1.0, dt * 3);
      this.f1 -= velocidade_px(this.p.i1) * dt;
      this.f2 -= velocidade_px(this.p.i2) * dt;
    }

    desenhar(tela) {
      fundo_padrao(tela);
      const W = tela.W, H = tela.H;
      const d = this.p.d / 100;
      const esc = W * 0.42 / 0.2;
      const cx = W / 2;
      const x1 = cx - d / 2 * esc, x2 = cx + d / 2 * esc;
      this._gap = x2 - x1;
      const topo = 60, base = H - 40;
      const meio = (topo + base) / 2, meia = (base - topo) / 2;
      const i1 = this.p.i1, i2 = this.p.i2;

      if (this.p.campo && i1 !== 0) {
        const s1 = i1 > 0 ? 1 : -1;
        for (const xc of [x1 - 70, x1 - 32, (x1 + x2) / 2, x2 + 30, x2 + 70]) {
          if (Math.abs(xc - x1) < 14 || Math.abs(xc - x2) < 14 || xc < 10 || xc > W - 10) {
            continue;
          }
          const dist = Math.abs(xc - x1) / esc;
          const sinal = xc > x1 ? -s1 : s1;          // corrente para cima: ⊗ à direita, ⊙ à esquerda
          const intens = Math.min(1.0, (Math.abs(i1) * K_FIO / Math.max(dist, 1e-3)) / 1e-4);
          simbolos_b(tela, xc - 20, topo + 10, xc + 20, base - 10, sinal,
            rgba(COR.teal, conforme_tema(0.2, 0.3) + 0.6 * intens), 40, 3 + 4 * intens);
        }
      }

      const borda_borne = conforme_tema(COR.linha, "#8A94A6");   // no claro, a borda da linha sumiria no branco

      const fio = (x0, desloc, fase, i, nome, lado) => {
        const pts = [];
        for (let k = 0; k < 25; k++) {
          const y = topo + (base - topo) * k / 24;
          pts.push([x0 + desloc * (1 - ((y - meio) / meia) ** 2), y]);
        }
        tela.polilinha(pts, "#C7834A", 4);
        for (const yy of [topo, base]) {
          tela.retangulo(x0 - 12, yy - (yy === topo ? 8 : 0), 24, 8, COR.sup2, borda_borne, 1);
        }
        if (i !== 0) {
          desenhar_cargas(tela, pts, fase, COR.ambar, 26);
        }
        const seta = i > 0 ? "↑" : (i < 0 ? "↓" : "");
        tela.texto(`${nome} = ${fmt(Math.abs(i), 1)} A ${seta}`, x0 + lado * 16, topo - 4,
          COR.ambar, 13, lado > 0 ? "left" : "right", "bottom", { mono: true, negrito: true });
        return pts[12];
      };

      const m1 = fio(x1, -this.curva, this.f1, i1, "i1", -1);
      const m2 = fio(x2, this.curva, this.f2, i2, "i2", 1);

      const fpm = this.forca_por_metro();
      if (Math.abs(fpm) > 1e-9) {
        const L = 22 + Math.min(60.0, 60 * Math.tanh(Math.abs(fpm) / 3e-4));
        const s = fpm > 0 ? 1 : -1;                 // atração: forças apontam uma para a outra
        // setas do lado de fora de cada fio, para não se cruzarem no meio
        for (const [[mx, my], lado] of [[m1, -1], [m2, 1]]) {
          const xi = mx + lado * 9, xo = mx + lado * (9 + L);
          const [a, b] = s > 0 ? [xo, xi] : [xi, xo];
          tela.linha(a, my, b, my, COR.fundo, 11);
          tela.seta(a, my, b, my, COR.verde, 3.5, 11);
          tela.texto("F", (xi + xo) / 2, my - 10, COR.verde, 14, "center", "bottom",
            { negrito: true, fundo: rgba(COR.fundo, 0.8) });
        }
        tela.texto(fpm > 0 ? "ATRAÇÃO" : "REPULSÃO", 14, 24, COR.verde, 14, { mono: true, negrito: true });
      }
      tela.texto(`d = ${fmt(this.p.d, 1)} cm`, cx, base + 22, COR.fraco, 12, "center", "middle", { mono: true });
      tela.texto("(curvatura exagerada)", W - 14, 24, COR.fraco, 11, "right", { mono: true });
    }

    medidas() {
      const i1 = this.p.i1, i2 = this.p.i2, d = this.p.d / 100;
      const fpm = this.forca_por_metro();
      const tipo = fpm > 0 ? "atração" : (fpm < 0 ? "repulsão" : "nenhuma");
      return [
        ["Campo do fio 1 no fio 2", fmt(K_FIO * Math.abs(i1) / d * 1e6, 2, "µT")],
        ["Campo do fio 2 no fio 1", fmt(K_FIO * Math.abs(i2) / d * 1e6, 2, "µT")],
        ["#Força", ""],
        ["Por metro de fio F/L", fmt_cient(Math.abs(fpm), 3, "N/m")],
        ["Em 1 m de fio", fmt(Math.abs(fpm) * 1e3, 3, "mN")],
        ["Tipo", tipo],
        ["Força no fio 1 = força no fio 2?", "sim (ação e reação)"],
      ];
    }
  }
  registrar_sim(FiosParalelos);


  // =====================================================================
  class ForcaMagnetica extends Simulacao {
    static id = "lorentz";

    PARTICULAS = {
      proton: ["Próton", 1, 1.0073],
      deuteron: ["Dêuteron", 1, 2.0136],
      alfa: ["Partícula alfa", 2, 4.0015],
      antiproton: ["Antipróton", -1, 1.0073],
      neutron: ["Nêutron", 0, 1.0087],
    };

    ALTURA = 0.5;  // altura do palco em metros

    _carga_massa() {
      const [nome, z, m_u] = this.PARTICULAS[this.p.part];
      return [nome, z * E_CARGA, m_u * U_MASSA];
    }

    reiniciar() {
      if (this.marcas === undefined) {
        this.marcas = [];
      }
      this.largura = this.largura !== undefined ? this.largura : 0.8;
      const [, q, m] = this._carga_massa();
      const B = this.p.B * 1e-3;
      this.vx = this.p.v * 1e5;
      const sinal = q * B > 0 ? 1 : -1;          // +1: curva para baixo no início
      if (this.p.regiao === "toda" && this.p.E === 0 && q !== 0 && B !== 0) {
        // começa no topo (ou no pé) de um círculo centrado no palco
        const R = m * this.vx / (Math.abs(q) * Math.abs(B));
        this.x = this.largura / 2;
        this.y = this.ALTURA / 2 + sinal * Math.min(R, this.ALTURA * 0.45);
        if (R > this.ALTURA * 0.45) {          // raio grande: entra pela esquerda
          [this.x, this.y] = [0.02, this.ALTURA / 2];
        }
      } else if (this.p.regiao === "metade") {
        this.x = 0.02;
        this.y = this.ALTURA * (sinal > 0 ? 0.78 : 0.22);
      } else {
        [this.x, this.y] = [0.02, this.ALTURA / 2];
      }
      this.vy = 0.0;
      this.rastro = [[this.x, this.y]];
      this.entrou = false;
    }

    acao(nome) {
      if (nome === "limpar") {
        this.marcas = [];
      }
    }

    _borda() {
      return this.largura * 0.4;
    }

    _no_campo(x) {
      return this.p.regiao === "toda" || x >= this._borda();
    }

    passo(dt) {
      const [, q, m] = this._carga_massa();
      const qm = q / m;
      const B = this.p.B * 1e-3;
      const E = this.p.E;
      const n = Math.min(2000, Math.max(1, Math.trunc(Math.ceil(dt / 5e-9))));
      const h = dt / n;
      for (let _ = 0; _ < n; _++) {
        if (this._no_campo(this.x)) {
          this.entrou = true;
          let vx = this.vx;
          let vy = this.vy + qm * E * h / 2;
          const t = qm * B * h / 2;
          const s = 2 * t / (1 + t * t);
          const vpx = vx + vy * t, vpy = vy - vx * t;
          [vx, vy] = [vx + vpy * s, vy - vpx * s];
          vy += qm * E * h / 2;
          [this.vx, this.vy] = [vx, vy];
        }
        const xa = this.x;
        this.x += this.vx * h;
        this.y += this.vy * h;
        // xa >= self._borda() > self.x  (comparação encadeada do Python)
        if (this.p.regiao === "metade" && this.entrou && xa >= this._borda() && this._borda() > this.x) {
          const nome = this.PARTICULAS[this.p.part][0];
          this.marcas.push([this.y, `${nome}, v=${fmt(this.p.v, 1)}`]);
          this.marcas = this.marcas.slice(-8);
          this.entrou = false;
        }
      }
      const ult = this.rastro[this.rastro.length - 1];
      if (Math.hypot(this.x - ult[0], this.y - ult[1]) > 0.003) {
        this.rastro.push([this.x, this.y]);
        if (this.rastro.length > 900) {     // num círculo fechado, o rastro antigo só se repete
          this.rastro.splice(0, 150);
        }
      }
      if (!(-0.05 < this.x && this.x < this.largura + 0.05 && -0.05 < this.y && this.y < this.ALTURA + 0.05)) {
        this.terminou = true;
      }
    }

    desenhar(tela) {
      const W = tela.W, H = tela.H;
      const esc = H / this.ALTURA;
      this.largura = W / esc;
      fundo_padrao(tela, 44);
      const B = this.p.B;
      const x0 = this.p.regiao === "toda" ? 0 : this._borda() * esc;
      tela.retangulo(x0, 0, W - x0, H, rgba(COR.teal, 0.04 + 0.06 * Math.abs(B) / 50));
      if (x0 > 0) {
        tela.linha(x0, 0, x0, H, COR.teal, 1.5, [6, 5]);
      }
      // símbolos do campo B
      const alfa = conforme_tema(0.15 + 0.6 * Math.abs(B) / 50, 0.25 + 0.65 * Math.abs(B) / 50);   // no branco, mais opaco
      const cor = rgba(COR.teal, alfa);
      const passo = 44;
      if (Math.abs(B) > 0.5) {
        const c = tela.ctx;
        const centros = [];
        const nj = py.int(py.div(H, passo)) + 1, ni = py.int(py.div(W - x0, passo)) + 1;
        for (let j = 0; j < nj; j++) {
          for (let i = 0; i < ni; i++) {
            centros.push([x0 + passo / 2 + i * passo, passo / 2 + j * passo]);
          }
        }
        c.beginPath();                      // um só traçado para todos os símbolos
        for (const [x, y] of centros) {
          c.moveTo(x + 6, y);
          c.arc(x, y, 6, 0, 2 * Math.PI);
          if (B < 0) {                      // ⊗ entrando na tela
            c.moveTo(x - 4, y - 4);
            c.lineTo(x + 4, y + 4);
            c.moveTo(x - 4, y + 4);
            c.lineTo(x + 4, y - 4);
          }
        }
        c.strokeStyle = cor;
        c.lineWidth = 1.3;
        c.stroke();
        if (B > 0) {                          // ⊙ saindo da tela
          c.beginPath();
          for (const [x, y] of centros) {
            c.moveTo(x + 1.8, y);
            c.arc(x, y, 1.8, 0, 2 * Math.PI);
          }
          c.fillStyle = cor;
          c.fill();
        }
      }
      const E = this.p.E;
      if (E > 0) {
        const corE = rgba(COR.ambar, conforme_tema(0.2 + 0.5 * E / 10000, 0.35 + 0.55 * E / 10000));
        let x = x0 + passo;
        while (x < W) {
          tela.seta(x, H - 20, x, 20, corE, 1.2, 8);
          x += passo * 2;
        }
      }

      // marcas do detector
      for (const [ym, rot] of this.marcas) {
        const Y = H - ym * esc;
        tela.linha(x0 - 10, Y, x0 + 10, Y, COR.roxo, 3);
        tela.texto(rot, x0 - 14, Y, COR.roxo, 11, "right", "middle", { mono: true });
      }

      // trajetória e partícula
      tela.polilinha(this.rastro.map(([x, y]) => [x * esc, H - y * esc]), rgba(COR.ambar, 0.7), 1.8);
      const [, q] = this._carga_massa();
      const X = this.x * esc, Y = H - this.y * esc;
      const corp = q > 0 ? COR.vermelho : (q < 0 ? COR.azul : COR.fraco);
      tela.circulo(X, Y, 7, corp, COR.texto, 1.5);
      if (this.p.vetores) {
        const v = Math.hypot(this.vx, this.vy);
        if (v > 0) {
          tela.seta(X, Y, X + this.vx / v * 55, Y - this.vy / v * 55, COR.texto, 2, { rotulo: "v" });
        }
        let Fx = 0.0, Fy = 0.0;
        if (this._no_campo(this.x)) {
          const Bt = B * 1e-3;
          Fx = q * (this.vy * Bt);
          Fy = q * (E - this.vx * Bt);
        }
        const F = Math.hypot(Fx, Fy);
        if (F > 0) {
          const ref = E_CARGA * 5e5 * 0.05;
          const L = 20 + 60 * Math.min(1.0, F / ref);
          tela.seta(X, Y, X + Fx / F * L, Y - Fy / F * L, COR.vermelho, 2.2, { rotulo: "F" });
        }
      }

      const txt = `B = ${py.fixo(Math.abs(B), 0)} mT ` +
        (B > 0 ? "(saindo da tela ⊙)" : (B < 0 ? "(entrando na tela ⊗)" : ""));
      tela.texto(txt, 14, 22, COR.teal, 13, { mono: true, negrito: true, fundo: rgba(COR.fundo, 0.8) });
      tela.linha(W - 20 - 0.1 * esc, H - 18, W - 20, H - 18, COR.fraco, 2);
      tela.texto("10 cm", W - 20 - 0.05 * esc, H - 24, COR.fraco, 11, "center", "bottom", { mono: true });
    }

    medidas() {
      const [nome, q, m] = this._carga_massa();
      const v = this.p.v * 1e5;
      const B = Math.abs(this.p.B) * 1e-3;
      const r = [["Partícula", nome],
        ["Carga q", fmt_cient(q, 3, "C")],
        ["Massa m", fmt_cient(m, 3, "kg")],
        ["Velocidade", fmt_cient(Math.hypot(this.vx, this.vy), 3, "m/s")]];
      if (q !== 0 && B > 0) {
        const R = m * v / (Math.abs(q) * B);
        const T = 2 * Math.PI * m / (Math.abs(q) * B);
        r.push(["#Previsto", ""],
          ["Força magnética |q|vB", fmt_cient(Math.abs(q) * v * B, 3, "N")],
          ["Raio R = mv/|q|B", fmt(R * 100, 2, "cm")],
          ["Período T = 2πm/|q|B", fmt(T * 1e6, 3, "µs")]);
      } else {
        r.push(["#Previsto", ""], ["Força magnética", "zero (sem carga ou sem B)"]);
      }
      if (this.p.E > 0 && B > 0) {
        r.push(["Força elétrica qE", fmt_cient(Math.abs(q) * this.p.E, 3, "N")],
          ["Velocidade que passa reto E/B", fmt_cient(this.p.E / B, 3, "m/s")]);
      }
      return r;
    }

    amostra() {
      return [this.vx / 1e5, this.vy / 1e5];
    }
  }
  registrar_sim(ForcaMagnetica);


  // o que outros módulos podem usar (como "from sims.magnetismo import ..." no Python)
  MODULOS.magnetismo = {
    MU0, K_FIO, B_TERRA, E_CARGA, U_MASSA,
    desenhar_bussolas, bussola_de_teste, simbolos_b, simbolo_fio,
  };
})();
