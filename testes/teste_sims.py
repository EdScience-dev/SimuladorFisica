"""Teste de fumaça das simulações, fora do navegador.

Roda cada simulação por alguns segundos simulados com um canvas falso (CtxNulo),
varrendo os extremos de cada controle, apertando os botões e simulando o mouse.
Falha se alguma simulação lançar exceção ou mostrar NaN/infinito nas medidas.

Uso:  py testes/teste_sims.py          (na pasta SimuladorFisica)
"""
import math
import os
import random
import sys
import time

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from nucleo.grafico import Grafico  # noqa: E402
from nucleo.tela import CtxNulo, Tela, definir_tema  # noqa: E402
from sims import AREAS  # noqa: E402


def rodar(sim, tela, graf, segundos, vel=1.0):
    dt = 1 / 60
    for _ in range(int(segundos * 60)):
        if not sim.terminou:
            h = dt * vel * sim.escala_tempo
            n = max(1, int(sim.subpassos))
            for _ in range(n):
                sim.passo(h / n)
                sim.t += h / n
                if sim.terminou:
                    break
            if sim.grafico is not None:
                graf.adicionar(sim.t, sim.amostra(), sim.janela_grafico())
        sim.desenhar(tela)
        if sim.grafico is not None:
            graf.desenhar(tela, sim.t, sim.janela_grafico(), sim.unidade_tempo)
    verificar_medidas(sim)


def verificar_medidas(sim):
    for rot, val in sim.medidas():
        assert isinstance(rot, str) and isinstance(val, str), (rot, val)
        if "nan" in val.lower() or "inf" in val.lower():
            raise AssertionError(f"medida inválida: {rot} = {val}")
    a = sim.amostra()
    if a is not None:
        for v in a:
            if v is not None and not math.isfinite(v):
                raise AssertionError(f"amostra inválida: {a}")


def mexer_mouse(sim, tela, rnd):
    for _ in range(25):
        x, y = rnd.uniform(0, tela.W), rnd.uniform(0, tela.H)
        sim.ponteiro("baixo", x, y)
        for _ in range(4):
            sim.ponteiro("move", x + rnd.uniform(-80, 80), y + rnd.uniform(-80, 80))
            sim.desenhar(tela)
        sim.ponteiro("cima", x, y)
        sim.passo(sim.escala_tempo / 60)


def testar(cls, rnd):
    graf = Grafico()
    graf.configurar(cls.grafico)
    sim = cls()
    for W, H in ((900, 560), (360, 270)):
        tela = Tela(CtxNulo(), W, H)
        sim.reset()
        rodar(sim, tela, graf, 4)
        # cada controle nos extremos
        for par in sim._params:
            if par.tipo == "slider":
                valores = [par.minimo, par.maximo, par.valor]
            elif par.tipo == "escolha":
                valores = [v for v, _ in par.opcoes] + [par.valor]
            elif par.tipo == "caixa":
                valores = [not par.valor, par.valor]
            else:
                sim.acao(par.nome)
                rodar(sim, tela, graf, 0.5)
                continue
            for v in valores:
                sim.p[par.nome] = v
                if par.reinicia:
                    sim.reset()
                    graf.limpar()
                else:
                    sim.ao_mudar(par.nome)
                rodar(sim, tela, graf, 1.0, vel=4.0)
        mexer_mouse(sim, tela, rnd)
        rodar(sim, tela, graf, 1.0)
    # combinações aleatórias de parâmetros
    for _ in range(6):
        for par in sim._params:
            if par.tipo == "slider":
                sim.p[par.nome] = rnd.uniform(par.minimo, par.maximo)
            elif par.tipo == "escolha":
                sim.p[par.nome] = rnd.choice(par.opcoes)[0]
            elif par.tipo == "caixa":
                sim.p[par.nome] = rnd.random() < 0.5
        sim.reset()
        graf.limpar()
        rodar(sim, Tela(CtxNulo(), 800, 500), graf, 2.0, vel=rnd.choice([0.25, 1, 4]))
    # troca de tema com a simulação aberta (como o botão ☀/☾ faz no navegador)
    for nome in ("escuro", "claro", "escuro"):
        definir_tema(nome)
        sim.tema_mudou()
        rodar(sim, Tela(CtxNulo(), 800, 500), graf, 0.5)
        mexer_mouse(sim, Tela(CtxNulo(), 800, 500), rnd)
    definir_tema("claro")


def main():
    rnd = random.Random(1)
    falhas = 0
    total = 0
    for area, lista in AREAS:
        print(f"\n== {area}")
        for cls in lista:
            total += 1
            t0 = time.perf_counter()
            try:
                testar(cls, rnd)
                print(f"  OK    {cls.id:<20} ({time.perf_counter() - t0:5.1f} s)")
            except Exception:
                falhas += 1
                import traceback
                print(f"  FALHA {cls.id}")
                traceback.print_exc()
    print(f"\n{total - falhas}/{total} simulações OK")
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
