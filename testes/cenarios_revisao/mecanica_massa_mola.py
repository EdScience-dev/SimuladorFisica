"""Cenários adversariais para massa_mola (revisão independente)."""

# Tela padrão 860 x 520: esc = 516, x_eq = 473, y_chao = 234; m = 1 -> lado = 50.
_BX = 473 + 0.3 * 516          # centro do bloco em x = 0,3 m (mesma conta do Python)
_Y = 234 - 25                  # meio do bloco

CENARIOS = {
    "massa_mola": [
        # arrasta exatamente até x = 0 (F = -0.0, seta de tamanho zero), solta parado:
        # E_ref = max(0, 1e-9); depois muda k e m (ao_mudar com energia zero)
        {"nome": "adv_solta_no_centro",
         "acoes": [["definir", "forca", True], ["ponteiro", "move", _BX, _Y], ["ponteiro", "baixo", _BX, _Y],
                   ["ponteiro", "move", 473.0, _Y], ["rodar", 2, 1], ["ponteiro", "cima", 473.0, _Y],
                   ["rodar", 10, 5], ["definir", "k", 100], ["definir", "m", 0.2],
                   ["rodar", 10, 5], ["ponteiro", "move", 473.0, _Y], ["ponteiro", "move", 300.0, _Y]]},
        # troca de tema, reinício e mudança de k/m/A no meio do arraste; segundo "baixo" sem "cima"
        {"nome": "adv_tema_e_reinicio_no_arraste",
         "acoes": [["definir", "forca", True], ["ponteiro", "baixo", _BX, _Y], ["ponteiro", "move", _BX + 40, _Y],
                   ["tema", "escuro"], ["rodar", 3, 1], ["definir", "k", 5], ["definir", "m", 5],
                   ["ponteiro", "move", _BX + 60, _Y + 5], ["ponteiro", "baixo", _BX + 60, _Y + 5],
                   ["ponteiro", "move", _BX - 300, _Y], ["tema", "claro"], ["rodar", 2, 1],
                   ["reiniciar"], ["ponteiro", "move", _BX, _Y], ["ponteiro", "cima", _BX, _Y],
                   ["rodar", 5, 5], ["definir", "A", 0.05], ["ponteiro", "baixo", 473 + 0.05 * 516, _Y],
                   ["definir", "A", 0.5], ["ponteiro", "move", 600, 100], ["ponteiro", "cima", 600, 100],
                   ["rodar", 30, 10]]},
        # extremos combinados: k=100, m=0,2, b=2, A=0,5, 4x por muito tempo (energia vai a zero)
        {"nome": "adv_extremos_combinados_longo",
         "acoes": [["definir", "A", 0.5], ["definir", "k", 100], ["definir", "m", 0.2], ["definir", "b", 2],
                   ["vel", 4.0], ["rodar", 1200, 100], ["definir", "b", 0], ["rodar", 30, 10],
                   ["vel", 0.0], ["rodar", 3, 1], ["vel", 0.1], ["rodar", 10, 5]]},
        # k=5, m=5 (oscilação lenta, rótulos F e v perto do limiar), A pequena
        {"nome": "adv_lento_limiar_rotulos",
         "acoes": [["definir", "A", 0.4], ["definir", "k", 5], ["definir", "m", 5], ["rodar", 400, 7]]},
        # caixas desligadas e religadas no meio do arraste
        {"nome": "adv_caixas",
         "acoes": [["definir", "energia", False], ["definir", "forca", False], ["rodar", 5, 5],
                   ["ponteiro", "baixo", _BX, _Y], ["ponteiro", "move", 200, _Y],
                   ["definir", "forca", True], ["definir", "energia", True], ["ponteiro", "cima", 200, _Y],
                   ["rodar", 20, 5]]},
    ],
}

# palcos minúsculos / estreitos / largos (geometria degenerada: mola invertida, barras de largura negativa)
for _W, _H in ((120, 90), (1, 1), (200, 60), (1600, 300), (500, 900)):
    _esc, _xeq, _yc = _W * 0.3 / 0.5, _W * 0.55, _H * 0.45
    _bx = _xeq + 0.3 * _esc
    CENARIOS["massa_mola"].append(
        {"nome": f"adv_palco_{_W}x{_H}", "W": _W, "H": _H, "tema": "escuro" if _W % 2 else "claro",
         "acoes": [["rodar", 3, 1], ["ponteiro", "move", _bx, _yc - 10], ["ponteiro", "baixo", _bx, _yc - 10],
                   ["ponteiro", "move", _bx - 2 * _W, _yc - 10], ["rodar", 2, 1],
                   ["ponteiro", "cima", _bx - 2 * _W, _yc - 10], ["definir", "m", 5], ["rodar", 60, 6]]})
