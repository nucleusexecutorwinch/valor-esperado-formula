"""Valor esperado (EV) de una apuesta a partir de probabilidad y momio.

Sin dependencias. Las probabilidades van entre 0 y 1.
Uso: python3 ev.py MOMIO PROBABILIDAD_% [MONTO]
     python3 ev.py +120 43 200
"""
import math
import re
import sys

_AMERICANO = re.compile(r"[+-]?(\d+|\d{1,3}(,\d{3})+)")
_DECIMAL = re.compile(r"\d+(\.\d+)?")


def americano_a_decimal(momio):
    """+150 -> 2.5, -110 -> 1.909... Acepta texto o entero."""
    texto = str(momio).strip()
    if not _AMERICANO.fullmatch(texto):
        raise ValueError("El momio americano es un entero con signo, como +150 o -110.")
    n = int(texto.replace(",", ""))
    if abs(n) < 100:
        raise ValueError("No hay momios americanos entre -99 y +99.")
    return 1 + (n / 100 if n > 0 else 100 / -n)


def leer_decimal(momio):
    """Cuota decimal mayor que 1. El separador decimal es el punto."""
    texto = str(momio).strip()
    if not _DECIMAL.fullmatch(texto) or not 1 < float(texto) < math.inf:
        raise ValueError("La cuota decimal es un número mayor que 1, como 2.50.")
    return float(texto)


def cuota_decimal(momio, formato="americano"):
    if formato == "americano":
        return americano_a_decimal(momio)
    if formato == "decimal":
        return leer_decimal(momio)
    raise ValueError("El formato es 'americano' o 'decimal'.")


def _probabilidad(p):
    if not 0 <= p <= 1:
        raise ValueError("La probabilidad va de 0 a 1.")
    return p


def valor_esperado(p, cuota, monto=100):
    """EV = monto * (p * cuota - 1), con cuota decimal."""
    _probabilidad(p)
    if not 1 < cuota < math.inf:
        raise ValueError("La cuota decimal debe ser mayor que 1.")
    if not 0 < monto < math.inf:
        raise ValueError("El monto debe ser mayor que cero.")
    return monto * (p * cuota - 1)


def equilibrio(cuota):
    """Probabilidad con la que el EV es cero."""
    return 1 / cuota


def margen(cuotas):
    """Exceso sobre 100% de las probabilidades implícitas de un mercado completo."""
    if len(cuotas) < 2 or not all(1 < c < math.inf for c in cuotas):
        raise ValueError("Se necesitan al menos dos cuotas decimales mayores que 1.")
    return sum(1 / c for c in cuotas) - 1


def sin_margen(cuotas, metodo="proporcional"):
    """Probabilidades que suman 1, por el método 'proporcional' o de 'potencia'."""
    total = 1 + margen(cuotas)
    implicitas = [1 / c for c in cuotas]
    if metodo == "proporcional":
        return [q / total for q in implicitas]
    if metodo != "potencia":
        raise ValueError("El método es 'proporcional' o 'potencia'.")
    # Se busca k tal que la suma de q**k sea 1 (la suma baja cuando k sube).
    bajo, alto = 0.0, 1.0
    while sum(q ** alto for q in implicitas) > 1:
        alto *= 2
    for _ in range(200):
        k = (bajo + alto) / 2
        if sum(q ** k for q in implicitas) > 1:
            bajo = k
        else:
            alto = k
    return [q ** alto for q in implicitas]


def ev_con_margen(m, selecciones=1):
    """EV por unidad apostada si el margen m se reparte en proporción.

    Con varias selecciones supone que son independientes y que el parlay
    paga el producto de las cuotas.
    """
    if m < 0 or selecciones < 1:
        raise ValueError("El margen no puede ser negativo y hace falta una selección.")
    return (1 / (1 + m)) ** selecciones - 1


def valor_esperado_tabla(resultados):
    """E(X) para pares (resultado, probabilidad) que cubren todos los casos."""
    for _, p in resultados:
        _probabilidad(p)
    if not math.isclose(sum(p for _, p in resultados), 1, abs_tol=1e-9):
        raise ValueError("Las probabilidades deben sumar 1.")
    return sum(x * p for x, p in resultados)


def main(args):
    if len(args) not in (2, 3):
        print(__doc__.strip())
        return 2
    try:
        texto = args[0].strip()
        formato = "decimal" if "." in texto else "americano"
        cuota = cuota_decimal(texto, formato)
        p = float(args[1]) / 100
        monto = float(args[2]) if len(args) == 3 else 100.0
        ev = valor_esperado(p, cuota, monto)
    except ValueError as error:
        print(f"Error: {error}")
        return 1
    print(f"Cuota decimal: {cuota:.3f}")
    print(f"Probabilidad de equilibrio: {equilibrio(cuota):.2%}")
    print(f"EV: {ev:+.2f} por cada {monto:.2f} apostados ({ev / monto:+.2%})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
