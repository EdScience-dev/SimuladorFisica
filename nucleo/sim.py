"""Classe base das simulações e tipos de controle.

Cada simulação declara seus controles em `parametros()`; a interface (main.py)
cria os elementos na página a partir dessa lista. Os valores ficam em `self.p`.
"""
from .tela import COR, fmt


class Slider:
    tipo = "slider"

    def __init__(self, nome, rotulo, minimo, maximo, valor, passo=None, unidade="", casas=None,
                 reinicia=True):
        self.nome, self.rotulo = nome, rotulo
        self.minimo, self.maximo, self.valor = minimo, maximo, valor
        self.passo = passo if passo is not None else (maximo - minimo) / 100
        self.unidade = unidade
        if casas is None:
            casas = 0 if self.passo >= 1 else (1 if self.passo >= 0.1 else 2)
        self.casas = casas
        self.reinicia = reinicia

    def texto(self, v):
        return fmt(v, self.casas, self.unidade)


class Escolha:
    tipo = "escolha"

    def __init__(self, nome, rotulo, opcoes, valor=None, reinicia=True):
        """opcoes: lista de (valor, texto)."""
        self.nome, self.rotulo, self.opcoes = nome, rotulo, opcoes
        self.valor = opcoes[0][0] if valor is None else valor
        self.reinicia = reinicia


class Caixa:
    tipo = "caixa"

    def __init__(self, nome, rotulo, valor=False, reinicia=False):
        self.nome, self.rotulo, self.valor, self.reinicia = nome, rotulo, valor, reinicia


class Acao:
    tipo = "acao"

    def __init__(self, nome, rotulo):
        self.nome, self.rotulo = nome, rotulo
        self.valor = None
        self.reinicia = False


# Gravidade de alguns astros, usada em várias simulações
GRAVIDADES = [
    (9.8, "Terra (9,8 m/s²)"),
    (1.62, "Lua (1,62 m/s²)"),
    (3.71, "Marte (3,71 m/s²)"),
    (24.8, "Júpiter (24,8 m/s²)"),
]


class Simulacao:
    id = ""
    titulo = ""
    area = ""
    resumo = ""
    teoria = ""            # HTML; equações entre $...$ ou $$...$$ (KaTeX)
    desafios = ()
    grafico = None         # {"series": [(nome, cor), ...], "janela": s ou None, "y_fixo": (a, b)}
    dica = ""              # texto curto sobre o palco (ex.: "Arraste a massa")
    escala_tempo = 1.0     # segundos simulados por segundo real (em 1×)
    unidade_tempo = ("s", 1.0)
    subpassos = 1

    def __init__(self):
        self._params = self.parametros()
        self.p = {par.nome: par.valor for par in self._params if par.tipo != "acao"}
        self._alterados = set()
        self.cursor = "default"
        self.reset()

    # ----- chamados pela interface -----
    def reset(self):
        self.t = 0.0
        self.terminou = False
        self.reiniciar()

    def definir(self, nome, valor):
        """Altera um parâmetro por dentro da simulação (ex.: ao arrastar) e avisa a interface."""
        self.p[nome] = valor
        self._alterados.add(nome)

    def texto_tempo(self):
        nome, fator = self.unidade_tempo
        return f"t = {fmt(self.t * fator, 2)} {nome}"

    def janela_grafico(self):
        return (self.grafico or {}).get("janela")

    # ----- para as subclasses -----
    def parametros(self):
        return []

    def reiniciar(self):
        pass

    def ao_mudar(self, nome):
        pass

    def acao(self, nome):
        pass

    def passo(self, dt):
        pass

    def desenhar(self, tela):
        tela.limpar()

    def medidas(self):
        """Lista de (rótulo, valor_texto). Rótulo começando com '#' vira subtítulo."""
        return []

    def amostra(self):
        return None

    def ponteiro(self, tipo, x, y):
        """tipo: 'baixo', 'move' ou 'cima'; (x, y) em pixels do palco."""
        pass

    def tema_mudou(self):
        """Chamado depois que o tema (claro/escuro) muda, já com a paleta COR nova.

        O padrão descarta a camada em cache guardada em `self._chave` (convenção das
        simulações que desenham o fundo uma vez só). Quem guarda outras coisas que dependem
        da cor (tabelas de cor, camadas com outro nome) deve sobrescrever este método.
        """
        if hasattr(self, "_chave"):
            self._chave = None


def fundo_padrao(tela, passo=40):
    tela.limpar(COR["fundo"])
    tela.grade(passo)
