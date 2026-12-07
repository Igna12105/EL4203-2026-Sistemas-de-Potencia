"""Prueba del simulador de sistema de potencia.

Construye una red de ejemplo, verifica las validaciones de las clases,
el acceso a barras por ID, el despacho económico y el flujo de red
vectorizado, y exporta el perfil de voltajes bajo estándar IEEE.
"""
from modelos.barra import Barra
from modelos.carga import Carga
from modelos.generador import Generador
from modelos.linea_transmision import LineaTransmision
from gestores.sistema_potencia import SistemaPotencia
from visualizacion.graficos_ieee import (exportar_flujos_lineas,
                                         exportar_perfil_voltajes)

# 1. Crear el sistema y las barras
sistema = SistemaPotencia()
b1 = Barra("B1", "Quillota")
b2 = Barra("B2", "Santiago")
sistema.agregar_barra(b1)
sistema.agregar_barra(b2)

# 2. Crear y agregar generador, carga y línea
g1 = Generador("G1", "Central Norte", 200, 35, b1)
c1 = Carga("C1", "Demanda Santiago", 150, b2)
l1 = LineaTransmision("L1", "Linea 1-2", b1, b2, 0.1)
sistema.agregar_generador(g1)
sistema.agregar_carga(c1)
sistema.agregar_linea(l1)

# 3. Mostrar la red y los totales
print("--- Red ---")
print(sistema.resumen())
print("\nDemanda total:", sistema.demanda_total(), "MW")
print("Capacidad total:", sistema.capacidad_total(), "MW")

# 4. Usar los setters (despachar potencia)
print("\n--- Despacho ---")
g1.potencia_despachada = 150
print(g1)

# 5. Pruebas de validación (cada una debe dar un error)
print("\n--- Validaciones ---")

try:
    g1.potencia_despachada = 500
except ValueError as e:
    print("Despachar de más:", e)

try:
    c1.demanda_activa = -10
except ValueError as e:
    print("Demanda negativa:", e)

try:
    LineaTransmision("L2", "Linea mala", b1, b1, 0.1)
except ValueError as e:
    print("Origen igual a destino:", e)

try:
    LineaTransmision("L3", "Linea mala", b1, b2, 0)
except ValueError as e:
    print("Reactancia cero:", e)

try:
    sistema.agregar_generador(Generador("G1", "Repetido", 50, 10, b1))
except ValueError as e:
    print("ID repetido:", e)

try:
    sistema.agregar_carga(Carga("C2", "Huérfana", 20, Barra("B9", "Nueva")))
except ValueError as e:
    print("Barra no registrada:", e)

try:
    g1.id_elemento = "OTRO"
except AttributeError as e:
    print("Cambiar el ID:", e)

# 6. Acceso a una barra por su ID (tabla hash, O(1))
print("\n--- Hash ---")
print("Barra B2:", sistema.obtener_barra("B2"))
try:
    sistema.obtener_barra("B99")
except KeyError as e:
    print("Barra inexistente:", e)

# 7. Despacho económico (Hito 2)
print("\n--- Despacho económico ---")
sistema.agregar_generador(Generador("G2", "Central Barata", 100, 20, b2))
sistema.agregar_generador(Generador("G3", "Central Cara", 80, 60, b1))
print("Demanda total:", sistema.demanda_total(), "MW")
for id_gen, potencia in sistema.despacho_economico().items():
    gen = sistema.generadores[id_gen]
    print(f"{id_gen}: {potencia} MW (costo {gen.costo_operativo} USD/MWh)")

try:
    sistema.agregar_carga(Carga("C3", "Demanda Gigante", 1000, b1))
    sistema.despacho_economico()
except ValueError as e:
    print("Demanda mayor que la capacidad:", e)

# 8. Pruebas del Hito 3: Matriz Ybus, Flujo Vectorizado y Gráfico IEEE
print("\n--- Hito 3: Flujo de Red Vectorizado ---")

# Agregamos una tercera barra y dos líneas para tener una red en malla
b3 = Barra("B3", "Valparaíso")
sistema.agregar_barra(b3)
sistema.agregar_linea(LineaTransmision("L2", "Linea 2-3", b2, b3, 0.2))
sistema.agregar_linea(LineaTransmision("L3", "Linea 1-3", b1, b3, 0.25))

y_bus, orden_barras = sistema.construir_ybus()
print("Orden de barras:", orden_barras)
print("Matriz Ybus:\n", y_bus)

