// Classe base das simulações. Tradução de nucleo/sim.py.
//
// Diferença em relação ao Python: os textos (título, teoria, desafios…), a configuração do
// gráfico e a lista de controles NÃO são repetidos aqui. Eles vêm de js/dados.js, gerado a
// partir das classes Python por ferramentas/exportar_dados.py. A classe JS só traz o código:
// física (passo), desenho (desenhar), medidas, mouse etc.
//
// Toda classe declara   static id = "..."   (o mesmo id da classe Python) e é registrada com
// registrar_sim(Classe). Crie as instâncias com  nova_sim(Classe)  (nunca só com new): assim os
// campos da subclasse já existem quando reiniciar() roda, como no Python.
"use strict";

// Gravidade de alguns astros, usada em várias simulações
var GRAVIDADES = [
  [9.8, "Terra (9,8 m/s²)"],
  [1.62, "Lua (1,62 m/s²)"],
  [3.71, "Marte (3,71 m/s²)"],
  [24.8, "Júpiter (24,8 m/s²)"],
];

/** Controle vindo de js/dados.js, com o mesmo texto(v) do Slider em Python. */
function _controle(d) {
  const par = Object.assign({}, d);
  if (par.tipo === "escolha") par.opcoes = d.opcoes.map(o => [o[0], o[1]]);
  par.texto = v => fmt(v, par.casas, par.unidade);
  return par;
}

class Simulacao {
  /** Copia para a instância os dados da simulação (vindos do Python) e a deixa pronta. */
  _iniciar() {
    const d = DADOS.sims[this.constructor.id];
    if (!d) throw new Error(`simulação sem dados em js/dados.js: ${this.constructor.id}`);
    this.id = d.id;
    for (const k of ["titulo", "area", "resumo", "teoria", "desafios", "dica", "grafico",
      "escala_tempo", "unidade_tempo", "subpassos"]) {
      if (!Object.prototype.hasOwnProperty.call(this, k)) this[k] = d[k];
    }
    this._params = d.parametros.map(_controle);
    this.p = {};
    for (const par of this._params) if (par.tipo !== "acao") this.p[par.nome] = par.valor;
    this._alterados = new Set();
    this.cursor = "default";
    this.reset();
    return this;
  }

  // ----- chamados pela interface -----
  reset() {
    this.t = 0.0;
    this.terminou = false;
    this.reiniciar();
  }

  /** Altera um parâmetro por dentro da simulação (ex.: ao arrastar) e avisa a interface. */
  definir(nome, valor) {
    this.p[nome] = valor;
    this._alterados.add(nome);
  }

  texto_tempo() {
    const [nome, fator] = this.unidade_tempo;
    return `t = ${fmt(this.t * fator, 2)} ${nome}`;
  }

  janela_grafico() {
    return (this.grafico || {}).janela;
  }

  // ----- para as subclasses -----
  reiniciar() {}
  ao_mudar(nome) {}
  acao(nome) {}
  passo(dt) {}
  desenhar(tela) { tela.limpar(); }
  /** Lista de [rótulo, valor_texto]. Rótulo começando com '#' vira subtítulo. */
  medidas() { return []; }
  amostra() { return null; }
  /** tipo: 'baixo', 'move' ou 'cima'; (x, y) em pixels do palco. */
  ponteiro(tipo, x, y) {}

  /** Chamado depois que o tema (claro/escuro) muda, já com a paleta COR nova.
   *  O padrão descarta a camada em cache guardada em this._chave. */
  tema_mudou() {
    if ("_chave" in this) this._chave = null;
  }
}

function fundo_padrao(tela, passo = 40) {
  tela.limpar(COR.fundo);
  tela.grade(passo);
}

/** Cria uma simulação pronta para usar (equivale a  Classe()  no Python). */
function nova_sim(Classe) {
  return new Classe()._iniciar();
}

// Catálogo das simulações já traduzidas para JavaScript: id → classe.
var SIMS_JS = {};
// Funções e constantes que um módulo de sims/ oferece aos outros (como o import do Python).
var MODULOS = {};

function registrar_sim(Classe) {
  if (!Classe.id) throw new Error("simulação sem static id");
  SIMS_JS[Classe.id] = Classe;
}
