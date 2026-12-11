// Pequenas funções que reproduzem o comportamento do Python onde o JavaScript é diferente.
// As simulações em JS são traduções linha a linha das versões em Python (sims/*.py); usar estas
// funções garante que as duas versões calculem e escrevam exatamente a mesma coisa.
"use strict";

var py = {
  /** a % b do Python: o resultado tem o sinal de b (em JS, tem o sinal de a). */
  mod(a, b) {
    const r = a % b;
    return (r !== 0 && (r < 0) !== (b < 0)) ? r + b : r;
  },

  /** a // b do Python (divisão inteira arredondando para baixo). */
  div(a, b) {
    return Math.floor(a / b);
  },

  /** round(x) do Python: empate exato vai para o par (2,5 → 2; 3,5 → 4). */
  round(x, casas) {
    if (casas !== undefined) {
      return Number(py.fixo(x, casas));
    }
    const f = Math.floor(x);
    const d = x - f;
    if (d === 0.5) return (py.mod(f, 2) === 0) ? f : f + 1;
    return Math.round(x);
  },

  /** f"{x:.{casas}f}" do Python. Igual a toFixed, exceto nos empates exatos (Python: para o par)
   *  e no zero negativo (Python escreve "-0.00"). */
  fixo(x, casas) {
    if (!Number.isFinite(x)) return x > 0 ? "inf" : (x < 0 ? "-inf" : "nan");
    let s = x.toFixed(casas);
    const exato = Math.abs(x).toFixed(100);          // expansão decimal exata do número binário
    const i = exato.indexOf(".");
    const resto = exato.slice(i + 1 + casas);
    if (resto[0] === "5" && /^50*$/.test(resto)) {   // empate exato: o Python arredonda para o par
      const cortado = exato.slice(0, casas > 0 ? i + 1 + casas : i);
      const ult = Number(cortado[cortado.length - 1]);
      if (ult % 2 === 0) s = (x < 0 ? "-" : "") + cortado;
    }
    if ((x < 0 || Object.is(x, -0)) && s[0] !== "-") s = "-" + s;
    return s;
  },

  /** int(x) do Python (trunca em direção ao zero). */
  int(x) {
    return Math.trunc(x);
  },

  /** range(a, b, passo) do Python, como lista. */
  range(a, b, passo) {
    if (b === undefined) { b = a; a = 0; }
    passo = passo || 1;
    const r = [];
    if (passo > 0) for (let i = a; i < b; i += passo) r.push(i);
    else for (let i = a; i > b; i += passo) r.push(i);
    return r;
  },

  /** sum() do Python (soma na mesma ordem, da esquerda para a direita). */
  sum(lista) {
    let s = 0;
    for (const v of lista) s += v;
    return s;
  },

  /** Quantidade de caracteres como o len() do Python (conta pontos de código, não unidades UTF-16). */
  len(txt) {
    return Array.from(txt).length;
  },

  /** math.radians / math.degrees (mesma conta do CPython: x * (pi/180) e x * (180/pi)) */
  radians(g) { return g * (Math.PI / 180.0); },
  degrees(r) { return r * (180.0 / Math.PI); },

  /** math.copysign */
  copysign(x, y) {
    const ax = Math.abs(x);
    return (y < 0 || Object.is(y, -0)) ? -ax : ax;
  },

  /** max/min do Python com uma chave (key=...). */
  max_por(lista, chave) {
    let melhor = lista[0], vm = chave(lista[0]);
    for (let i = 1; i < lista.length; i++) {
      const v = chave(lista[i]);
      if (v > vm) { vm = v; melhor = lista[i]; }
    }
    return melhor;
  },
  min_por(lista, chave) {
    let melhor = lista[0], vm = chave(lista[0]);
    for (let i = 1; i < lista.length; i++) {
      const v = chave(lista[i]);
      if (v < vm) { vm = v; melhor = lista[i]; }
    }
    return melhor;
  },
};