# Inyecciones de corriente en p.u. (B1 actúa como barra de referencia).
# B2 y B3 son cargas inductivas: consumen P + jQ, por lo que su
# inyección de corriente es aproximadamente -(P - jQ) = -P + jQ
inyecciones = {
    "B1": 0.0 + 0.0j,
    "B2": -0.5 + 0.2j,
    "B3": -0.3 + 0.1j,
}

voltajes = sistema.resolver_flujo(inyecciones, id_barra_ref="B1")
print("\nPerfil de voltajes resultante:")
for id_b, v_comp in voltajes.items():
    print(f"  {id_b}: |V| = {abs(v_comp):.4f} p.u. (fasor: {v_comp:.4f})")

exportar_perfil_voltajes(voltajes, ruta_salida="perfil_voltajes_ieee.pdf")
print("\nGráfico IEEE exportado en 'perfil_voltajes_ieee.pdf'.")

# 9. Integración despacho económico + flujo de red (flujo DC)
# Se usa una red nueva, porque la red anterior tiene registrada la carga
# de 1000 MW de la prueba de la sección 7 y su despacho no es factible.
print("\n--- Despacho económico + flujo DC ---")
red = SistemaPotencia()
for id_b, nombre in [("B1", "Quillota"), ("B2", "Santiago"),
                     ("B3", "Valparaíso")]:
    red.agregar_barra(Barra(id_b, nombre))
quillota = red.obtener_barra("B1")
santiago = red.obtener_barra("B2")
valparaiso = red.obtener_barra("B3")

red.agregar_generador(Generador("G1", "Central Norte", 200, 35, quillota))
red.agregar_generador(Generador("G2", "Central Barata", 100, 20, santiago))
red.agregar_generador(Generador("G3", "Central Cara", 80, 60, valparaiso))
red.agregar_carga(Carga("C1", "Demanda Santiago", 180, santiago))
red.agregar_carga(Carga("C2", "Demanda Valparaíso", 60, valparaiso))
red.agregar_linea(LineaTransmision("L1", "Linea 1-2", quillota, santiago,
                                   0.1))
red.agregar_linea(LineaTransmision("L2", "Linea 2-3", santiago, valparaiso,
                                   0.2))
red.agregar_linea(LineaTransmision("L3", "Linea 1-3", quillota, valparaiso,
                                   0.25))

print("Red antes del despacho:")
print(red.resumen())

despacho, angulos, flujos = red.flujo_dc(potencia_base=100.0,
                                         id_barra_ref="B1")
print("Demanda total:", red.demanda_total(), "MW")
print("Despacho:")
for id_gen, potencia in despacho.items():
    print(f"  {id_gen}: {potencia} MW")
print("Inyección neta por barra (P = I en p.u., base 100 MVA):")
for id_b, p_neta in red.inyecciones_netas(100.0).items():
    print(f"  {id_b}: {p_neta:+.2f}")
print("Ángulo por barra:")
for id_b, theta in angulos.items():
    print(f"  {id_b}: {theta:+.4f} rad")
print("Flujo por línea (positivo: de origen a destino):")
for id_l, flujo in flujos.items():
    linea = red.lineas[id_l]
    print(f"  {id_l} ({linea.barra_origen.id_elemento} -> "
          f"{linea.barra_destino.id_elemento}): {flujo:+.1f} MW")

exportar_flujos_lineas(flujos, ruta_salida="flujos_lineas_ieee.pdf")
print("Gráfico IEEE exportado en 'flujos_lineas_ieee.pdf'.")

# 10. Validaciones del flujo (Hito 3): red desconectada
print("\n--- Validaciones del flujo ---")
red_partida = SistemaPotencia()
for id_b, nombre in [("B1", "Quillota"), ("B2", "Santiago"),
                     ("B3", "Valparaíso"), ("B4", "Rancagua")]:
    red_partida.agregar_barra(Barra(id_b, nombre))
red_partida.agregar_linea(LineaTransmision(
    "L1", "Linea 1-2", red_partida.obtener_barra("B1"),
    red_partida.obtener_barra("B2"), 0.1))
red_partida.agregar_linea(LineaTransmision(
    "L2", "Linea 3-4", red_partida.obtener_barra("B3"),
    red_partida.obtener_barra("B4"), 0.2))
print("Barras aisladas desde B1:", red_partida.barras_aisladas("B1"))
try:
    red_partida.resolver_flujo({"B2": -0.5 + 0.2j}, id_barra_ref="B1")
except ValueError as e:
    print("Red desconectada:", e)

try:
    sistema.resolver_flujo({"B9": -0.5 + 0.2j}, id_barra_ref="B1")
except ValueError as e:
    print("Inyección en barra inexistente:", e)
