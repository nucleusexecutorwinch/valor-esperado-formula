# Valor esperado: fórmula y calculadora para apuestas

![Valor esperado fórmula: barras de resultados a un lado y otro de una línea de cero](assets/banner.webp)

La fórmula del valor esperado de una apuesta es EV = monto × (probabilidad × cuota decimal − 1). Con 200 pesos a +120 y 43% de probabilidad de ganar, el EV es −10.80 pesos.

Aquí tienes una calculadora en una sola página HTML y una función en Python con pruebas, las dos sin librerías. Aceptan momio americano o decimal y calculan el margen de un mercado. Actualizado el 25 de diciembre de 2026.

## La fórmula

En general, el [valor esperado](https://espanol.libretexts.org/Bookshelves/Estadisticas/Teoria_de_Probabilidad/Libro%3A_Probabilidad_Introductoria_(Grinstead_y_Snell)/06%3A_Valor_esperado_y_varianza/6.01%3A_Valor_esperado_de_variables_aleatorias_discretas) es la suma de cada resultado multiplicado por su probabilidad. Una apuesta simple tiene dos, ganar `M × (c − 1)` o perder `M`:

```
EV = p × M × (c − 1) − (1 − p) × M
   = M × (p × c − 1)
```

`M` es el monto, `c` la cuota decimal y `p` la probabilidad de ganar, entre 0 y 1. El EV vale cero cuando `p = 1 / c`, la probabilidad de equilibrio.

| Momio americano | Cuota decimal | Probabilidad de equilibrio |
|---|---|---|
| +A | 1 + A / 100 | 100 / (A + 100) |
| −A | 1 + 100 / A | A / (A + 100) |

El valor esperado es un promedio de largo plazo. Cada apuesta por separado termina en ganancia completa o pérdida completa.

## Ejemplos

Las cuotas son inventadas y las probabilidades son supuestos para hacer la cuenta.

| Momio | Probabilidad supuesta | Monto | Equilibrio | EV en pesos |
|---|---|---|---|---|
| +120 | 43% | 200 | 45.45% | −10.80 |
| −110 | 50% | 100 | 52.38% | −4.55 |
| −150 | 58% | 300 | 60.00% | −10.00 |
| +300 | 23% | 100 | 25.00% | −8.00 |

El segundo caso es una moneda al aire pagada a −110. Ganas la mitad de las veces y aun así pierdes en promedio, porque para quedar tablas necesitarías acertar 52.38%.

### Quitar el margen a un mercado 1X2

Con momios −125 / +260 / +340, las probabilidades implícitas suman 106.06%. El 6.06% de sobra es el [margen u overround](https://en.wikipedia.org/wiki/Mathematics_of_bookmaking#Overround). Para estimar probabilidades a partir del precio hay que repartir ese exceso, y el método cambia el resultado:

| Resultado | Proporcional | EV por 100 | Potencia | EV por 100 |
|---|---|---|---|---|
| −125 | 52.38% | −5.71 | 53.58% | −3.55 |
| +260 | 26.19% | −5.71 | 25.67% | −7.58 |
| +340 | 21.43% | −5.71 | 20.75% | −8.72 |

El método proporcional divide cada probabilidad entre la suma y deja el mismo EV en las tres. El de potencia eleva cada una a un exponente común hasta que sumen 100%, y carga más margen a los momios largos. Ninguno revela la probabilidad real del partido.

## Calculadora

Descarga el repositorio y abre `index.html` en el navegador. No necesita servidor ni conexión.

```bash
git clone https://github.com/nucleusexecutorwinch/valor-esperado-formula.git
cd valor-esperado-formula
```

El primer formulario pide momio, tu estimación y monto. El segundo pide dos o tres momios del mismo mercado y muestra el margen con los dos repartos.

Un EV positivo en la pantalla significa una sola cosa, que la probabilidad que escribiste es más alta que la que marca el precio. La calculadora no puede saber si tu estimación es buena.

También puedes usar la [calculadora de valor esperado en línea, con una tabla para juegos de varios resultados](https://nucleusexecutorwinch.github.io/api-futebol-gratis/es/valor-esperado/?utm_source=github&utm_medium=readme&utm_campaign=nucleusexecutorwinch).

### Función en Python

Desde la terminal se pasa el momio, la probabilidad en porcentaje y, si quieres, el monto. Un número con punto se lee como cuota decimal.

```console
$ python3 ev.py +120 43 200
Cuota decimal: 2.200
Probabilidad de equilibrio: 45.45%
EV: -10.80 por cada 200.00 apostados (-5.40%)
```

Como módulo, las probabilidades van de 0 a 1:

```python
import ev

cuota = ev.americano_a_decimal("+120")        # 2.2
ev.valor_esperado(0.43, cuota, 200)           # -10.80 (aprox.)
precios = [ev.americano_a_decimal(m) for m in ("-125", "+260", "+340")]
ev.margen(precios)                            # 0.0606
ev.sin_margen(precios, "potencia")            # [0.5358, 0.2567, 0.2075] (aprox.)
ev.valor_esperado_tabla([(40, 1/6), (-10, 5/6)])  # -1.67
```

Las pruebas y las tablas de este documento se reproducen así:

```bash
python3 -m unittest discover -s tests -v
python3 ejemplos.py
```

Una de las pruebas compara el JavaScript de la página con Python. Necesita Node y se omite si no lo tienes.

## Por qué el EV suele ser negativo

El precio incluye el margen. Si las probabilidades verdaderas fueran las del reparto proporcional, cada apuesta tendría un EV de `1 / (1 + margen) − 1`, sin importar qué resultado elijas.

En un parlay de selecciones independientes que paga el producto de las cuotas, ese factor se multiplica una vez por selección.

| Margen del mercado | 1 selección | 3 selecciones | 6 selecciones |
|---|---|---|---|
| 2.00% | −1.96 | −5.77 | −11.20 |
| 4.76% (−110 / −110) | −4.55 | −13.03 | −24.36 |
| 7.00% | −6.54 | −18.37 | −33.37 |
| 10.00% | −9.09 | −24.87 | −43.55 |

Las cifras son EV en pesos por cada 100 apostados. Los márgenes de 2, 7 y 10% son escenarios para comparar. Calcula el de tu mercado con los momios que tengas enfrente.

Subir el monto después de perder no cambia el signo, porque el EV de varias apuestas es la suma de sus EV. Para que sea positivo tu probabilidad tiene que superar `1 / c` de verdad, y eso solo se comprueba registrando muchas estimaciones antes de cada partido y comparándolas con lo que pasó.

Si el signo de un momio todavía te confunde, empieza por [cómo leer los momios con más y menos](https://nucleusexecutorwinch.github.io/api-futebol-gratis/es/momios/?utm_source=github&utm_medium=readme&utm_campaign=nucleusexecutorwinch).

## FAQ

### ¿Cuál es la fórmula del valor esperado en apuestas?

`EV = monto × (probabilidad × cuota decimal − 1)`. Si tienes momio americano, primero pásalo a decimal.

### ¿Cómo calculo el EV con un momio negativo?

Divide 100 entre el número sin signo y suma 1. Con −150 la cuota es 1.6667, y con 58% de probabilidad y 300 pesos el EV es −10 pesos.

### ¿Un EV positivo asegura ganancias?

No. Depende de que tu probabilidad sea correcta, y aun siéndolo puedes encadenar muchas pérdidas antes de acercarte al promedio.

### ¿Qué método para quitar el margen conviene usar?

No hay uno correcto para todos los mercados. Calcula con los dos, y si el signo del EV cambia según el método, trata la ventaja como no demostrada.

## Licencia y juego responsable

Código con licencia MIT. Solo para mayores de 18 años. Apuesta únicamente dinero que puedas perder. Si el juego dejó de ser diversión, en [Gambling Therapy](https://www.gamblingtherapy.org/) hay apoyo gratuito.
