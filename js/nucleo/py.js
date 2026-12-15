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

  /** a // b do Python (divisão inteira arredondando para baixo). Mesma conta do CPython para
   *  floats (parte do resto exato), que pode diferir de Math.floor(a / b) quando a/b arredonda. */
  div(a, b) {
    let mod = a % b;
    let d = (a - mod) / b;
    if (mod && ((b < 0) !== (mod < 0))) {
      mod += b;
      d -= 1.0;
    }
    if (!d) return 0.0;
    let fd = Math.floor(d);
    if (d - fd > 0.5) fd += 1.0;
    return fd;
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

  /** sum() do Python. Desde o Python 3.12, a soma de floats é compensada (Neumaier): o resultado
   *  pode diferir no último dígito de uma soma simples. Aqui é a mesma conta do CPython. */
  sum(lista, inicio = 0) {
    let s = inicio, c = 0.0;
    for (const x of lista) {
      const t = s + x;
      if (Math.abs(s) >= Math.abs(x)) c += (s - t) + x;
      else c += (x - t) + s;
      s = t;
    }
    if (c && Number.isFinite(c)) s += c;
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

  /** random.Random(semente) do Python: mesmo gerador (Mersenne Twister) e mesma semente, então
   *  sai exatamente a mesma sequência de números. Só random() e uniform(a, b). */
  Random(semente) {
    const mt = new Uint32Array(624);
    let mti = 625;
    const init_genrand = s => {
      mt[0] = s >>> 0;
      for (mti = 1; mti < 624; mti++) {
        const p = mt[mti - 1] ^ (mt[mti - 1] >>> 30);
        mt[mti] = (Math.imul(1812433253, p) + mti) >>> 0;
      }
    };
    // random.seed(int): a chave são os blocos de 32 bits de |semente| (init_by_array)
    let n = Math.abs(Math.trunc(semente));
    const chave = [];
    do { chave.push(n % 4294967296); n = Math.floor(n / 4294967296); } while (n > 0);
    init_genrand(19650218);
    let i = 1, j = 0;
    for (let k = Math.max(624, chave.length); k; k--) {
      const p = mt[i - 1] ^ (mt[i - 1] >>> 30);
      mt[i] = ((mt[i] ^ Math.imul(p, 1664525)) + chave[j] + j) >>> 0;
      i++; j++;
      if (i >= 624) { mt[0] = mt[623]; i = 1; }
      if (j >= chave.length) j = 0;
    }
    for (let k = 623; k; k--) {
      const p = mt[i - 1] ^ (mt[i - 1] >>> 30);
      mt[i] = ((mt[i] ^ Math.imul(p, 1566083941)) - i) >>> 0;
      i++;
      if (i >= 624) { mt[0] = mt[623]; i = 1; }
    }
    mt[0] = 0x80000000;
    mti = 624;
    const genrand = () => {
      if (mti >= 624) {
        for (let kk = 0; kk < 624; kk++) {
          const y = (mt[kk] & 0x80000000) | (mt[(kk + 1) % 624] & 0x7fffffff);
          mt[kk] = mt[(kk + 397) % 624] ^ (y >>> 1) ^ ((y & 1) ? 0x9908b0df : 0);
        }
        mti = 0;
      }
      let y = mt[mti++];
      y ^= (y >>> 11);
      y ^= (y << 7) & 0x9d2c5680;
      y ^= (y << 15) & 0xefc60000;
      y ^= (y >>> 18);
      return y >>> 0;
    };
    const random = () => {
      const a = genrand() >>> 5, b = genrand() >>> 6;
      return (a * 67108864.0 + b) * (1.0 / 9007199254740992.0);
    };
    return { random, uniform: (a, b) => a + (b - a) * random() };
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
