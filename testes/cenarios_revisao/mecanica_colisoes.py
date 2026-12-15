"""Cenários adversariais para colisoes (revisão independente)."""


def _def(**kw):
    return [["definir", k, v] for k, v in kw.items()]


CENARIOS = {
    "colisoes": [
        # empates exatos no fmt (p = 0,25 -> 1 casa; Ec = 0,0625 -> 2 casas)
        {"nome": "empates_fmt",
         "acoes": _def(m1=0.5, m2=0.5, v1=0.5, v2=-0.5, e=0.5) + [["rodar", 600, 30]]},
        {"nome": "empates_fmt_2",
         "acoes": _def(m1=1.5, m2=0.5, v1=1.5, v2=-2.5, e=0.25) + [["rodar", 400, 20]]},
        # tudo parado: Ec0 = 0 (ramo perdida = 0,0) e escalas com 1e-6
        {"nome": "tudo_parado",
         "acoes": _def(v1=0, v2=0) + [["rodar", 30, 10]]},
        {"nome": "tudo_parado_float",
         "acoes": _def(v1=0.0, v2=-0.0) + [["rodar", 30, 10]]},
        # perfeitamente inelástica, perseguição (grudam e seguem juntos; muitos passos colados)
        {"nome": "inelastica_perseguicao",
         "acoes": _def(e=0, v1=10, v2=5, m1=10, m2=0.5) + [["rodar", 900, 30]]},
        {"nome": "inelastica_frente",
         "acoes": _def(e=0.0, v1=10, v2=-10, m1=10, m2=10) + [["vel", 4.0], ["rodar", 400, 20]]},
        # pequeno e
        {"nome": "e_pequeno",
         "acoes": _def(e=0.05, v1=7.5, v2=-3, m1=3.5, m2=7) + [["rodar", 600, 30]]},
        # 2 alcança 1 por trás (ambos para a esquerda)
        {"nome": "por_tras",
         "acoes": _def(v1=-2, v2=-10, m1=0.5, m2=10, e=0.75) + [["rodar", 600, 30]]},
        # se afastam: terminam logo (fora dos dois lados)
        {"nome": "se_afastam",
         "acoes": _def(v1=-10, v2=10) + [["rodar", 200, 10]]},
        # passo enorme: atravessa o outro carrinho num quadro só
        {"nome": "passo_enorme",
         "acoes": _def(v1=10, v2=-10, m1=0.5, m2=0.5) + [["vel", 60.0], ["rodar", 10, 1]]},
        # devagar: chega ao t > 15
        {"nome": "ate_t15",
         "acoes": _def(v1=0.5, v2=0) + [["vel", 3.0], ["rodar", 400, 40], ["reiniciar"], ["rodar", 10, 5]]},
        # velocidade no limite da seta (|v| > 0,05 e seta < 0,5 px)
        {"nome": "seta_limite",
         "acoes": _def(v1=0.0501, v2=-0.05) + [["rodar", 20, 10]] + _def(v1=0.056, v2=-0.0556) + [["rodar", 20, 10]]},
        # barras: desliga no meio, troca tema no meio da colisão, liga de novo
        {"nome": "barras_tema_meio",
         "acoes": [["rodar", 50, 10], ["tema", "escuro"], ["rodar", 5, 1]] + _def(barras=False)
                  + [["rodar", 20, 5], ["tema", "claro"]] + _def(barras=True) + [["rodar", 20, 5]]},
        # palcos minúsculos / degenerados
        {"nome": "W40", "W": 40, "H": 100, "acoes": [["rodar", 60, 20]]},
        {"nome": "W20", "W": 20, "H": 30, "tema": "escuro", "acoes": [["rodar", 60, 20]]},
        {"nome": "W1H1", "W": 1, "H": 1, "acoes": [["rodar", 30, 10]]},
        {"nome": "largo", "W": 1920, "H": 300, "acoes": _def(m1=10, m2=0.5, v1=10, v2=-10) + [["rodar", 120, 20]]},
        # valores inteiros e "esquisitos" vindos do definir
        {"nome": "inteiros",
         "acoes": _def(m1=3, m2=7, v1=4, v2=-6, e=1) + [["rodar", 200, 20]]},
        {"nome": "e_quase_limites",
         "acoes": _def(e=0.999) + [["rodar", 5, 5]] + _def(e=0.001) + [["rodar", 5, 5]]
                  + _def(e=0.9989999) + [["rodar", 5, 5]] + _def(e=0.0010001) + [["rodar", 5, 5]]},
        # muitos reinícios com velocidade 0,1x
        {"nome": "lento",
         "acoes": [["vel", 0.1], ["rodar", 100, 25], ["vel", 0.0], ["rodar", 5, 5]]},
        # todas as massas/velocidades extremos combinados
        {"nome": "extremos_combinados",
         "acoes": _def(m1=0.5, m2=10, v1=10, v2=-10, e=1) + [["rodar", 300, 20]]
                  + _def(m1=10, m2=0.5, v1=10, v2=10, e=0) + [["rodar", 300, 20]]
                  + _def(m1=10, m2=0.5, v1=-10, v2=-10.0, e=0.5) + [["rodar", 300, 20]]},
    ],
}
