// Gráfico de séries temporais desenhado na Tela (eixo x = tempo da simulação).
// Tradução de nucleo/grafico.py.
"use strict";

/** Escolhe um passo de marcação 1, 2 ou 5 × 10^n. */
function passo_bonito(intervalo, alvo = 5) {
  if (intervalo <= 0 || !Number.isFinite(intervalo)) return 1.0;
  const bruto = intervalo / alvo;
  const mag = Math.pow(10, Math.floor(Math.log10(bruto)));
  for (const m of [1, 2, 5, 10]) {
    if (bruto <= m * mag) return m * mag;
  }
  return 10 * mag;
}

function casas_para(passo) {
  return Math.max(0, -Math.trunc(Math.floor(Math.log10(passo) + 1e-9)));
}

class Grafico {
  constructor() {
    this.cfg = null;
    this.limpar();
  }

  configurar(cfg) {
    this.cfg = cfg;
    this.limpar();
  }

  limpar() {
    const n = this.cfg ? this.cfg.series.length : 0;
    this.ts = [];
    this.ys = [];
    for (let i = 0; i < n; i++) this.ys.push([]);
    this.dt_min = 0.0;
  }

  adicionar(t, valores, janela) {
    if (!this.cfg || valores === null || valores === undefined) return;
    if (this.ts.length && t - this.ts[this.ts.length - 1] < this.dt_min) return;
    this.ts.push(t);
    const n = Math.min(this.ys.length, valores.length);
    for (let i = 0; i < n; i++) this.ys[i].push(valores[i]);
    if (janela) {
      this.dt_min = janela / 600.0;
      // descarta o que já saiu da janela (em blocos, para não fatiar toda hora)
      if (this.ts.length > 50 && this.ts[49] < t - janela) {
        let corte = 0;
        while (corte < this.ts.length && this.ts[corte] < t - janela) corte += 1;
        this.ts = this.ts.slice(corte);
        this.ys = this.ys.map(lista => lista.slice(corte));
      }
    }
    if (this.ts.length > Grafico.MAX_PONTOS) {
      // dizima: mantém um ponto a cada dois e dobra o intervalo mínimo
      this.ts = this.ts.filter((_, i) => i % 2 === 0);
      this.ys = this.ys.map(lista => lista.filter((_, i) => i % 2 === 0));
      this.dt_min = Math.max(this.dt_min * 2, (this.ts[this.ts.length - 1] - this.ts[0]) / Grafico.MAX_PONTOS);
    }
  }

  static _faixa(listas, ts, t0, fixo) {
    let ymin = Infinity, ymax = -Infinity;
    for (const lista of listas) {
      const n = Math.min(ts.length, lista.length);
      for (let i = 0; i < n; i++) {
        const t = ts[i], v = lista[i];
        if (v === null || v === undefined || t < t0) continue;
        if (v < ymin) ymin = v;
        if (v > ymax) ymax = v;
      }
    }
    if (fixo) {
      ymin = Math.min(ymin, fixo[0]);
      ymax = Math.max(ymax, fixo[1]);
    }
    if (!Number.isFinite(ymin)) {
      ymin = -1.0;
      ymax = 1.0;
    }
    if (ymax - ymin < 1e-12) {
      const m = Math.max(Math.abs(ymax), 1e-3) * 0.1;
      ymin = ymin - m;
      ymax = ymax + m;
    }
    const p = passo_bonito(ymax - ymin, 4);
    return [Math.floor(ymin / p - 1e-9) * p, Math.ceil(ymax / p + 1e-9) * p, p];
  }

