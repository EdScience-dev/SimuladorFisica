"""Cenários adversariais para a revisão do Pendulo (formato de testes/cenarios_extra.py).

Tela padrão 860 x 520: esc = 338, pivô em (430, 52); a 20° e L = 1 m a massa fica em ~(545,6; 369,6).
"""

_PEGA = [["rodar", 2, 2], ["ponteiro", "move", 545.6, 369.6], ["ponteiro", "baixo", 545.6, 369.6]]

CENARIOS = {
    "pendulo": [
        # troca de tema no meio do arraste (massa âmbar, setas com halo / sem halo)
        {"nome": "rev_tema_no_meio_do_arraste",
         "acoes": _PEGA + [["ponteiro", "move", 600, 300], ["rodar", 2, 1], ["tema", "escuro"],
                           ["ponteiro", "move", 300, 320], ["rodar", 2, 1], ["tema", "claro"],
                           ["ponteiro", "cima", 300, 320], ["rodar", 60, 10]]},
        # arrasta exatamente para o pivô (atan2(0, 0)), logo acima (atan2(0, -22) = pi -> limite),
        # um pouco à esquerda (atan2(-1e-9, -22) ~ -pi -> limite negativo) e solta lá
        {"nome": "rev_pivo_exato_e_limites",
         "acoes": _PEGA + [["ponteiro", "move", 430, 52], ["rodar", 1, 1],
                           ["ponteiro", "move", 430, 30], ["rodar", 1, 1],
                           ["ponteiro", "move", 429.999999999, 30], ["rodar", 1, 1],
                           ["ponteiro", "move", 430.000000001, 52], ["rodar", 1, 1],
                           ["ponteiro", "move", 300, 52], ["rodar", 1, 1],
                           ["ponteiro", "cima", 300, 52], ["rodar", 120, 20]]},
        # palco minúsculo: tudo cabe no raio de 30 px da massa
        {"nome": "rev_palco_minusculo", "W": 40, "H": 30,
         "acoes": [["rodar", 3, 1], ["ponteiro", "move", 26.7, 21.3], ["ponteiro", "baixo", 26.7, 21.3],
                   ["ponteiro", "move", 5, 25], ["rodar", 2, 1], ["ponteiro", "cima", 5, 25],
                   ["rodar", 60, 15]]},
        # palco largo e baixo, tema escuro
        {"nome": "rev_palco_largo_baixo", "W": 1400, "H": 120, "tema": "escuro",
         "acoes": [["definir", "L", 3.0], ["definir", "ang0", 90], ["rodar", 120, 20]]},
        # Júpiter, fio curto, amortecimento máximo, passos enormes: amplitude cai a quase zero
        # (T medido com cruzamentos de valores minúsculos; subnormais no fim)
        {"nome": "rev_jupiter_amortecido_muito_longo",
         "acoes": [["definir", "g", 24.8], ["definir", "L", 0.2], ["definir", "b", 0.5],
                   ["definir", "ang0", 90], ["vel", 100.0], ["rodar", 2500, 250]]},
        # Lua, fio longo, 90°, sem amortecimento, muito tempo (acúmulo de erro e T medido)
        {"nome": "rev_lua_longo_sem_atrito",
         "acoes": [["definir", "g", 1.62], ["definir", "L", 3.0], ["definir", "ang0", 90],
                   ["vel", 50.0], ["rodar", 1500, 150]]},
        # mudar L (reinicia) durante o arraste: cursor fica "grabbing", soltar não faz nada
        {"nome": "rev_definir_L_durante_arraste",
         "acoes": _PEGA + [["ponteiro", "move", 600, 300], ["definir", "L", 3.0],
                           ["ponteiro", "move", 650, 300], ["rodar", 2, 1],
                           ["ponteiro", "cima", 650, 300], ["rodar", 10, 5],
                           ["ponteiro", "move", 568.7, 433.1], ["ponteiro", "baixo", 568.7, 433.1],
                           ["ponteiro", "move", 200, 200], ["ponteiro", "cima", 200, 200],
                           ["rodar", 30, 10]]},
        # mudar massa e amortecimento (não reiniciam) durante o arraste, desligar forças, vel 0
        {"nome": "rev_m_b_forcas_durante_arraste",
         "acoes": _PEGA + [["ponteiro", "move", 700, 200], ["definir", "m", 5.0], ["definir", "b", 0.5],
                           ["rodar", 2, 1], ["definir", "forcas", False], ["rodar", 2, 1],
                           ["definir", "forcas", True], ["vel", 0.0],
                           ["ponteiro", "cima", 700, 200], ["rodar", 5, 1], ["vel", 1.0],
                           ["rodar", 60, 10]]},
        # baixo duas vezes, cima sem ter pegado, baixo longe
        {"nome": "rev_cliques_repetidos",
         "acoes": _PEGA + [["ponteiro", "baixo", 545.6, 369.6], ["ponteiro", "cima", 545.6, 369.6],
                           ["ponteiro", "cima", 545.6, 369.6], ["ponteiro", "baixo", 10, 10],
                           ["ponteiro", "move", 10, 10], ["ponteiro", "cima", 10, 10], ["rodar", 10, 5]]},
        # solta perto do limiar |θ| = 0,02 rad (arco do ângulo some/aparece) e a 2,5° (empate do round?)
        {"nome": "rev_limiar_arco",
         "acoes": _PEGA + [["ponteiro", "move", 430 + 400 * 0.0199973, 52 + 400 * 0.9998], ["rodar", 1, 1],
                           ["ponteiro", "move", 430 + 400 * 0.0200027, 52 + 400 * 0.9998], ["rodar", 1, 1],
                           ["ponteiro", "move", 430 + 400 * 0.043619387, 52 + 400 * 0.999048221],
                           ["ponteiro", "cima", 430 + 400 * 0.043619387, 52 + 400 * 0.999048221],
                           ["rodar", 30, 10]]},
        # dark, forças, ângulo máximo arrastado para a esquerda (T negativa, seta ao contrário)
        {"nome": "rev_escuro_acima_do_pivo", "tema": "escuro",
         "acoes": _PEGA + [["ponteiro", "move", 300, 0], ["rodar", 3, 1], ["ponteiro", "cima", 300, 0],
                           ["rodar", 90, 10]]},
    ],
}
