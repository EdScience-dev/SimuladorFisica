"""Laboratório Virtual de Física — interface e laço de animação.

Roda no navegador via PyScript (Pyodide). Este arquivo é o único que fala com a
página (DOM); as simulações em sims/ só conhecem a classe Tela.
"""
import html
import traceback
import unicodedata

import js
from pyodide.ffi import create_once_callable, create_proxy, to_js

from nucleo.grafico import Grafico
from nucleo.tela import Tela, definir_tema
from sims import AREAS

doc = js.document


def el(ident):
    return doc.getElementById(ident)


def esc(s):
    return html.escape(str(s))


def sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")


class App:
    def __init__(self):
        self.classes = {cls.id: (area, cls) for area, lista in AREAS for cls in lista}
        self.sim = None
        self.rodando = True
        self.vel = 1.0
        self.falhou = False
        self.ultimo_ts = None
        self.ultimo_texto = -1e9
        self.cursor_atual = ""
        self.proxies = []
        self.proxies_sim = []
        self.widgets = {}

        self.canvas = el("tela")
        self.ctx = self.canvas.getContext("2d")
        self.gcanvas = el("grafico")
        self.gctx = self.gcanvas.getContext("2d")
        self.tela = None
        self.tela_g = None
        self.tam = None
        self.tam_g = None
        self.grafico = Grafico()
        # o tema já foi escolhido pelo script no <head> (antes de o Python carregar)
        definir_tema(str(doc.documentElement.dataset.tema or "claro"))

        self.montar_menu()
        self.montar_cartoes()

        self.ligar(el("bt-play"), "click", lambda e: self.clique_play())
        self.ligar(el("bt-reset"), "click", lambda e: self.reiniciar())
        self.ligar(el("bt-passo"), "click", lambda e: self.clique_passo())
        self.ligar(el("sel-vel"), "change", lambda e: self.mudar_vel())
        self.ligar(el("busca"), "input", lambda e: self.montar_menu(el("busca").value))
        self.ligar(js.window, "hashchange", lambda e: self.rota())
        self.ligar(js.window, "tema", lambda e: self.mudar_tema(str(e.detail)))
        self.ligar(self.canvas, "pointerdown", lambda e: self.evento_ponteiro("baixo", e))
        self.ligar(self.canvas, "pointermove", lambda e: self.evento_ponteiro("move", e))
        self.ligar(self.canvas, "pointerup", lambda e: self.evento_ponteiro("cima", e))
        self.ligar(self.canvas, "pointercancel", lambda e: self.evento_ponteiro("cima", e))

        self.rota()
        self._proxy_quadro = create_proxy(self.quadro)
        js.requestAnimationFrame(self._proxy_quadro)

    # ------------------------------------------------------------ utilidades
    def ligar(self, alvo, evento, fn, da_sim=False):
        prox = create_proxy(fn)
        alvo.addEventListener(evento, prox)
        (self.proxies_sim if da_sim else self.proxies).append(prox)

    def renderizar_equacoes(self, elemento, tentativas=40):
        rmie = getattr(js.window, "renderMathInElement", None)
        if rmie is None:
            if tentativas > 0:
                js.setTimeout(create_once_callable(lambda: self.renderizar_equacoes(elemento, tentativas - 1)), 250)
            return
        opcoes = to_js({
            "delimiters": [
                {"left": "$$", "right": "$$", "display": True},
                {"left": "$", "right": "$", "display": False},
            ],
            "throwOnError": False,
        }, dict_converter=js.Object.fromEntries)
        rmie(elemento, opcoes)

    # ------------------------------------------------------------ navegação
    def montar_menu(self, filtro=""):
        f = sem_acento(filtro.strip())
        partes = []
        for area, lista in AREAS:
            itens = [c for c in lista
                     if not f or f in sem_acento(c.titulo + " " + c.resumo + " " + area)]
            if not itens:
                continue
            partes.append(f'<div class="menu-area">{esc(area)}</div>')
            for c in itens:
                ativo = " ativo" if self.sim is not None and self.sim.id == c.id else ""
                partes.append(f'<a class="menu-item{ativo}" href="#{c.id}">{esc(c.titulo)}</a>')
        if not partes:
            partes.append('<div class="menu-item" style="color:var(--muted)">Nada encontrado.</div>')
        el("menu").innerHTML = "".join(partes)

    def montar_cartoes(self):
        partes = []
        for area, lista in AREAS:
            partes.append(f'<div class="cartoes-area">{esc(area)}</div><div class="cartoes-grade">')
            for c in lista:
                partes.append(
                    f'<a class="cartao-sim" href="#{c.id}"><div class="cartao-sim-tit">{esc(c.titulo)}</div>'
                    f'<div class="cartao-sim-txt">{esc(c.resumo)}</div></a>')
            partes.append("</div>")
        el("cartoes").innerHTML = "".join(partes)

    def rota(self):
        ident = str(js.location.hash or "").lstrip("#")
        if ident in self.classes:
            self.abrir(ident)
        else:
            self.sim = None
            el("simulacao").hidden = True
            el("inicio").hidden = False
            self.montar_menu(el("busca").value)
            doc.title = "Laboratório Virtual de Física"
            js.window.scrollTo(0, 0)

    def abrir(self, ident):
        area, cls = self.classes[ident]
        self.falhou = False
        el("erro").hidden = True
        self.sim = cls()
        self.grafico.configurar(cls.grafico)
        el("inicio").hidden = True
        el("simulacao").hidden = False
        el("sim-area").textContent = area
        el("sim-titulo").textContent = cls.titulo
        el("sim-resumo").textContent = cls.resumo
        doc.title = f"{cls.titulo} · Laboratório Virtual de Física"

        teoria = el("teoria")
        teoria.innerHTML = cls.teoria
        self.renderizar_equacoes(teoria)
        desafios = el("desafios")
        desafios.innerHTML = "".join(f"<li>{d}</li>" for d in cls.desafios)
        self.renderizar_equacoes(desafios)

        dica = el("dica")
        dica.textContent = cls.dica
        dica.hidden = not cls.dica
        el("cartao-grafico").hidden = cls.grafico is None

        self.montar_controles()
        self.rodando = True
        self.tam = None
        self.tam_g = None
        self.ultimo_texto = -1e9
        self.montar_menu(el("busca").value)
        js.window.scrollTo(0, 0)
        if js.window.innerWidth < 860:
            el("menu-det").open = False

    # ------------------------------------------------------------ controles
    def montar_controles(self):
        for p in self.proxies_sim:
            p.destroy()
        self.proxies_sim = []
        self.widgets = {}
        caixa = el("controles")
        caixa.innerHTML = ""
        sim = self.sim
        for i, par in enumerate(sim._params):
            div = doc.createElement("div")
            div.className = "ctrl"
            if par.tipo == "slider":
                div.innerHTML = (f'<div class="ctrl-topo"><label for="c{i}">{esc(par.rotulo)}</label>'
                                 f'<span class="ctrl-val"></span></div><input id="c{i}" type="range">')
                inp = div.querySelector("input")
                inp.min = repr(float(par.minimo))
                inp.max = repr(float(par.maximo))
                inp.step = repr(float(par.passo))
                inp.value = repr(float(sim.p[par.nome]))
                val = div.querySelector(".ctrl-val")
                val.textContent = par.texto(sim.p[par.nome])
                self.ligar(inp, "input", lambda e, par=par, inp=inp, val=val: self.mudou_slider(par, inp, val), True)
                self.widgets[par.nome] = (par, inp, val)
            elif par.tipo == "escolha":
                ops = "".join(f'<option value="{k}">{esc(txt)}</option>' for k, (_, txt) in enumerate(par.opcoes))
                div.innerHTML = (f'<div class="ctrl-topo"><label for="c{i}">{esc(par.rotulo)}</label></div>'
                                 f'<select id="c{i}">{ops}</select>')
                sel = div.querySelector("select")
                idx = next((k for k, (v, _) in enumerate(par.opcoes) if v == sim.p[par.nome]), 0)
                sel.value = str(idx)
                self.ligar(sel, "change", lambda e, par=par, sel=sel: self.mudou_escolha(par, sel), True)
                self.widgets[par.nome] = (par, sel, None)
            elif par.tipo == "caixa":
                div.innerHTML = (f'<label class="ctrl-caixa"><input type="checkbox"> '
                                 f'<span>{esc(par.rotulo)}</span></label>')
                cb = div.querySelector("input")
                cb.checked = bool(sim.p[par.nome])
                self.ligar(cb, "change", lambda e, par=par, cb=cb: self.mudou_caixa(par, cb), True)
                self.widgets[par.nome] = (par, cb, None)
            elif par.tipo == "acao":
                div.innerHTML = f'<button class="bt" type="button">{esc(par.rotulo)}</button>'
                bt = div.querySelector("button")
                self.ligar(bt, "click", lambda e, par=par: self.clique_acao(par), True)
            caixa.appendChild(div)

    def mudou_slider(self, par, inp, val):
        v = float(inp.value)
        self.sim.p[par.nome] = v
        val.textContent = par.texto(v)
        self.aplicar(par)

    def mudou_escolha(self, par, sel):
        self.sim.p[par.nome] = par.opcoes[int(sel.value)][0]
        self.aplicar(par)

    def mudou_caixa(self, par, cb):
        self.sim.p[par.nome] = bool(cb.checked)
        self.aplicar(par)

    def clique_acao(self, par):
        try:
            self.sim.acao(par.nome)
        except Exception as ex:
            self.mostrar_erro(ex)

    def aplicar(self, par):
        try:
            if par.reinicia:
                self.reiniciar()
            else:
                self.sim.ao_mudar(par.nome)
        except Exception as ex:
            self.mostrar_erro(ex)

    def sincronizar_widgets(self):
        sim = self.sim
        if not sim._alterados:
            return
        for nome in list(sim._alterados):
            if nome not in self.widgets:
                continue
            par, w, val = self.widgets[nome]
            v = sim.p[nome]
            if par.tipo == "slider":
                w.value = repr(float(v))
                val.textContent = par.texto(v)
            elif par.tipo == "escolha":
                w.value = str(next((k for k, (o, _) in enumerate(par.opcoes) if o == v), 0))
            elif par.tipo == "caixa":
                w.checked = bool(v)
        sim._alterados.clear()

    # ------------------------------------------------------------ barra de execução
    def reiniciar(self):
        if self.sim is None:
            return
        self.falhou = False
        el("erro").hidden = True
        self.sim.reset()
        self.grafico.limpar()
        self.ultimo_texto = -1e9

    def clique_play(self):
        if self.sim is None:
            return
        if self.sim.terminou:
            self.reiniciar()
            self.rodando = True
        else:
            self.rodando = not self.rodando
        self.ultimo_texto = -1e9

    def clique_passo(self):
        if self.sim is None or self.falhou:
            return
        self.rodando = False
        if not self.sim.terminou:
            self.avancar(self.vel / 60.0)
        self.ultimo_texto = -1e9

    def mudar_vel(self):
        self.vel = float(el("sel-vel").value)

    def atualizar_play(self):
        bt = el("bt-play")
        if self.sim.terminou:
            bt.textContent = "↻ De novo"
        elif self.rodando:
            bt.textContent = "❚❚ Pausar"
        else:
            bt.textContent = "▶ Continuar"

    def evento_ponteiro(self, tipo, e):
        if self.sim is None or self.falhou:
            return
        if tipo == "baixo":
            try:
                self.canvas.setPointerCapture(e.pointerId)
            except Exception:
                pass
            e.preventDefault()
        try:
            self.sim.ponteiro(tipo, float(e.offsetX), float(e.offsetY))
        except Exception as ex:
            self.mostrar_erro(ex)

    def mostrar_erro(self, ex):
        self.falhou = True
        txt = "".join(traceback.format_exception(ex))
        js.console.error(txt)
        caixa = el("erro")
        caixa.textContent = f"Erro na simulação: {ex}\n(detalhes no console do navegador, F12)"
        caixa.hidden = False

    def mudar_tema(self, nome):
        """O botão de tema (JavaScript, no index.html) já trocou o CSS; aqui troca a paleta do canvas."""
        definir_tema(nome)
        if self.sim is not None:
            try:
                self.sim.tema_mudou()
            except Exception as ex:
                self.mostrar_erro(ex)

    # ------------------------------------------------------------ laço principal
    def ajustar_tamanho(self):
        dpr = float(js.window.devicePixelRatio or 1)
        w, h = float(self.canvas.clientWidth), float(self.canvas.clientHeight)
        if (w, h, dpr) != self.tam and w > 0 and h > 0:
            self.canvas.width = round(w * dpr)
            self.canvas.height = round(h * dpr)
            self.ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
            self.tela = Tela(self.ctx, w, h, dpr)
            self.tam = (w, h, dpr)
        if self.sim.grafico is not None:
            w, h = float(self.gcanvas.clientWidth), float(self.gcanvas.clientHeight)
            if (w, h, dpr) != self.tam_g and w > 0 and h > 0:
                self.gcanvas.width = round(w * dpr)
                self.gcanvas.height = round(h * dpr)
                self.gctx.setTransform(dpr, 0, 0, dpr, 0, 0)
                self.tela_g = Tela(self.gctx, w, h, dpr)
                self.tam_g = (w, h, dpr)

    def avancar(self, h_real):
        sim = self.sim
        h = h_real * sim.escala_tempo
        n = max(1, int(sim.subpassos))
        dh = h / n
        for _ in range(n):
            sim.passo(dh)
            sim.t += dh
            if sim.terminou:
                break
        if sim.grafico is not None:
            self.grafico.adicionar(sim.t, sim.amostra(), sim.janela_grafico())

    def quadro(self, ts):
        try:
            self._quadro(ts)
        except Exception as ex:
            self.mostrar_erro(ex)
        js.requestAnimationFrame(self._proxy_quadro)

    def _quadro(self, ts):
        dt = 0.0 if self.ultimo_ts is None else (ts - self.ultimo_ts) / 1000.0
        self.ultimo_ts = ts
        dt = min(max(dt, 0.0), 0.05)
        sim = self.sim
        if sim is None or self.falhou:
            return
        if self.rodando and not sim.terminou and dt > 0:
            self.avancar(dt * self.vel)
        self.ajustar_tamanho()
        if self.tela is None:
            return
        sim.desenhar(self.tela)
        if sim.grafico is not None and self.tela_g is not None:
            self.grafico.desenhar(self.tela_g, sim.t, sim.janela_grafico(), sim.unidade_tempo)
        self.sincronizar_widgets()
        if sim.cursor != self.cursor_atual:
            self.canvas.style.cursor = sim.cursor
            self.cursor_atual = sim.cursor
        if ts - self.ultimo_texto > 120:
            self.ultimo_texto = ts
            self.atualizar_textos()

    def atualizar_textos(self):
        sim = self.sim
        linhas = []
        for rot, val in sim.medidas():
            if rot.startswith("#"):
                linhas.append(f'<tr class="sec"><td colspan="2">{esc(rot[1:])}</td></tr>')
            else:
                linhas.append(f"<tr><td>{esc(rot)}</td><td>{esc(val)}</td></tr>")
        el("medidas").innerHTML = "".join(linhas)
        el("tempo").textContent = sim.texto_tempo()
        self.atualizar_play()


def iniciar():
    try:
        App._instancia = App()
    except Exception as ex:
        js.console.error("".join(traceback.format_exception(ex)))
        el("carregando-msg").textContent = f"Falha ao iniciar: {ex}"
        return
    tela = el("carregando")
    tela.classList.add("sumindo")
    js.setTimeout(create_once_callable(lambda: setattr(tela, "hidden", True)), 450)


iniciar()
