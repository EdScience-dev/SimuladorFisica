"""Catálogo de simulações, agrupadas por área (ordem em que aparecem no menu).

Para acrescentar uma área nova: crie o módulo em sims/, defina a lista SIMS nele,
importe aqui e acrescente o arquivo em pyscript.toml.
"""
from . import eletricidade, eletromagnetismo, magnetismo, mecanica, ondas, termodinamica

AREAS = [
    ("Mecânica", mecanica.SIMS),
    ("Eletricidade", eletricidade.SIMS),
    ("Magnetismo", magnetismo.SIMS),
    ("Eletromagnetismo", eletromagnetismo.SIMS),
    ("Ondas e Óptica", ondas.SIMS),
    ("Termodinâmica", termodinamica.SIMS),
]
