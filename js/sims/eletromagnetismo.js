// Eletromagnetismo: indução de Faraday-Lenz e gerador elétrico.
// Tradução linha a linha de sims/eletromagnetismo.py (mesmos nomes, mesma ordem). Os textos, os controles
// e o gráfico de cada simulação vêm de js/dados.js (gerado a partir do Python).
(function () {
  "use strict";

  // como "from .eletricidade import desenhar_cargas, velocidade_px" no Python
  // (consultado na hora da chamada: eletricidade.js é carregado antes deste arquivo)
  function desenhar_cargas(...a) { return MODULOS.eletricidade.desenhar_cargas(...a); }
  function velocidade_px(i) { return MODULOS.eletricidade.velocidade_px(i); }


  // =====================================================================
  class Inducao extends Simulacao {
    static id = "inducao";

    RAIO = 0.06;          // raio da bobina (m)
    A_EF = 0.10;          // alcance efetivo do campo do ímã (m)
    R_BOBINA = 2.0;       // resistência da bobina + galvanômetro (Ω)
    LARG = 1.6;           // largura visível (m)
    IMA = 0.18;           // comprimento do ímã (m)

    reiniciar() {
      this.xm = -0.45;
      this.arrastando = false;
      this.phi_ant = this.fluxo();
      this.eps = 0.0;
      this.v_ima = 0.0;
      this.xm_ant = this.xm;
      this._avancou = false;
    }

    fluxo() {
      const d = this.xm / this.A_EF;
      const sinal = this.p.polo === "N" ? 1 : -1;
      const area = Math.PI * this.RAIO ** 2;
      return sinal * this.p.N * this.p.B0 * area / (1 + d * d) ** 1.5;
    }

    passo(dt) {
      if (dt <= 0) return;
      if (this.p.modo === "oscila" && !this.arrastando) {
        this.xm = 0.45 * Math.sin(2 * Math.PI * this.p.f * (this.t + dt));
      }
      const phi = this.fluxo();
      const bruto = -(phi - this.phi_ant) / dt;
      const v_bruta = (this.xm - this.xm_ant) / dt;
      const k = Math.min(1.0, dt / 0.05);
      this.eps += (bruto - this.eps) * k;
      this.v_ima += (v_bruta - this.v_ima) * k;
      this.phi_ant = phi;
      this.xm_ant = this.xm;
      this._avancou = true;
    }

    ao_mudar(nome) {
      if (["N", "B0", "polo"].includes(nome)) {
        this.phi_ant = this.fluxo();   // mudar o ímã "na mão" não conta como indução
      }
    }

    escala_eps() {
      return Math.max(this.p.N * this.p.B0 * Math.PI * this.RAIO ** 2 * 8.6 * 2.0, 1e-6);
    }

    desenhar(tela) {
      // quadro sem passo de tempo (pausado ou velocidade 0): o ímã arrastado agora não induz nada;
      // sem isso, ao continuar, todo o deslocamento cairia num único passo e ε daria um salto falso
      if (!this._avancou) {
        this.phi_ant = this.fluxo();
        this.xm_ant = this.xm;
      }
      this._avancou = false;
      fundo_padrao(tela);
      const W = tela.W, H = tela.H;
      const esc = W / this.LARG;
      const cx = W * 0.5;
      const ey = H * 0.36;
      this._geo = [esc, cx, ey];
      const c = tela.ctx;
      const ry = this.RAIO * esc * 1.6;
      const rx = ry * 0.32;
      const n_vis = Math.max(1, Math.min(py.int(this.p.N), 12));
      const passo = Math.min(9.0, 90.0 / n_vis);
      const xs = [];
      for (let k = 0; k < n_vis; k++) xs.push(cx + (k - (n_vis - 1) / 2) * passo);

      // metade de trás das espiras
      c.beginPath();
      for (const x of xs) {
        c.moveTo(x, ey - ry);
        c.ellipse(x, ey, rx, ry, 0, -Math.PI / 2, Math.PI / 2, true);
      }
      c.strokeStyle = misturar(COR.ambar, COR.fundo, conforme_tema(0.55, 0.42));   // no claro, 0,55 some
      c.lineWidth = 2.5;
      c.stroke();

      // ímã
      const X = cx + this.xm * esc;
      const comp = this.IMA * esc;
      const alt = ry * 0.9;
      const norte_direita = this.p.polo === "N";
      const [cor_dir, cor_esq] = norte_direita ? [COR.vermelho, COR.azul] : [COR.azul, COR.vermelho];
      tela.retangulo(X - comp / 2, ey - alt / 2, comp / 2, alt, cor_esq);
      tela.retangulo(X, ey - alt / 2, comp / 2, alt, cor_dir);
      tela.retangulo(X - comp / 2, ey - alt / 2, comp, alt, null, this.arrastando ? COR.texto : COR.linha, 2);
      tela.texto(norte_direita ? "N" : "S", X + comp / 4, ey, COR.fundo, 18, "center", "middle", { negrito: true });
      tela.texto(norte_direita ? "S" : "N", X - comp / 4, ey, COR.fundo, 18, "center", "middle", { negrito: true });

      // metade da frente das espiras, com o sentido da corrente
      c.beginPath();
      for (const x of xs) {
        c.moveTo(x, ey + ry);
        c.ellipse(x, ey, rx, ry, 0, Math.PI / 2, 3 * Math.PI / 2 - 2 * Math.PI, true);
      }
      c.strokeStyle = COR.ambar;
      c.lineWidth = 2.5;
      c.stroke();
      const intens = Math.min(1.0, Math.abs(this.eps) / this.escala_eps());
      if (intens > 0.03) {
        // opacidade mínima maior no claro: cor translúcida sobre o branco fica apagada demais
        const [a0, a1] = conforme_tema([0.4, 0.6], [0.55, 0.45]);
        const sobe = this.eps < 0;   // dΦ/dt > 0 → corrente sobe na frente da bobina
        for (const x of [xs[0], xs[xs.length - 1]]) {
          const xa = x + rx;
          const [y1, y2] = sobe ? [ey + 22, ey - 22] : [ey - 22, ey + 22];
          tela.seta(xa + 10, y1, xa + 10, y2, rgba(COR.verde, a0 + a1 * intens), 2.5, 9);
        }
        const [esq, dir_] = this.eps < 0 ? ["N", "S"] : ["S", "N"];
        for (const [txt, xx] of [[esq, xs[0] - rx - 22], [dir_, xs[xs.length - 1] + rx + 22]]) {
          const cor = txt === "N" ? COR.vermelho : COR.azul;
          tela.texto(txt, xx, ey - ry - 12, rgba(cor, a0 + a1 * intens), 18, "center", "middle", { negrito: true });
        }
      }

      // fios até o galvanômetro
      const gx = cx, gy = H * 0.80;
      const r_g = Math.min(70.0, H * 0.14);
      tela.polilinha([[xs[0], ey + ry], [xs[0] - 30, ey + ry + 20], [gx - r_g - 30, gy], [gx - r_g, gy]],
        COR.fraco, 2);
      const xn = xs[xs.length - 1];
      tela.polilinha([[xn, ey + ry], [xn + 30, ey + ry + 20], [gx + r_g + 30, gy], [gx + r_g, gy]],
        COR.fraco, 2);
      // galvanômetro
      // no claro o mostrador (branco) quase some no fundo: a borda precisa ser mais escura
      tela.circulo(gx, gy, r_g, COR.superficie, conforme_tema(COR.linha, "#AEB7C3"), 2);
      for (let k = -5; k < 6; k++) {
        const a = py.radians(-90 + k * 12);
        const r1 = r_g * (py.mod(k, 5) ? 0.72 : 0.62);
        tela.linha(gx + r1 * Math.cos(a), gy + r1 * Math.sin(a), gx + r_g * 0.85 * Math.cos(a),
          gy + r_g * 0.85 * Math.sin(a), COR.fraco, 1.5);
      }
      const frac = Math.max(-1.0, Math.min(1.0, this.eps / this.escala_eps()));
      const a = py.radians(-90 + 60 * frac);
      tela.linha(gx, gy, gx + r_g * 0.8 * Math.cos(a), gy + r_g * 0.8 * Math.sin(a), COR.vermelho, 2.5);
      tela.circulo(gx, gy, 4, COR.texto);
      tela.texto("galvanômetro", gx, gy + r_g * 0.45, COR.fraco, 11, "center", "middle", { mono: true });
      tela.texto("0", gx, gy - r_g * 0.95, COR.fraco, 11, "center", "bottom", { mono: true });

      tela.texto(`Φ = ${fmt(this.fluxo() * 1e3, 2)} mWb`, 16, 24, COR.teal, 14, { mono: true, negrito: true });
      tela.texto(`ε = ${fmt(this.eps, 3)} V`, 16, 46, COR.ambar, 14, { mono: true, negrito: true });
    }

    ponteiro(tipo, x, y) {
      if (this._geo === undefined) return;
      const [esc, cx, ey] = this._geo;
      const X = cx + this.xm * esc;
      const dentro = Math.abs(x - X) < this.IMA * esc / 2 + 10 && Math.abs(y - ey) < 50;
      if (tipo === "baixo" && dentro) {
        this.arrastando = true;
        this.cursor = "grabbing";
        this._dx = x - X;
        if (this.p.modo !== "mouse") {
          this.definir("modo", "mouse");
        }
      } else if (tipo === "move") {
        if (this.arrastando) {
          this.xm = Math.max(-0.75, Math.min(0.75, (x - this._dx - cx) / esc));
        } else {
          this.cursor = dentro ? "grab" : "default";
        }
      } else if (tipo === "cima" && this.arrastando) {
        this.arrastando = false;
        this.cursor = "grab";
      }
    }

    medidas() {
      const i = this.eps / this.R_BOBINA;
      let sentido;
      if (Math.abs(this.eps) < 1e-3) {
        sentido = "sem corrente";
      } else {
        sentido = this.eps < 0 ? "anti-horário" : "horário";
        sentido += " (visto do lado esquerdo)";
      }
      return [
        ["Posição do ímã", fmt(this.xm * 100, 1, "cm")],
        ["Velocidade do ímã", fmt(this.v_ima, 2, "m/s")],
        ["Fluxo total N·Φ", fmt(this.fluxo() * 1e3, 2, "mWb")],
        ["Tensão induzida ε", fmt(this.eps, 3, "V")],
        ["Corrente (R = 2 Ω)", fmt(i * 1e3, 1, "mA")],
        ["Sentido da corrente", sentido],
      ];
    }

    amostra() {
      return [this.fluxo() * 1e3, this.eps];
    }
  }
  registrar_sim(Inducao);


  // =====================================================================
  class Gerador extends Simulacao {
    static id = "gerador";

    A_ESP = 0.20;      // altura da espira (lados ativos), m
    B_ESP = 0.12;      // largura da espira, m
    R_LAMP = 10.0;     // resistência da lâmpada, Ω
    R_ANEL = 0.02;     // raio dos anéis, m

    reiniciar() {
      this.theta = 0.0;
      this.fase = 0.0;
    }

    area_esp() {
      return this.A_ESP * this.B_ESP;
    }

    omega() {
      return 2 * Math.PI * this.p.f;
    }

    eps_max() {
      return this.p.N * this.p.B * this.area_esp() * this.omega();
    }

    fluxo() {
      return this.p.N * this.p.B * this.area_esp() * Math.cos(this.theta);
    }

    eps() {
      return this.eps_max() * Math.sin(this.theta);
    }

    /** Tensão na lâmpada: ε com anéis; |ε| com comutador. */
    tensao() {
      const e = this.eps();
      return this.p.saida === "ca" ? e : Math.abs(e);
    }

    passo(dt) {
      this.theta = py.mod(this.theta + this.omega() * dt, 2 * Math.PI);
      this.fase += velocidade_px(this.tensao()) * dt;
    }

    desenhar(tela) {
      fundo_padrao(tela);
      const W = tela.W, H = tela.H;
      const ca = this.p.saida === "ca";
      const Xl = W * 0.81;                                  // coluna da lâmpada
      const dxc = Math.min(70.0, W * 0.12);
      const Xc1 = Xl - dxc, Xc2 = Xl + dxc;
      const estreito = W < 600;
      const esc = Math.max(40.0, Math.min((Xc1 - 28) / 0.37, (H - 80) / 0.36));   // 30 px embaixo para as leituras
      const cx = 14 + 0.185 * esc, cy = 34 + 0.15 * esc;

      function P(x, y, z) {                                // projeção oblíqua: z (para o observador) desce à esquerda
        return [cx + (x - 0.3 * z) * esc, cy - (y - 0.25 * z) * esc];
      }

      // ----- polos do ímã -----
      function caixa(x0, x1, cor, letra) {
        const y0 = -0.11, y1 = 0.11, z0 = -0.07, z1 = 0.07;
        const lado = [P(x1, y0, z1), P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1)];
        const topo = [P(x0, y1, z1), P(x1, y1, z1), P(x1, y1, z0), P(x0, y1, z0)];
        const frente = [P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)];
        // face lateral na sombra: no claro, misturar com o fundo a clarearia (e a caixa perderia o volume)
        const [sombra, f_sombra] = conforme_tema([COR.fundo, 0.45], [COR.texto, 0.35]);
        tela.polilinha(lado, COR.linha, 1, true, misturar(cor, sombra, f_sombra));
        tela.polilinha(topo, COR.linha, 1, true, misturar(cor, "#FFFFFF", 0.25));
        tela.polilinha(frente, COR.linha, 1, true, cor);
        const [fx, fy] = P((x0 + x1) / 2, 0, z1);
        tela.texto(letra, fx, fy, COR.fundo, py.int(Math.max(14, 0.05 * esc)), "center", "middle", { negrito: true });
      }

      caixa(-0.16, -0.09, COR.vermelho, "N");
      caixa(0.09, 0.16, COR.azul, "S");
      const cor_campo = rgba(COR.teal, conforme_tema(0.45, 0.65));   // no branco, 0,45 deixa as linhas de B fracas
      for (const y of [-0.07, -0.035, 0.0, 0.035, 0.07]) {
        const [[x1, y1], [x2, y2]] = [P(-0.07, y, 0), P(0.068, y, 0)];
        tela.seta(x1, y1, x2, y2, cor_campo, 1.4, 7);
      }
      const [bx, by] = P(-0.07, 0.07, 0);
      tela.texto("B", bx - 4, by, COR.teal, 14, "right", "middle", { negrito: true, fundo: rgba(COR.fundo, 0.85) });

      // ----- eixo e seta de rotação -----
      const [[ex1, ey1], [ex2, ey2]] = [P(0, 0.13, 0), P(0, -0.18, 0)];
      tela.linha(ex1, ey1, ex2, ey2, "#5A6270", 5);
      const angs = [];
      for (let k = 0; k < 26; k++) angs.push(-0.3 + 0.1 * k);
      const rot = angs.map(a => P(0.045 * Math.cos(a), 0.135, 0.045 * Math.sin(a)));
      tela.polilinha(rot.slice(0, -1), COR.texto, 1.6);
      const nr = rot.length;
      tela.seta(rot[nr - 3][0], rot[nr - 3][1], rot[nr - 1][0], rot[nr - 1][1], COR.texto, 1.6, 8);
      tela.texto("ω", rot[0][0] + 8, rot[0][1], COR.texto, 14, "left", "middle", { negrito: true });

      // ----- espira (normal n = (cos θ, 0, sen θ)) -----
      const th = this.theta;
      const hb = this.B_ESP / 2, ha = this.A_ESP / 2, d = 0.01;
      const wx = -Math.sin(th), wz = Math.cos(th);

      function Q(s, y) {
        return P(s * wx, y, s * wz);
      }

      const quadro = [Q(-hb, -ha), Q(-hb, ha), Q(hb, ha), Q(hb, -ha)];
      tela.polilinha(quadro, null, 1, true, rgba(COR.teal, 0.06 + 0.22 * Math.abs(Math.cos(th))));
      const r = this.R_ANEL;
      const y_aneis = ca ? [-0.135, -0.165] : [-0.15, -0.15];
      const cor_fio = COR.ambar;
      for (const [s, ya] of [[d, y_aneis[0]], [-d, y_aneis[1]]]) {
        const [[lx1, ly1], [lx2, ly2]] = [Q(s, -ha), Q(s, ya)];
        tela.linha(lx1, ly1, lx2, ly2, cor_fio, 2);
      }
      tela.polilinha([Q(-d, -ha), Q(-hb, -ha), Q(-hb, ha), Q(hb, ha), Q(hb, -ha), Q(d, -ha)], cor_fio, 3.5);
      const perto = wz >= 0 ? hb : -hb;                 // lado mais próximo do observador, mais forte
      const [[px1, py1], [px2, py2]] = [Q(perto, ha), Q(perto, -ha)];
      // destaque = mais contraste com o fundo: mais claro no escuro, mais escuro no claro
      const [realce, f_realce] = conforme_tema(["#FFFFFF", 0.3], ["#000000", 0.2]);
      tela.linha(px1, py1, px2, py2, misturar(cor_fio, realce, f_realce), 4.5);

      const em = this.eps_max();
      const e = this.eps();
      const k = em > 0 ? Math.abs(e) / em : 0.0;
      if (k > 0.08) {
        const [a0, a1] = conforme_tema([0.35, 0.65], [0.5, 0.5]);   // mais opaca no claro
        for (const s of [hb, -hb]) {
          const desce = (e > 0) === (s > 0);             // ε > 0: corrente desce no lado +w e sobe no −w
          const fora = Q(s, 0)[0] >= cx ? 12 : -12;
          const [[sx1, sy1], [sx2, sy2]] = [Q(s, desce ? 0.04 : -0.04), Q(s, desce ? -0.04 : 0.04)];
          tela.seta(sx1 + fora, sy1, sx2 + fora, sy2, rgba(COR.verde, a0 + a1 * k), 2.5, 9);
        }
      }

      // ----- anéis / comutador e escovas -----
      function anel(y, a0, a1, cor, larg = 5) {
        const n = Math.max(4, py.int((a1 - a0) / 0.2));
        const pts = [];
        for (let j = 0; j < n + 1; j++) {
          pts.push(P(r * Math.cos(a0 + (a1 - a0) * j / n), y, r * Math.sin(a0 + (a1 - a0) * j / n)));
        }
        tela.polilinha(pts, cor, larg);
      }

      // cobre um pouco mais escuro no claro, para o anel (e a metade clara do comutador) não sumir no branco
      const [cobre, cobre2] = conforme_tema(["#C7834A", "#E0A36E"], ["#B87338", "#D6955A"]);
      if (ca) {
        for (const y of y_aneis) {
          anel(y, 0, 2 * Math.PI, cobre);
        }
      } else {
        const g = 0.22;
        anel(y_aneis[0], th - Math.PI + g, th - g, cobre);
        anel(y_aneis[0], th + g, th + Math.PI - g, cobre2);
      }
      const Xdir = P(r, 0, 0)[0] + 3;
      const Xesq = P(-r, 0, 0)[0] - 3;
      const Y1 = P(0, y_aneis[0], 0)[1], Y2 = P(0, y_aneis[1], 0)[1];
      const escova = "#5A6270";
      tela.retangulo(Xdir, Y1 - 4, 14, 8, escova);
      if (ca) {
        tela.retangulo(Xdir, Y2 - 4, 14, 8, escova);
      } else {
        tela.retangulo(Xesq - 14, Y1 - 4, 14, 8, escova);
      }

      // ----- circuito externo e lâmpada -----
      const R = Math.min(24.0, dxc * 0.5);
      // a lâmpada fica acima do nível das escovas; a vista de cima encolhe se faltar altura
      const s_ins = Math.max(48.0, Math.min(96.0, 2 * dxc + 16, Y1 - 50 - 2.45 * R));
      const Yl = this.p.vista ? (8 + s_ins + 16 + 10 + R) : Math.max(30 + R, Math.min(H * 0.16, Y1 - 30 - 1.45 * R));
      const Yterm = Yl + R * 1.45;
      const XtL = Xl - R * 0.5, XtR = Xl + R * 0.5;
      let caminho;
      if (ca) {
        caminho = [[Xdir + 14, Y1], [Xc1, Y1], [Xc1, Yterm], [XtL, Yterm], [XtR, Yterm], [Xc2, Yterm],
          [Xc2, Y2], [Xdir + 14, Y2]];
      } else {
        // com o comutador, a corrente sai sempre pela escova da esquerda
        const Ybot = cy + 0.20 * esc;
        const Xrota = Xesq - 14 - 0.02 * esc;
        caminho = [[Xesq - 14, Y1], [Xrota, Y1], [Xrota, Ybot], [Xc2, Ybot], [Xc2, Yterm], [XtR, Yterm],
          [XtL, Yterm], [Xc1, Yterm], [Xc1, Y1], [Xdir + 14, Y1]];
      }
      tela.polilinha(caminho, COR.fraco, 2);
      const U = this.tensao();
      desenhar_cargas(tela, caminho, this.fase, COR.ambar, 24);

      const brilho = Math.min(1.0, Math.abs(U) / 4.0);
      // no claro: vidro apagado claro (cinza-escuro pesaria no branco), luz mais saturada e halo mais
      // opaco (o amarelo pálido some no fundo branco), filamento aceso alaranjado para aparecer no vidro
      const [halo, ganho, vidro0, vidro1, fil1] = conforme_tema(["#FFD27A", 1.0, "#3A3F48", "#FFE7A8", "#FFF4D6"],
        ["#FFB52E", 1.5, "#E3E7ED", "#FFDA6B", "#D96A00"]);
      if (brilho > 0.02) {
        for (const [fator, alfa] of [[2.6, 0.10], [1.9, 0.18], [1.35, 0.30]]) {
          tela.circulo(Xl, Yl, R * (1 + (fator - 1) * brilho), rgba(halo, alfa * ganho * brilho));
        }
      }
      tela.circulo(Xl, Yl, R, rgba(misturar(vidro0, vidro1, brilho), 0.92), COR.fraco, 1.5);
      tela.polilinha([[Xl - R * 0.4, Yl + R * 0.8], [Xl - R * 0.3, Yl], [Xl - R * 0.15, Yl - R * 0.3], [Xl, Yl],
        [Xl + R * 0.15, Yl - R * 0.3], [Xl + R * 0.3, Yl], [Xl + R * 0.4, Yl + R * 0.8]],
      misturar(COR.fraco, fil1, brilho), 1.5);
      tela.retangulo(Xl - R * 0.5, Yl + R * 0.8, R, Yterm - Yl - R * 0.8 + 3, "#6B7280", COR.linha, 1);

      if (this.p.vista) {
        this._vista_de_cima(tela, Xl - s_ins / 2, 8, s_ins, th);
      }

      let modo;
      if (estreito) {
        modo = ca ? "CA: anéis coletores" : "CC: comutador";
      } else {
        modo = ca ? "anéis coletores → corrente alternada" : "comutador → corrente contínua pulsante";
      }
      tela.texto(modo, 16, 22, COR.fraco, 12, { mono: true });
      // faixa de leituras embaixo: bobina à esquerda, lâmpada à direita
      const yb = H - 13;
      const esq = estreito ? `ε = ${fmt(e, 2)} V` : `ε = ${fmt(e, 2)} V    N·Φ = ${fmt(this.fluxo() * 1e3, 1)} mWb`;
      tela.texto(esq, 16, yb, COR.ambar, 13, { mono: true, negrito: true });
      const i_ma = fmt(U / this.R_LAMP * 1e3, 0);
      const dir_ = estreito ? `U = ${fmt(U, 2)} V` : `lâmpada 10 Ω:  U = ${fmt(U, 2)} V   i = ${i_ma} mA`;
      tela.texto(dir_, W - 14, yb, COR.texto, 13, "right", { mono: true });
    }

    _vista_de_cima(tela, x0, y0, s, th) {
      tela.retangulo(x0, y0, s, s + 16, rgba(COR.superficie, 0.94), COR.linha, 1, { raio: 3 });
      const ix = x0 + s / 2, iy = y0 + 8 + s / 2, r = (s - 16) * 0.36;
      tela.retangulo(x0 + 3, iy - r, 5, 2 * r, COR.vermelho);
      tela.retangulo(x0 + s - 8, iy - r, 5, 2 * r, COR.azul);
      for (const dy of [-0.7, 0.0, 0.7]) {
        tela.seta(x0 + 11, iy + dy * r, x0 + s - 11, iy + dy * r, rgba(COR.teal, conforme_tema(0.4, 0.6)),
          1.1, 5);
      }
      // vista de cima: x para a direita, z (para o observador) para baixo
      tela.linha(ix + r * Math.sin(th), iy - r * Math.cos(th), ix - r * Math.sin(th), iy + r * Math.cos(th),
        COR.ambar, 3.5);
      const nx = Math.cos(th), ny = Math.sin(th);
      tela.seta(ix, iy, ix + r * 1.05 * nx, iy + r * 1.05 * ny, COR.texto, 1.8, 7);
      // rótulo ao lado da seta (perpendicular), para não encostar no texto do ângulo
      tela.texto("n", ix + r * 0.6 * nx - 9 * ny, iy + r * 0.6 * ny + 9 * nx, COR.texto, 11, "center",
        "middle", { mono: true, negrito: true });
      tela.texto("vista de cima", ix, y0 + 9, COR.fraco, 10, "center", "middle", { mono: true });
      tela.texto(`θ = ${fmt(py.degrees(th), 0, "°")}`, ix, y0 + s + 7, COR.texto, 11, "center", "middle", { mono: true });
    }

    medidas() {
      const em = this.eps_max();
      const U = this.tensao();
      const ca = this.p.saida === "ca";
      let r = [["Ângulo θ = ω·t", fmt(py.degrees(this.theta), 0, "°")],
        ["Velocidade angular ω = 2πf", fmt(this.omega(), 2, "rad/s")],
        ["Área da espira A", fmt(this.area_esp() * 1e4, 0, "cm²")],
        ["Fluxo total N·B·A·cos θ", fmt(this.fluxo() * 1e3, 1, "mWb")],
        ["Tensão induzida ε", fmt(this.eps(), 3, "V")],
        ["#Valores característicos", ""],
        ["ε máxima = N·B·A·ω", fmt(em, 3, "V")]];
      if (ca) {
        r.push(["ε eficaz = εmáx/√2", fmt(em / Math.sqrt(2), 3, "V")]);
      } else {
        r.push(["U média = 2·εmáx/π", fmt(2 * em / Math.PI, 3, "V")]);
      }
      r = r.concat([["Período T = 1/f", fmt(1 / this.p.f, 2, "s")],
        ["#Na lâmpada (R = 10 Ω)", ""],
        ["Tensão U", fmt(U, 3, "V")],
        ["Corrente i", fmt(U / this.R_LAMP * 1e3, 1, "mA")],
        ["Potência P = U²/R", fmt(U * U / this.R_LAMP * 1e3, 1, "mW")],
        ["Sentido da corrente", ca ? "troca a cada meia volta" : "sempre o mesmo"]]);
      return r;
    }

    amostra() {
      return [this.fluxo() * 1e3, this.tensao()];
    }
  }
  registrar_sim(Gerador);


  MODULOS.eletromagnetismo = {};
})();
