"""Cenários adversariais para a revisão de Ondas e Óptica (formato de testes/cenarios_extra.py).

Tela padrão 860 x 520.
  Refracao: origem (430, 260), comp = 239,2 px; com th1 = 40° o laser fica em ~(276,2; 76,8).
  Lentes:   esc = 860/116 = 7,4138 px/cm, centro (430, 286); objeto (p = 35, o = 6) em x ~ 170,5,
            vai de y = 286 até y ~ 241,5.
  Interferencia: esc = 21,5 px/cm; S1 = (5 cm, Hcm/2 - d/2) -> (107,5; ~194) e S2 -> (107,5; ~323).
"""

CENARIOS = {
    "corda": [
        # pulso único: vários pulsos seguidos, ponta livre e depois sem reflexão, amortecimento zero
        {"nome": "ond_pulsos_pontas",
         "acoes": [["definir", "fonte", "pulso"], ["definir", "gama", 0.0], ["rodar", 40, 10],
                   ["acao", "pulso"], ["rodar", 10, 5], ["acao", "pulso"], ["definir", "ponta", "livre"],
                   ["rodar", 120, 20], ["definir", "ponta", "aberta"], ["acao", "pulso"],
                   ["rodar", 200, 25], ["definir", "f", 0.2], ["acao", "pulso"], ["rodar", 200, 40]]},
        # ressonância (f1 = v/2L = 0,125 Hz não existe no slider; f = 0,25*4 = 1,0 Hz com v = 2: n = 8)
        # sem amortecimento: amplitude cresce e a escala vertical se ajusta (régua 10 cm -> 5 cm)
        {"nome": "ond_ressonancia_escala",
         "acoes": [["definir", "gama", 0.0], ["definir", "A", 20], ["definir", "v", 4.0],
                   ["definir", "f", 1.0], ["vel", 4.0], ["rodar", 600, 60]]},
        # ação "pulso" com a fonte contínua (só guarda t_pulso), régua desligada, f máximo / v mínimo
        {"nome": "ond_acao_pulso_continua",
         "acoes": [["rodar", 20, 10], ["acao", "pulso"], ["definir", "regua", False], ["rodar", 20, 10],
                   ["definir", "regua", True], ["definir", "v", 5.0], ["definir", "f", 0.2],
                   ["rodar", 30, 10], ["definir", "v", 1.0], ["definir", "f", 3.0], ["rodar", 30, 10]]},
        # palco minúsculo e palco largo/baixo, tema escuro
        {"nome": "ond_palco_minusculo", "W": 40, "H": 30,
         "acoes": [["rodar", 60, 15], ["definir", "ponta", "livre"], ["rodar", 30, 15],
                   ["definir", "ponta", "aberta"], ["rodar", 30, 15]]},
        {"nome": "ond_palco_largo_baixo", "W": 1400, "H": 120, "tema": "escuro",
         "acoes": [["rodar", 90, 15], ["tema", "claro"], ["rodar", 30, 15]]},
        # passos enormes (vários passos internos por quadro) e reinício no meio
        {"nome": "ond_vel_alta_reinicio",
         "acoes": [["vel", 20.0], ["rodar", 60, 10], ["reiniciar"], ["definir", "fonte", "pulso"],
                   ["rodar", 60, 10], ["reiniciar"], ["rodar", 30, 10]]},
    ],
    "interferencia": [
        # mouse com a fonte 2 desligada (sem Δ), depois religada; mouse à direita (texto alinhado à direita)
        {"nome": "ond_mouse_fonte2_desligada",
         "acoes": [["definir", "fonte2", False], ["ponteiro", "move", 400, 200], ["rodar", 5, 5],
                   ["ponteiro", "baixo", 700, 300], ["rodar", 5, 5], ["definir", "fonte2", True],
                   ["ponteiro", "move", 700, 300], ["rodar", 5, 5]]},
        # oposição de fase: mouse na linha central (Δ = 0 -> destrutiva), em Δ = λ/2 e intermediário
        {"nome": "ond_fase180_mouse",
         "acoes": [["definir", "fase", 180], ["ponteiro", "move", 600, 258], ["rodar", 3, 3],
                   ["ponteiro", "move", 300, 150], ["rodar", 3, 3], ["ponteiro", "move", 500, 60],
                   ["rodar", 3, 3], ["definir", "modo", "intens"], ["ponteiro", "move", 820, 500],
                   ["rodar", 3, 3], ["definir", "fase", 0], ["rodar", 3, 3]]},
        # mouse exatamente sobre S1 e S2, fontes coincidentes (d = 0), mouse fora do palco
        {"nome": "ond_mouse_nas_fontes_d0",
         "acoes": [["rodar", 2, 2], ["ponteiro", "move", 107.5, 194.0], ["rodar", 2, 2],
                   ["definir", "d", 0], ["ponteiro", "move", 107.5, 258.0], ["rodar", 2, 2],
                   ["ponteiro", "move", -50, 900], ["rodar", 2, 2], ["ponteiro", "cima", 2000, -10],
                   ["rodar", 2, 2]]},
        # intensidade média + troca de tema (refaz LUTs e buf_int), depois volta às ondas
        {"nome": "ond_intens_troca_tema",
         "acoes": [["definir", "modo", "intens"], ["rodar", 5, 5], ["tema", "escuro"], ["rodar", 5, 5],
                   ["definir", "lam", 1.0], ["definir", "d", 16], ["rodar", 3, 3], ["tema", "claro"],
                   ["definir", "modo", "onda"], ["rodar", 10, 5], ["tema", "escuro"], ["rodar", 10, 5]]},
        # palco minúsculo (gh = 2 no mínimo) e palco largo/baixo, palco alto/estreito
        {"nome": "ond_palco_minusculo", "W": 40, "H": 2,
         "acoes": [["rodar", 10, 5], ["ponteiro", "move", 20, 1], ["definir", "modo", "intens"],
                   ["rodar", 5, 5]]},
        {"nome": "ond_palco_largo_baixo", "W": 1400, "H": 120, "tema": "escuro",
         "acoes": [["rodar", 20, 5], ["ponteiro", "move", 1300, 60], ["rodar", 5, 5]]},
        {"nome": "ond_palco_alto_estreito", "W": 300, "H": 900,
         "acoes": [["rodar", 20, 5], ["definir", "d", 16], ["definir", "fase", 180], ["rodar", 10, 5]]},
        # tempo longo (fase w grande) a velocidade alta
        {"nome": "ond_tempo_longo",
         "acoes": [["vel", 50.0], ["rodar", 400, 100]]},
    ],
    "refracao": [
        # mouse antes de qualquer desenho (sem _laser): nada acontece
        {"nome": "ond_ponteiro_antes_de_desenhar",
         "acoes": [["ponteiro", "move", 276.2, 76.8], ["ponteiro", "baixo", 276.2, 76.8],
                   ["ponteiro", "cima", 276.2, 76.8], ["rodar", 2, 1]]},
        # arrasta o laser: pega exatamente nele, vai à direita da normal (abs), abaixo da superfície
        # (não muda), quase rasante (89°) e na vertical (0°)
        {"nome": "ond_arrasta_laser",
         "acoes": [["rodar", 2, 2], ["ponteiro", "move", 276.2, 76.8], ["ponteiro", "baixo", 276.2, 76.8],
                   ["ponteiro", "move", 600, 100], ["rodar", 1, 1], ["ponteiro", "move", 600, 400],
                   ["rodar", 1, 1], ["ponteiro", "move", 10, 259.9], ["rodar", 1, 1],
                   ["ponteiro", "move", 430, 20], ["rodar", 1, 1], ["ponteiro", "move", 430, 260],
                   ["rodar", 1, 1], ["ponteiro", "cima", 430, 20], ["ponteiro", "move", 430, 20],
                   ["rodar", 2, 1]]},
        # reflexão total: água -> ar, perto do ângulo limite (48,75°), arrastando
        {"nome": "ond_limite_reflexao_total",
         "acoes": [["definir", "n1", 1.33], ["definir", "n2", 1.0], ["definir", "th1", 48],
                   ["rodar", 3, 3], ["definir", "th1", 49], ["rodar", 3, 3], ["definir", "refl", False],
                   ["rodar", 3, 3], ["definir", "angulos", False], ["rodar", 3, 3], ["definir", "th1", 0],
                   ["rodar", 3, 3]]},
        # n1 = 2, n2 = 1, θ1 = 30°: sin(30°) = 0,49999999999999994 -> s2 logo abaixo de 1 (θ2 ~ 90°)
        {"nome": "ond_s2_quase_um",
         "acoes": [["definir", "n1", 2.0], ["definir", "n2", 1.0], ["definir", "th1", 30], ["rodar", 3, 3],
                   ["definir", "th1", 31], ["rodar", 3, 3]]},
        # meios iguais (R = 0: raio refletido some), diamante -> ar, materiais com nome perto do limite
        {"nome": "ond_meios_iguais_materiais",
         "acoes": [["definir", "n2", 1.0], ["rodar", 3, 3], ["definir", "n1", 2.42], ["definir", "th1", 24],
                   ["rodar", 3, 3], ["definir", "n1", 1.35], ["definir", "n2", 1.38], ["rodar", 3, 3],
                   ["definir", "n1", 1.4], ["definir", "n2", 1.57], ["rodar", 3, 3],
                   ["definir", "n1", 1.31], ["definir", "n2", 1.52], ["rodar", 3, 3]]},
        # clicar abaixo da superfície (não pega), clicar no meio 1 longe do laser (pega), palco minúsculo
        {"nome": "ond_cliques_fora", "tema": "escuro",
         "acoes": [["rodar", 2, 2], ["ponteiro", "baixo", 600, 400], ["ponteiro", "move", 200, 100],
                   ["rodar", 1, 1], ["ponteiro", "cima", 200, 100], ["ponteiro", "baixo", 800, 100],
                   ["ponteiro", "move", 200, 100], ["rodar", 1, 1], ["ponteiro", "cima", 200, 100],
                   ["ponteiro", "baixo", 100, 100], ["ponteiro", "move", 150, 150], ["rodar", 1, 1],
                   ["ponteiro", "cima", 150, 150]]},
        {"nome": "ond_palco_minusculo", "W": 40, "H": 30,
         "acoes": [["rodar", 2, 2], ["ponteiro", "baixo", 10, 5], ["ponteiro", "move", 30, 2],
                   ["rodar", 1, 1], ["ponteiro", "cima", 30, 2], ["rodar", 2, 1]]},
    ],
    "lentes": [
        # mouse antes de qualquer desenho (sem _geo): nada acontece
        {"nome": "ond_ponteiro_antes_de_desenhar",
         "acoes": [["ponteiro", "move", 170.5, 270], ["ponteiro", "baixo", 170.5, 270],
                   ["ponteiro", "cima", 170.5, 270], ["rodar", 2, 1]]},
        # objeto exatamente no foco (convergente) e quase no foco; divergente com p = f
        {"nome": "ond_objeto_no_foco",
         "acoes": [["definir", "p", 15], ["rodar", 2, 1], ["definir", "raios", False], ["rodar", 2, 1],
                   ["definir", "raios", True], ["definir", "p", 15.04], ["rodar", 2, 1],
                   ["definir", "p", 15.5], ["rodar", 2, 1], ["definir", "p", 14.5], ["rodar", 2, 1],
                   ["definir", "tipo", "div"], ["definir", "p", 15], ["rodar", 2, 1]]},
        # objeto em 2F (A = -1, "do mesmo tamanho"), imagem virtual (lupa), f grande (2F fora da tela)
        {"nome": "ond_2f_lupa_f_grande",
         "acoes": [["definir", "p", 30], ["rodar", 2, 1], ["definir", "p", 5], ["rodar", 2, 1],
                   ["definir", "f", 30], ["definir", "p", 60], ["rodar", 2, 1], ["definir", "p", 3],
                   ["definir", "o", 10], ["rodar", 2, 1], ["definir", "tipo", "div"], ["rodar", 2, 1]]},
        # arrasta o objeto exatamente: até a lente (p = 3), para fora da tela (p = 60) e solta
        {"nome": "ond_arrasta_objeto",
         "acoes": [["rodar", 2, 1], ["ponteiro", "move", 170.5, 270], ["ponteiro", "baixo", 170.5, 270],
                   ["ponteiro", "move", 318.8, 270], ["rodar", 1, 1], ["ponteiro", "move", 420, 270],
                   ["rodar", 1, 1], ["ponteiro", "move", 900, 270], ["rodar", 1, 1],
                   ["ponteiro", "move", -400, 270], ["rodar", 1, 1], ["ponteiro", "move", 207.6, 10],
                   ["rodar", 1, 1], ["ponteiro", "cima", 207.6, 10], ["ponteiro", "move", 207.6, 10],
                   ["rodar", 1, 1]]},
        # bordas da área de pegar o objeto (ponta da seta e base)
        {"nome": "ond_bordas_do_objeto", "tema": "escuro",
         "acoes": [["rodar", 2, 1], ["ponteiro", "move", 150.6, 300.9], ["ponteiro", "baixo", 150.6, 300.9],
                   ["ponteiro", "cima", 150.6, 300.9], ["ponteiro", "move", 190.4, 227.6],
                   ["ponteiro", "baixo", 190.4, 227.6], ["ponteiro", "move", 300, 250], ["rodar", 1, 1],
                   ["ponteiro", "cima", 300, 250]]},
        # palco minúsculo
        {"nome": "ond_palco_minusculo", "W": 40, "H": 30,
         "acoes": [["rodar", 2, 1], ["ponteiro", "move", 9, 15], ["ponteiro", "baixo", 9, 15],
                   ["ponteiro", "move", 15, 15], ["rodar", 1, 1], ["ponteiro", "cima", 15, 15]]},
    ],
}
