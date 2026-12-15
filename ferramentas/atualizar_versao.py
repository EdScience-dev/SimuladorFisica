"""Carimba um numero de versao novo nos arquivos locais das paginas (estilo.css?v=..., js/...?v=...).

Por que: o GitHub Pages deixa o navegador guardar CSS e JS em cache por ate 10 minutos. Logo depois
de publicar, o visitante pode receber o HTML novo com o CSS/JS antigo (foi o que deixou o selo
EdScience gigante). Com um ?v= diferente a cada publicacao, o navegador busca os arquivos novos.

Uso (antes do commit/push):  py ferramentas/atualizar_versao.py
"""
import io
import os
import re
import time

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGINAS = ("index.html", "python.html")
# CSS e JS locais. O main.py da versao Python fica de fora: o PyScript busca os outros .py
# pelo pyscript.toml, sem versao, entao nao adiantaria.
PADRAO = re.compile(r'((?:href|src)="(?:\./)?(?:estilo\.css|js/[^"?]+\.js))(?:\?v=[^"]*)?"')


def main():
    versao = time.strftime("%Y%m%d%H%M")
    for nome in PAGINAS:
        caminho = os.path.join(RAIZ, nome)
        with io.open(caminho, encoding="utf-8", newline="") as f:
            texto = f.read()
        novo, n = PADRAO.subn(lambda m: f'{m.group(1)}?v={versao}"', texto)
        with io.open(caminho, "w", encoding="utf-8", newline="") as f:
            f.write(novo)
        print(f"{nome}: {n} arquivos com ?v={versao}")


if __name__ == "__main__":
    main()