  desenhar(tela, t_atual, janela, unidade_tempo = ["s", 1.0]) {
    tela.limpar(COR.superficie);
    if (!this.cfg) return;
    // as cores das séries foram definidas na classe da simulação, com a paleta da época:
    // cor_atual() traduz para o tema que está valendo agora
    const series = this.cfg.series.map(s => [s[0], cor_atual(s[1]), s.length > 2 ? s[2] : 1]);
    const tem2 = series.some(s => s[2] === 2);
    const W = tela.W, H = tela.H;
    let esq = 58, dir_ = tem2 ? 58 : 14, topo = 30, base = 30;
    const legenda = Grafico._legenda(tela, series, esq, W);
    topo += 16 * (legenda.length ? legenda[legenda.length - 1][1] : 0);  // legenda em mais de uma linha
    const larg = W - esq - dir_, alt = H - topo - base;
    if (larg < 20 || alt < 20) return;
    const [nome_t, fator_t] = unidade_tempo;

    // faixa de tempo
    let t0, t1;
    if (janela) {
      t1 = Math.max(t_atual, janela);
      t0 = t1 - janela;
    } else {
      t0 = 0.0;
      t1 = Math.max(t_atual, 1e-12);
      if (this.ts.length) t1 = Math.max(t1, this.ts[this.ts.length - 1]);
      if (t1 <= 0) t1 = 1.0;
    }

    // faixas verticais (eixo 1 à esquerda, eixo 2 à direita)
    const faixas = {};
    for (const eixo of [1, 2]) {
      const listas = [];
      series.forEach((s, i) => { if (s[2] === eixo && i < this.ys.length) listas.push(this.ys[i]); });
      if (listas.length) {
        const fixo = this.cfg[eixo === 1 ? "y_fixo" : "y2_fixo"];
        faixas[eixo] = Grafico._faixa(listas, this.ts, t0, fixo);
      }
    }

    const X = t => esq + (t - t0) / (t1 - t0) * larg;
    const Y = (v, eixo = 1) => {
      const [a, b] = faixas[eixo];
      return topo + (b - v) / (b - a) * alt;
    };

    const c = tela.ctx;
    // grade e marcações
    if (1 in faixas) {
      const [ymin, ymax, py_] = faixas[1];
      const cy = casas_para(py_);
      let v = ymin;
      while (v <= ymax + py_ * 0.5) {
        const y = Y(v);
        tela.linha(esq, y, esq + larg, y, COR.linha, 1);
        tela.texto(fmt(v, cy), esq - 6, y, COR.fraco, 11, "right", "middle", { mono: true });
        v += py_;
      }
      if (ymin < 0 && 0 < ymax) tela.linha(esq, Y(0), esq + larg, Y(0), COR.fraco, 1);
    }
    if (2 in faixas) {
      const [ymin2, ymax2, py2] = faixas[2];
      const cor2 = series.find(s => s[2] === 2)[1];
      const cy2 = casas_para(py2);
      let v = ymin2;
      while (v <= ymax2 + py2 * 0.5) {
        const y = Y(v, 2);
        tela.linha(esq + larg, y, esq + larg + 4, y, cor2, 1);
        tela.texto(fmt(v, cy2), esq + larg + 7, y, cor2, 11, "left", "middle", { mono: true });
        v += py2;
      }
      tela.linha(esq + larg, topo, esq + larg, topo + alt, cor2, 1);
    }
    const px = passo_bonito((t1 - t0) * fator_t, 6) / fator_t;
    const cx = casas_para(px * fator_t);
    let t = Math.ceil(t0 / px - 1e-9) * px;
    while (t <= t1 + 1e-12 * Math.max(1.0, Math.abs(t1))) {
      const x = X(t);
      tela.linha(x, topo, x, topo + alt, COR.linha, 1);
      tela.texto(fmt(t * fator_t, cx), x, topo + alt + 6, COR.fraco, 11, "center", "top", { mono: true });
      t += px;
    }
    tela.texto(`t (${nome_t})`, esq + larg, topo + alt + 19, COR.fraco, 11, "right", "top", { mono: true });

    // curvas (com recorte na área do gráfico)
    tela.salvar();
    tela.recortar(esq, topo - 2, larg, alt + 4);
    const n = this.ts.length;
    const salto = Math.max(1, py.div(n, 700));
    series.forEach((s, k) => {
      if (k >= this.ys.length) return;
      const [, cor, eixo] = s;
      const lista = this.ys[k];
      c.beginPath();
      let aberto = false;
      for (let i = 0; i < n; i += salto) {
        const tv = this.ts[i];
        const val = lista[i];
        if (val === null || val === undefined || tv < t0 - (t1 - t0) * 0.01) {
          aberto = false;
          continue;
        }
        const x = X(tv), y = Y(val, eixo);
        if (aberto) {
          c.lineTo(x, y);
        } else {
          c.moveTo(x, y);
          aberto = true;
        }
      }
      const ult = lista[lista.length - 1];
      if (n && salto > 1 && ult !== null && ult !== undefined) c.lineTo(X(this.ts[n - 1]), Y(ult, eixo));
      c.strokeStyle = cor;
      c.lineWidth = 2;
      c.lineJoin = "round";
      c.stroke();
    });
    tela.restaurar();

    // legenda
    for (const [x, lin, rot, cor] of legenda) {
      const y = 14 + 16 * lin;
      tela.linha(x, y, x + 16, y, cor, 3);
      tela.texto(rot, x + 22, y, COR.texto, 12, "left", "middle");
    }
  }

  /** Posições da legenda: [[x, linha, rótulo, cor]]. Tudo numa linha quando cabe; se um rótulo
   *  passaria da borda direita, ele vai para a linha de baixo (e, se nem assim couber, o
   *  "(eixo à direita)" é abreviado). */
  static _legenda(tela, series, esq, W) {
    const c = tela.ctx;
    c.font = `400 12px ${FONTE_SANS}`;
    const itens = [];
    let x = esq, lin = 0;
    for (const [nome, cor, eixo] of series) {
      let rot = nome + (eixo === 2 ? "  (eixo à direita)" : "");
      if (x > esq && x + 22 + c.measureText(rot).width > W - 4) {
        x = esq;
        lin = lin + 1;
      }
      if (eixo === 2 && x + 22 + c.measureText(rot).width > W - 4) rot = nome + "  (eixo dir.)";
      itens.push([x, lin, rot, cor]);
      x += 22 + py.len(rot) * 6.6 + 22;
    }
    return itens;
  }
}
Grafico.MAX_PONTOS = 3000;
