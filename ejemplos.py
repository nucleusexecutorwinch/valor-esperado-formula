"""Imprime los números de las tablas del README. Las cuotas son inventadas."""
import ev

print("Apuesta simple")
for momio, p, monto in (("+120", 0.43, 200), ("-110", 0.50, 100), ("-150", 0.58, 300), ("+300", 0.23, 100)):
    cuota = ev.americano_a_decimal(momio)
    print(f"  {momio:>5}  p={p:.0%}  monto={monto}  equilibrio={ev.equilibrio(cuota):.2%}"
          f"  EV={ev.valor_esperado(p, cuota, monto):+.2f}")

momios = ("-125", "+260", "+340")
cuotas = [ev.americano_a_decimal(m) for m in momios]
print(f"\nMercado 1X2 {' / '.join(momios)}: margen {ev.margen(cuotas):.2%}")
for metodo in ("proporcional", "potencia"):
    probs = ev.sin_margen(cuotas, metodo)
    for momio, cuota, p in zip(momios, cuotas, probs):
        print(f"  {metodo:<12} {momio:>5}  p={p:.2%}  EV por 100={ev.valor_esperado(p, cuota):+.2f}")

print("\nEV por 100 según el margen (reparto proporcional)")
print("  margen   1 selección   3 selecciones   6 selecciones")
for m in (0.02, ev.margen([ev.americano_a_decimal("-110")] * 2), 0.07, 0.10):
    fila = "".join(f"{100 * ev.ev_con_margen(m, n):>14.2f}" for n in (1, 3, 6))
    print(f"  {m:>6.2%}{fila}")
