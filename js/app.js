// Laboratório Virtual de Física — interface e laço de animação (versão JavaScript).
// Tradução de main.py. Este arquivo é o único que fala com a página (DOM); as simulações em
// js/sims/ só conhecem a classe Tela.
//
// Enquanto a tradução para JS não termina, as simulações que ainda não existem em JS continuam
// no menu e abrem na versão Python (python.html), para nada ficar de fora.
"use strict";

(function () {
  const doc = document;
  const el = ident => doc.getElementById(ident);

  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  }

  function sem_acento(s) {
    return s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
  }

  /** As áreas como no Python: [[área, [dados da sim, ...]], ...]. */
  const AREAS = DADOS.areas.map(([area, ids]) => [area, ids.map(id => DADOS.sims[id])]);
  const em_js = id => Object.prototype.hasOwnProperty.call(SIMS_JS, id);

  class App {
    constructor() {
      this.sim = null;
      this.rodando = true;
      this.vel = 1.0;
      this.falhou = false;
      this.ultimo_ts = null;
      this.ultimo_texto = -1e9;
      this.cursor_atual = "";
      this.widgets = {};

      this.canvas = el("tela");
      this.ctx = this.canvas.getContext("2d");
      this.gcanvas = el("grafico");
      this.gctx = this.gcanvas.getContext("2d");
      this.tela = null;
      this.tela_g = null;
      this.tam = null;
      this.tam_g = null;
      this.grafico = new Grafico();
      // o tema já foi escolhido pelo script no <head>
      definir_tema(doc.documentElement.dataset.tema || "claro");

      this.montar_menu();
      this.montar_cartoes();

      el("bt-play").addEventListener("click", () => this.clique_play());
      el("bt-reset").addEventListener("click", () => this.reiniciar());
      el("bt-passo").addEventListener("click", () => this.clique_passo());
      el("sel-vel").addEventListener("change", () => this.mudar_vel());
      el("busca").addEventListener("input", () => this.montar_menu(el("busca").value));
      window.addEventListener("hashchange", () => this.rota());
      window.addEventListener("tema", e => this.mudar_tema(String(e.detail)));
      this.canvas.addEventListener("pointerdown", e => this.evento_ponteiro("baixo", e));
      this.canvas.addEventListener("pointermove", e => this.evento_ponteiro("move", e));
      this.canvas.addEventListener("pointerup", e => this.evento_ponteiro("cima", e));
      this.canvas.addEventListener("pointercancel", e => this.evento_ponteiro("cima", e));

      this.rota();
      this._quadro_cb = ts => this.quadro(ts);
      requestAnimationFrame(this._quadro_cb);
    }

    // ------------------------------------------------------------ utilidades
    renderizar_equacoes(elemento, tentativas = 40) {
      const rmie = window.renderMathInElement;
      if (!rmie) {
        if (tentativas > 0) setTimeout(() => this.renderizar_equacoes(elemento, tentativas - 1), 250);
        return;
      }
      rmie(elemento, {
        delimiters: [
          { left: "$$", right: "$$", display: true },
          { left: "$", right: "$", display: false },
        ],
        throwOnError: false,
      });
    }

    // ------------------------------------------------------------ navegação
    montar_menu(filtro = "") {
      const f = sem_acento(filtro.trim());
      const partes = [];
      for (const [area, lista] of AREAS) {
        const itens = lista.filter(c => !f || sem_acento(c.titulo + " " + c.resumo + " " + area).includes(f));
        if (!itens.length) continue;
        partes.push(`<div class="menu-area">${esc(area)}</div>`);
        for (const c of itens) {
          const ativo = (this.sim !== null && this.sim.id === c.id) ? " ativo" : "";
          const marca = em_js(c.id) ? "" : ' <span class="menu-py" title="Ainda só na versão Python">Py</span>';
          partes.push(`<a class="menu-item${ativo}" href="#${c.id}">${esc(c.titulo)}${marca}</a>`);
        }
      }
      if (!partes.length) partes.push('<div class="menu-item" style="color:var(--muted)">Nada encontrado.</div>');
      el("menu").innerHTML = partes.join("");
    }

    montar_cartoes() {
      const partes = [];
      for (const [area, lista] of AREAS) {
        partes.push(`<div class="cartoes-area">${esc(area)}</div><div class="cartoes-grade">`);
        for (const c of lista) {
          const py_ = em_js(c.id) ? "" : " data-python";
          partes.push(
            `<a class="cartao-sim" href="#${c.id}"${py_}><div class="cartao-sim-tit">${esc(c.titulo)}</div>` +
            `<div class="cartao-sim-txt">${esc(c.resumo)}</div></a>`);
        }
        partes.push("</div>");
      }
      el("cartoes").innerHTML = partes.join("");
    }

    rota() {
      const ident = String(location.hash || "").replace(/^#/, "");
      if (em_js(ident)) {
        this.abrir(ident);
      } else if (Object.prototype.hasOwnProperty.call(DADOS.sims, ident)) {
        // ainda não traduzida: abre na versão Python
        location.replace("python.html#" + ident);
      } else {
        this.sim = null;
        el("simulacao").hidden = true;
        el("inicio").hidden = false;
        this.montar_menu(el("busca").value);
        doc.title = "Laboratório Virtual de Física";
        window.scrollTo(0, 0);
      }
    }

    abrir(ident) {
      const cls = SIMS_JS[ident];
      const d = DADOS.sims[ident];
      this.falhou = false;
      el("erro").hidden = true;
      try {
        this.sim = nova_sim(cls);
      } catch (ex) {
        this.sim = null;
        this.mostrar_erro(ex);
        return;
      }
      this.grafico.configurar(d.grafico);
      el("inicio").hidden = true;
      el("simulacao").hidden = false;
      el("sim-area").textContent = d.area;
      el("sim-titulo").textContent = d.titulo;
      el("sim-resumo").textContent = d.resumo;
      doc.title = `${d.titulo} · Laboratório Virtual de Física`;

      const teoria = el("teoria");
      teoria.innerHTML = d.teoria;
      this.renderizar_equacoes(teoria);
      const desafios = el("desafios");
      desafios.innerHTML = d.desafios.map(x => `<li>${x}</li>`).join("");
      this.renderizar_equacoes(desafios);

      const dica = el("dica");
      dica.textContent = d.dica;
      dica.hidden = !d.dica;
      el("cartao-grafico").hidden = d.grafico === null;

      this.montar_controles();
      this.rodando = true;
      this.tam = null;
      this.tam_g = null;
      this.ultimo_texto = -1e9;
      this.montar_menu(el("busca").value);
      window.scrollTo(0, 0);
      if (window.innerWidth < 860) el("menu-det").open = false;
    }

    // ------------------------------------------------------------ controles
    montar_controles() {
      this.widgets = {};
      const caixa = el("controles");
      caixa.innerHTML = "";
      const sim = this.sim;
      sim._params.forEach((par, i) => {
        const div = doc.createElement("div");
        div.className = "ctrl";
        if (par.tipo === "slider") {
          div.innerHTML = `<div class="ctrl-topo"><label for="c${i}">${esc(par.rotulo)}</label>` +
            `<span class="ctrl-val"></span></div><input id="c${i}" type="range">`;
          const inp = div.querySelector("input");
          inp.min = String(par.minimo);
          inp.max = String(par.maximo);
          inp.step = String(par.passo);
          inp.value = String(sim.p[par.nome]);
          const val = div.querySelector(".ctrl-val");
          val.textContent = par.texto(sim.p[par.nome]);
          inp.addEventListener("input", () => this.mudou_slider(par, inp, val));
          this.widgets[par.nome] = [par, inp, val];
        } else if (par.tipo === "escolha") {
          const ops = par.opcoes.map((o, k) => `<option value="${k}">${esc(o[1])}</option>`).join("");
          div.innerHTML = `<div class="ctrl-topo"><label for="c${i}">${esc(par.rotulo)}</label></div>` +
            `<select id="c${i}">${ops}</select>`;
          const sel = div.querySelector("select");
          const idx = par.opcoes.findIndex(o => o[0] === sim.p[par.nome]);
          sel.value = String(Math.max(0, idx));
          sel.addEventListener("change", () => this.mudou_escolha(par, sel));
          this.widgets[par.nome] = [par, sel, null];
        } else if (par.tipo === "caixa") {
          div.innerHTML = `<label class="ctrl-caixa"><input type="checkbox"> <span>${esc(par.rotulo)}</span></label>`;
          const cb = div.querySelector("input");
          cb.checked = Boolean(sim.p[par.nome]);
          cb.addEventListener("change", () => this.mudou_caixa(par, cb));
          this.widgets[par.nome] = [par, cb, null];
        } else if (par.tipo === "acao") {
          div.innerHTML = `<button class="bt" type="button">${esc(par.rotulo)}</button>`;
          div.querySelector("button").addEventListener("click", () => this.clique_acao(par));
        }
        caixa.appendChild(div);
      });
    }

    mudou_slider(par, inp, val) {
      const v = parseFloat(inp.value);
      this.sim.p[par.nome] = v;
      val.textContent = par.texto(v);
      this.aplicar(par);
    }

    mudou_escolha(par, sel) {
      this.sim.p[par.nome] = par.opcoes[parseInt(sel.value, 10)][0];
      this.aplicar(par);
    }

    mudou_caixa(par, cb) {
      this.sim.p[par.nome] = Boolean(cb.checked);
      this.aplicar(par);
    }

    clique_acao(par) {
      try {
        this.sim.acao(par.nome);
      } catch (ex) {
        this.mostrar_erro(ex);
      }
    }

    aplicar(par) {
      try {
        if (par.reinicia) this.reiniciar();
        else this.sim.ao_mudar(par.nome);
      } catch (ex) {
        this.mostrar_erro(ex);
      }
    }

    sincronizar_widgets() {
      const sim = this.sim;
      if (!sim._alterados.size) return;
      for (const nome of Array.from(sim._alterados)) {
        if (!(nome in this.widgets)) continue;
        const [par, w, val] = this.widgets[nome];
        const v = sim.p[nome];
        if (par.tipo === "slider") {
          w.value = String(v);
          val.textContent = par.texto(v);
        } else if (par.tipo === "escolha") {
          w.value = String(Math.max(0, par.opcoes.findIndex(o => o[0] === v)));
        } else if (par.tipo === "caixa") {
          w.checked = Boolean(v);
        }
      }
      sim._alterados.clear();
    }

    // ------------------------------------------------------------ barra de execução
    reiniciar() {
      if (this.sim === null) return;
      this.falhou = false;
      el("erro").hidden = true;
      this.sim.reset();
      this.grafico.limpar();
      this.ultimo_texto = -1e9;
    }

    clique_play() {
      if (this.sim === null) return;
      if (this.sim.terminou) {
        this.reiniciar();
        this.rodando = true;
      } else {
        this.rodando = !this.rodando;
      }
      this.ultimo_texto = -1e9;
    }

    clique_passo() {
      if (this.sim === null || this.falhou) return;
      this.rodando = false;
      if (!this.sim.terminou) this.avancar(this.vel / 60.0);
      this.ultimo_texto = -1e9;
    }

    mudar_vel() {
      this.vel = parseFloat(el("sel-vel").value);
    }

    atualizar_play() {
      const bt = el("bt-play");
      if (this.sim.terminou) bt.textContent = "↻ De novo";
      else if (this.rodando) bt.textContent = "❚❚ Pausar";
      else bt.textContent = "▶ Continuar";
    }

    evento_ponteiro(tipo, e) {
      if (this.sim === null || this.falhou) return;
      if (tipo === "baixo") {
        try {
          this.canvas.setPointerCapture(e.pointerId);
        } catch (ex) { /* ignora */ }
        e.preventDefault();
      }
      try {
        this.sim.ponteiro(tipo, e.offsetX, e.offsetY);
      } catch (ex) {
        this.mostrar_erro(ex);
      }
    }

    mostrar_erro(ex) {
      this.falhou = true;
      console.error(ex);
      const caixa = el("erro");
      caixa.textContent = `Erro na simulação: ${ex && ex.message ? ex.message : ex}\n(detalhes no console do navegador, F12)`;
      caixa.hidden = false;
    }

    /** O botão de tema (no index.html) já trocou o CSS; aqui troca a paleta do canvas. */
    mudar_tema(nome) {
      definir_tema(nome);
      if (this.sim !== null) {
        try {
          this.sim.tema_mudou();
        } catch (ex) {
          this.mostrar_erro(ex);
        }
      }
    }

    // ------------------------------------------------------------ laço principal
    ajustar_tamanho() {
      const dpr = window.devicePixelRatio || 1;
      let w = this.canvas.clientWidth, h = this.canvas.clientHeight;
      if ((!this.tam || this.tam[0] !== w || this.tam[1] !== h || this.tam[2] !== dpr) && w > 0 && h > 0) {
        this.canvas.width = Math.round(w * dpr);
        this.canvas.height = Math.round(h * dpr);
        this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        this.tela = new Tela(this.ctx, w, h, dpr);
        this.tam = [w, h, dpr];
      }
      if (this.sim.grafico !== null) {
        w = this.gcanvas.clientWidth;
        h = this.gcanvas.clientHeight;
        if ((!this.tam_g || this.tam_g[0] !== w || this.tam_g[1] !== h || this.tam_g[2] !== dpr) && w > 0 && h > 0) {
          this.gcanvas.width = Math.round(w * dpr);
          this.gcanvas.height = Math.round(h * dpr);
          this.gctx.setTransform(dpr, 0, 0, dpr, 0, 0);
          this.tela_g = new Tela(this.gctx, w, h, dpr);
          this.tam_g = [w, h, dpr];
        }
      }
    }

    avancar(h_real) {
      const sim = this.sim;
      const h = h_real * sim.escala_tempo;
      const n = Math.max(1, Math.trunc(sim.subpassos));
      const dh = h / n;
      for (let i = 0; i < n; i++) {
        sim.passo(dh);
        sim.t += dh;
        if (sim.terminou) break;
      }
      if (sim.grafico !== null) this.grafico.adicionar(sim.t, sim.amostra(), sim.janela_grafico());
    }

    quadro(ts) {
      try {
        this._quadro(ts);
      } catch (ex) {
        this.mostrar_erro(ex);
      }
      requestAnimationFrame(this._quadro_cb);
    }

    _quadro(ts) {
      let dt = this.ultimo_ts === null ? 0.0 : (ts - this.ultimo_ts) / 1000.0;
      this.ultimo_ts = ts;
      dt = Math.min(Math.max(dt, 0.0), 0.05);
      const sim = this.sim;
      if (sim === null || this.falhou) return;
      if (this.rodando && !sim.terminou && dt > 0) this.avancar(dt * this.vel);
      this.ajustar_tamanho();
      if (this.tela === null) return;
      sim.desenhar(this.tela);
      if (sim.grafico !== null && this.tela_g !== null) {
        this.grafico.desenhar(this.tela_g, sim.t, sim.janela_grafico(), sim.unidade_tempo);
      }
      this.sincronizar_widgets();
      if (sim.cursor !== this.cursor_atual) {
        this.canvas.style.cursor = sim.cursor;
        this.cursor_atual = sim.cursor;
      }
      if (ts - this.ultimo_texto > 120) {
        this.ultimo_texto = ts;
        this.atualizar_textos();
      }
    }

    atualizar_textos() {
      const sim = this.sim;
      const linhas = [];
      for (const [rot, val] of sim.medidas()) {
        if (rot.startsWith("#")) linhas.push(`<tr class="sec"><td colspan="2">${esc(rot.slice(1))}</td></tr>`);
        else linhas.push(`<tr><td>${esc(rot)}</td><td>${esc(val)}</td></tr>`);
      }
      el("medidas").innerHTML = linhas.join("");
      el("tempo").textContent = sim.texto_tempo();
      this.atualizar_play();
    }
  }

  function iniciar() {
    try {
      window.APP = new App();
    } catch (ex) {
      console.error(ex);
      el("carregando").hidden = false;
      el("carregando").style.display = "";
      el("carregando-msg").textContent = `Falha ao iniciar: ${ex && ex.message ? ex.message : ex}`;
      return;
    }
    el("carregando").hidden = true;
  }

  iniciar();
})();
