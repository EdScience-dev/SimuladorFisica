"""Gera js/dados.js a partir das simulações em Python (fonte única dos textos e controles).

A versão JavaScript não repete títulos, resumos, textos de teoria, desafios, dicas, configuração
do gráfico nem a lista de controles: tudo isso continua escrito só uma vez, nas classes Python de
sims/. Este script lê essas classes e grava um arquivo JavaScript com os mesmos dados.

Uso (na pasta SimuladorFisica):
    py ferramentas/exportar_dados.py              grava js/dados.js
    py ferramentas/exportar_dados.py --verificar  só confere se js/dados.js está em dia (sai com 1 se não)

Rode depois de mudar qualquer texto, controle ou gráfico de uma simulação em Python.
"""
import json
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from nucleo.tela import definir_tema  # noqa: E402
from sims import AREAS  # noqa: E402

DESTINO = os.path.join(RAIZ, "js", "dados.js")

CABECALHO = """\
// ARQUIVO GERADO AUTOMATICAMENTE por ferramentas/exportar_dados.py — não edite à mão.
// Textos, controles e configuração do gráfico de cada simulação, lidos das classes Python
// em sims/. Para mudar um texto ou um controle, edite o Python e rode:
//     py ferramentas/exportar_dados.py
"""


def parametro(par):
    d = {"tipo": par.tipo, "nome": par.nome, "rotulo": par.rotulo, "valor": par.valor,
         "reinicia": par.reinicia}
    if par.tipo == "slider":
        d.update(minimo=par.minimo, maximo=par.maximo, passo=par.passo, unidade=par.unidade,
                 casas=par.casas)
    elif par.tipo == "escolha":
        d["opcoes"] = [[v, txt] for v, txt in par.opcoes]
    return d


def dados():
    definir_tema("claro")   # as cores das séries do gráfico saem na paleta clara (o JS traduz)
    areas, sims = [], {}
    for area, lista in AREAS:
        areas.append([area, [cls.id for cls in lista]])
        for cls in lista:
            sim = cls()
            sims[cls.id] = {
                "id": cls.id,
                "titulo": cls.titulo,
                "area": cls.area,
                "resumo": cls.resumo,
                "teoria": cls.teoria,
                "desafios": list(cls.desafios),
                "dica": cls.dica,
                "grafico": cls.grafico,
                "escala_tempo": cls.escala_tempo,
                "unidade_tempo": list(cls.unidade_tempo),
                "subpassos": cls.subpassos,
                "parametros": [parametro(p) for p in sim._params],
            }
    return {"areas": areas, "sims": sims}


def texto():
    corpo = json.dumps(dados(), ensure_ascii=False, indent=1)
    return CABECALHO + "var DADOS = " + corpo + ";\n"


def main():
    novo = texto()
    if "--verificar" in sys.argv:
        atual = open(DESTINO, encoding="utf-8").read() if os.path.exists(DESTINO) else ""
        if atual != novo:
            print("js/dados.js está DESATUALIZADO. Rode: py ferramentas/exportar_dados.py")
            return 1
        print("js/dados.js em dia.")
        return 0
    os.makedirs(os.path.dirname(DESTINO), exist_ok=True)
    with open(DESTINO, "w", encoding="utf-8", newline="\n") as f:
        f.write(novo)
    n = sum(len(ids) for _, ids in json.loads(novo[novo.index("{"):-2])["areas"])
    print(f"js/dados.js gravado ({n} simulações).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
