"""Cenários adversariais para a revisão de Eletromagnetismo (Inducao e Gerador), formato de
testes/cenarios_extra.py.

Indução, tela padrão 860 x 520: esc = 537,5 px/m, centro da bobina em (430; 187,2); o ímã começa em
xm = -0,45 m, ou seja, X = 188,125 px (meia largura de 48,4 px + 10 de folga para pegar).
"""

_PEGA_IMA = [["ponteiro", "move", 188.125, 187.2], ["ponteiro", "baixo", 188.125, 187.2]]

CENARIOS = {
    "inducao": [
        # mouse antes do primeiro desenho: ainda não há geometria (_geo), ponteiro não faz nada
        {"nome": "elm_ponteiro_antes_de_desenhar",
         "acoes": [["ponteiro", "move", 188.125, 187.2], ["ponteiro", "baixo", 188.125, 187.2],
                   ["ponteiro", "move", 300, 187.2], ["ponteiro", "cima", 300, 187.2], ["rodar", 5, 5]]},
        # pegar o ímã no modo "parado" (e no "oscila") troca o modo para "mouse" via definir
        {"nome": "elm_pegar_no_modo_parado",
         "acoes": [["definir", "modo", "parado"], ["rodar", 3, 3]] + _PEGA_IMA +
                  [["ponteiro", "move", 400, 190], ["rodar", 3, 1], ["ponteiro", "cima", 400, 190],
                   ["rodar", 30, 10]]},
        {"nome": "elm_pegar_no_modo_oscila",
         "acoes": [["definir", "modo", "oscila"], ["definir", "f", 0.2], ["rodar", 2, 2],
                   ["ponteiro", "move", 200, 187.2], ["ponteiro", "baixo", 200, 187.2],
                   ["ponteiro", "move", 500, 150], ["rodar", 5, 1], ["ponteiro", "cima", 500, 150],
                   ["definir", "modo", "oscila"], ["rodar", 60, 10]]},
        # velocidade 0: dt = 0, passo sai logo no início
        {"nome": "elm_vel_zero",
         "acoes": [["definir", "modo", "oscila"], ["vel", 0.0], ["rodar", 10, 5], ["vel", 1.0],
                   ["rodar", 10, 5]]},
        # arrasta além dos limites (±0,75 m) dos dois lados, rápido, com uma espira só (n_vis = 1)
        {"nome": "elm_limites_uma_espira",
         "acoes": [["definir", "N", 1]] + _PEGA_IMA +
                  [["ponteiro", "move", -2000, 187.2], ["rodar", 2, 1], ["ponteiro", "move", 5000, 100],
                   ["rodar", 2, 1], ["ponteiro", "move", 430, 187.2], ["rodar", 2, 1],
                   ["ponteiro", "cima", 430, 187.2], ["rodar", 20, 5]]},
        # troca polo, N e B0 no meio do arraste (ao_mudar zera a indução falsa), tema escuro no meio
        {"nome": "elm_muda_ima_durante_arraste",
         "acoes": _PEGA_IMA + [["ponteiro", "move", 330, 187.2], ["rodar", 2, 1],
                               ["definir", "polo", "S"], ["rodar", 2, 1], ["definir", "N", 100],
                               ["definir", "B0", 0.5], ["tema", "escuro"], ["ponteiro", "move", 480, 187.2],
                               ["rodar", 3, 1], ["definir", "f", 3.0], ["ponteiro", "cima", 480, 187.2],
                               ["rodar", 40, 10]]},
        # reiniciar durante o arraste: soltar depois não faz nada (arrastando já é False)
        {"nome": "elm_reiniciar_durante_arraste",
         "acoes": _PEGA_IMA + [["ponteiro", "move", 300, 187.2], ["reiniciar"],
                               ["ponteiro", "move", 320, 187.2], ["ponteiro", "cima", 320, 187.2],
                               ["ponteiro", "move", 188.125, 187.2], ["rodar", 3, 3]]},
        # bordas exatas da região de pegar (|x - X| < 58,375 e |y - ey| < 50; limites abertos)
        {"nome": "elm_borda_da_pega",
         "acoes": [["rodar", 1, 1], ["ponteiro", "move", 246.5, 187.2], ["ponteiro", "baixo", 246.5, 187.2],
                   ["ponteiro", "move", 188.125, 237.2], ["ponteiro", "baixo", 188.125, 237.2],
                   ["ponteiro", "move", 246.4, 237.1], ["ponteiro", "baixo", 246.4, 237.1],
                   ["ponteiro", "move", 600, 237.1], ["rodar", 2, 1], ["ponteiro", "cima", 600, 237.1]]},
        # oscilação rápida, ímã forte, muitas espiras, palco pequeno e passos grandes (k = 1)
        {"nome": "elm_oscila_extremo_palco_pequeno", "W": 320, "H": 240, "tema": "escuro",
         "acoes": [["definir", "modo", "oscila"], ["definir", "f", 3.0], ["definir", "N", 100],
                   ["definir", "B0", 0.5], ["definir", "polo", "S"], ["vel", 5.0], ["rodar", 120, 7]]},
        # arrasta com o tempo parado (dt = 0 não atualiza phi_ant): ao voltar, um salto grande de ε
        {"nome": "elm_arraste_com_tempo_parado",
         "acoes": [["rodar", 2, 2], ["vel", 0.0]] + _PEGA_IMA +
                  [["ponteiro", "move", 430, 187.2], ["rodar", 3, 1], ["ponteiro", "cima", 430, 187.2],
                   ["vel", 1.0], ["rodar", 30, 3]]},
        # palco largo e muito baixo
        {"nome": "elm_palco_largo_baixo", "W": 1400, "H": 90,
         "acoes": [["definir", "modo", "oscila"], ["definir", "N", 7], ["rodar", 60, 6]]},
    ],
    "gerador": [
        # comutador, vista desligada, palco estreito e baixo (s_ins e Yl nos limites)
        {"nome": "elm_cc_sem_vista_estreito", "W": 360, "H": 200,
         "acoes": [["definir", "saida", "cc"], ["definir", "vista", False], ["rodar", 90, 9],
                   ["tema", "escuro"], ["rodar", 30, 10]]},
        # fronteira de "estreito" (W < 600): textos curtos em 599, longos em 600
        {"nome": "elm_fronteira_estreito_599", "W": 599, "H": 400,
         "acoes": [["rodar", 20, 10], ["definir", "saida", "cc"], ["rodar", 20, 10]]},
        {"nome": "elm_fronteira_estreito_600", "W": 600, "H": 400,
         "acoes": [["rodar", 20, 10], ["definir", "saida", "cc"], ["rodar", 20, 10]]},
        # palco minúsculo (esc preso em 40)
        {"nome": "elm_palco_minusculo", "W": 120, "H": 90,
         "acoes": [["definir", "saida", "cc"], ["rodar", 40, 8], ["definir", "saida", "ca"], ["rodar", 40, 8]]},
        # palco enorme e largo
        {"nome": "elm_palco_enorme", "W": 1900, "H": 1000, "tema": "escuro",
         "acoes": [["definir", "f", 3.0], ["definir", "N", 100], ["definir", "B", 1.0], ["rodar", 60, 6]]},
        # tensão minúscula: lâmpada apagada (brilho < 0,02), setas da corrente ainda aparecem
        {"nome": "elm_tensao_minuscula",
         "acoes": [["definir", "N", 1], ["definir", "B", 0.05], ["definir", "f", 0.1], ["rodar", 200, 20],
                   ["definir", "saida", "cc"], ["rodar", 200, 20]]},
        # muitos passos grandes: theta dá muitas voltas (mod 2π acumulado) e a fase cresce muito
        {"nome": "elm_muitas_voltas",
         "acoes": [["definir", "f", 2.9], ["vel", 7.0], ["rodar", 900, 90], ["definir", "saida", "cc"],
                   ["rodar", 300, 60]]},
        # velocidade 0 e troca de saída/vista parada
        {"nome": "elm_parado_trocas",
         "acoes": [["rodar", 17, 17], ["vel", 0.0], ["definir", "saida", "cc"], ["definir", "vista", False],
                   ["rodar", 3, 3], ["definir", "vista", True], ["vel", 1.0], ["rodar", 20, 5]]},
    ],
}
