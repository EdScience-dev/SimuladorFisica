"""Cenários adversariais para o lançamento oblíquo (revisão independente)."""


def _voo(ang=None, v0=None, h0=None, quadros=400, cada=100):
    a = []
    if ang is not None:
        a.append(["definir", "ang", ang])
    if v0 is not None:
        a.append(["definir", "v0", v0])
    if h0 is not None:
        a.append(["definir", "h0", h0])
    a += [["rodar", quadros, cada], ["reiniciar"]]
    return a


CENARIOS = {
    "lancamento": [
        # empates de arredondamento no rótulo (f"{ang:.0f}°" e fmt(v0, 1)) que vão para o histórico
        {"nome": "rev_rotulo_empates",
         "acoes": [["vel", 4.0]] + _voo(0.5, 20.25) + _voo(2.5, 20.35) + _voo(44.5, 0.25)
                  + _voo(89.5, 39.95) + _voo(1.5, 1.05) + _voo(60.5, 12.45) + [["rodar", 2, 1]]},
        # ângulo não inteiro (radians) e valores fora da faixa do slider
        {"nome": "rev_fora_da_faixa",
         "acoes": [["definir", "v0", 0], ["rodar", 30, 10], ["definir", "v0", 0.4], ["rodar", 30, 10],
                   ["definir", "ang", 33.3], ["definir", "v0", 45.7], ["rodar", 200, 50],
                   ["definir", "ang", 95], ["rodar", 200, 50], ["definir", "ang", -0.4],
                   ["definir", "h0", 3], ["rodar", 100, 20], ["reiniciar"], ["rodar", 2, 1]]},
        # palco minúsculo (escala zero e negativa)
        {"nome": "rev_palco_86", "W": 86, "H": 200,
         "acoes": [["definir", "h0", 10], ["rodar", 200, 50], ["reiniciar"], ["rodar", 20, 10]]},
        {"nome": "rev_palco_negativo", "W": 40, "H": 30,
         "acoes": [["definir", "h0", 10], ["rodar", 200, 50], ["reiniciar"], ["rodar", 20, 10]]},
        {"nome": "rev_palco_alto_estreito", "W": 120, "H": 900, "tema": "escuro",
         "acoes": [["definir", "ang", 90], ["definir", "v0", 40], ["rodar", 400, 50]]},
        # voo muito longo (Lua, 90°, 40 m/s, 30 m): rastro grande, muitas marcas
        {"nome": "rev_lua_vertical_longo",
         "acoes": [["definir", "g", 1.62], ["definir", "ang", 90], ["definir", "v0", 40],
                   ["definir", "h0", 30], ["vel", 4.0], ["rodar", 900, 150], ["reiniciar"],
                   ["definir", "ang", 89], ["rodar", 900, 150], ["reiniciar"], ["rodar", 3, 1]]},
        # resistência do ar nos extremos, Júpiter
        {"nome": "rev_ar_jupiter",
         "acoes": [["definir", "ar", True], ["definir", "g", 24.8], ["definir", "v0", 40],
                   ["definir", "ang", 80], ["definir", "h0", 30], ["rodar", 400, 25], ["reiniciar"],
                   ["definir", "ang", 0], ["rodar", 400, 25], ["reiniciar"], ["rodar", 2, 1]]},
        # passos grandes, nulos e negativos
        {"nome": "rev_vel_extremas",
         "acoes": [["vel", 0.0], ["rodar", 3, 1], ["vel", -1.0], ["rodar", 20, 5], ["vel", 100.0],
                   ["rodar", 5, 1], ["reiniciar"], ["definir", "h0", 30], ["definir", "ang", 0],
                   ["vel", 37.0], ["rodar", 5, 1], ["reiniciar"], ["rodar", 2, 1]]},
        # comparar desligado, limpar no meio do voo, vetores desligados, tema no meio
        {"nome": "rev_historico_controles",
         "acoes": [["vel", 4.0]] + _voo(30) + _voo(60) + [
                   ["definir", "comparar", False]] + _voo(45) + [
                   ["definir", "comparar", True], ["rodar", 10, 5], ["acao", "limpar"],
                   ["rodar", 400, 100], ["tema", "escuro"], ["definir", "vetores", False],
                   ["reiniciar"], ["definir", "ar", True], ["rodar", 400, 100],
                   ["definir", "g", 3.71], ["rodar", 400, 100], ["tema", "claro"],
                   ["acao", "limpar"], ["rodar", 2, 1]]},
        # 0° do chão: cai no primeiro passo; reiniciar logo depois (rastro curto, não vai para o histórico)
        {"nome": "rev_zero_grau_chao",
         "acoes": [["definir", "ang", 0], ["rodar", 3, 1], ["reiniciar"], ["rodar", 3, 1],
                   ["definir", "v0", 1], ["definir", "ang", 3], ["rodar", 60, 10], ["reiniciar"],
                   ["rodar", 2, 1]]},
        # mouse não faz nada, mas confere cursor
        {"nome": "rev_mouse_no_projetil",
         "acoes": [["rodar", 1, 1], ["ponteiro", "move", 62, 474], ["ponteiro", "baixo", 62, 474],
                   ["ponteiro", "move", 300, 200], ["rodar", 2, 1], ["ponteiro", "cima", 300, 200]]},
    ],
}

# libm: sin(45 graus) difere 1 ulp entre CPython/Windows e V8 -> empate de arredondamento no texto
CENARIOS["lancamento"] += [
    {"nome": "rev_empate_sin45_alcance", "acoes": [["definir", "v0", 24.5], ["rodar", 2, 1]]},
    {"nome": "rev_empate_sin45_altura_lua", "acoes": [["definir", "g", 1.62], ["definir", "v0", 13.5], ["rodar", 2, 1]]},
]
