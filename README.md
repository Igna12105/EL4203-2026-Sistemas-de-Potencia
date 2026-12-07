# EL4203 - Programación Avanzada

## Proyecto Semestral: Sistemas de Potencia (Opción A)

Universidad de Chile — Facultad de Ciencias Físicas y Matemáticas
Departamento de Ingeniería Eléctrica

## Descripción

Este repositorio contiene el desarrollo del proyecto semestral del curso
EL4203, correspondiente a la Opción A del catálogo: un simulador de una red
eléctrica de potencia. El objetivo del proyecto es que el software sea
capaz de realizar, en etapas sucesivas, el despacho económico de
generadores y la resolución del flujo de potencia simplificado (DC) de la
red, a partir de una arquitectura orientada a objetos que represente los
elementos físicos del sistema.

El desarrollo se organiza en tres hitos, de acuerdo con la pauta del curso.
El repositorio contiene la versión final (Hito 3).

## Estructura del repositorio

El paquete `modelos` agrupa las clases que representan los elementos
físicos de la red (`ElementoRed` y sus subclases), mientras que `gestores`
agrupa las clases encargadas de administrar la topología y la operación
del sistema, actualmente representada por `SistemaPotencia`. Por último,
el paquete `algoritmos` reúne los algoritmos implementados desde cero que
utiliza el sistema, como el ordenamiento de los generadores, y el paquete
`visualizacion` contiene la exportación de gráficos bajo estándar IEEE.

## Arquitectura orientada a objetos

Se diseñó una jerarquía de clases que abstrae los
elementos físicos del sistema eléctrico a entidades lógicas:

- **`ElementoRed`**: superclase abstracta de la que heredan todos los
  elementos de la red. Define los atributos comunes (`id_elemento`,
  `nombre`) y obliga a cada subclase a implementar su propio método
  `resumen()`.
- **`Barra`**: representa un nodo de la red, donde se conectan
  generadores, cargas y líneas de transmisión.
- **`Generador`**: modela un generador, con su potencia máxima, costo
  operativo y potencia despachada. Estos atributos se protegen mediante
  encapsulamiento, de forma que no sea posible despachar más potencia de
  la físicamente disponible.
- **`Carga`**: representa una demanda del sistema conectada a una barra.
- **`LineaTransmision`**: conecta dos barras de la red a través de su
  reactancia.
- **`SistemaPotencia`**: clase gestora que administra la topología
  completa, validando que cada elemento agregado sea del tipo correcto,
  que no existan identificadores duplicados y que las barras referenciadas
  estén previamente registradas en el sistema.

El diagrama de clases UML correspondiente a esta arquitectura se encuentra
en el informe entregado para el Hito 1.

## Despacho económico y tablas hash

Para el Hito 2, se implementó en `SistemaPotencia` el despacho económico
por orden de mérito. Los generadores se ordenan desde el más barato hasta
el más caro según su costo operativo, y luego se despachan en ese orden,
entregando cada uno la potencia que falta por cubrir sin superar su
potencia máxima. En caso de que dos generadores tengan el mismo costo, se
despacha primero el de menor identificador.

El ordenamiento se realiza mediante **Mergesort**, implementado desde cero
en `algoritmos/ordenamiento.py`, sin recurrir a las funciones de
ordenamiento nativas de Python. Se optó por este algoritmo debido a que su
complejidad es O(n log n) incluso en el peor caso, a diferencia de
Quicksort, que puede degradarse a O(n²). De esta forma, el despacho
completo resulta O(n log n) para n generadores.

Por otra parte, las barras, generadores, cargas y líneas se almacenan en
diccionarios indexados por su identificador. Esto permite acceder a
cualquier barra mediante `obtener_barra()` en tiempo constante O(1) en
promedio, en lugar del tiempo O(n) que requeriría una búsqueda secuencial
en una lista.

## Flujo de red vectorizado

Para el Hito 3, `SistemaPotencia` ensambla la matriz de admitancia nodal
Ybus con arreglos de NumPy en `construir_ybus()`, sin ciclos sobre sus
filas o columnas. Cada línea aporta una admitancia y = 1/(jX).

Luego, `resolver_flujo()` resuelve el sistema Y · V = I con
`numpy.linalg.solve`. Como Ybus es singular cuando la red no tiene
elementos conectados a tierra, se fija el voltaje de una barra de
referencia (slack). Antes de resolver, `barras_aisladas()` recorre la red
con una búsqueda en anchura (BFS) para verificar que todas las barras
estén conectadas con la referencia; si no lo están, se informa con un
error en lugar de que el programa falle.

Finalmente, `visualizacion/graficos_ieee.py` exporta el perfil de voltajes
resultante a PDF, con grilla, ejes rotulados, sin título superior y con
caption inferior.

## Innovación: integración del despacho con el flujo de red

La pauta pide el despacho económico y el flujo de red como dos tareas
separadas, y en el flujo las inyecciones de corriente se entregan a mano.
Como aporte adicional, el método `flujo_dc()` de `SistemaPotencia` une
ambas partes en un solo proceso:

1. Ejecuta el despacho económico por orden de mérito.
2. Calcula con `inyecciones_netas()` la inyección neta de potencia
   activa de cada barra (generación despachada menos demanda), en p.u.
   sobre una potencia base (100 MVA por defecto).
3. Usa esas inyecciones en Y · V = I y resuelve con `resolver_flujo()`.
4. Obtiene el ángulo de cada barra y, con `flujos_lineas()`, el flujo de
   potencia activa por cada línea en MW, que se exporta a PDF bajo
   estándar IEEE.

De esta forma, el simulador no solo decide qué generadores despachar,
sino que también muestra cómo se reparte esa potencia por la red.

**Aproximación utilizada.** De S = V · I\* se tiene I = (P − jQ) / V\*.
Bajo los supuestos del flujo DC (voltajes cercanos a 1 p.u. y potencia
reactiva despreciada, ya que con R ≪ X la potencia activa depende casi
solo de los ángulos), la corriente inyectada en p.u. es I ≈ P. Como las
líneas son puramente inductivas (Ybus = −jB) y cada fila de Ybus suma
cero, la solución es V = 1 + jθ, por lo que resolver Y · V = P equivale
exactamente al flujo DC clásico B · θ = P. El ángulo θ de cada barra es la
parte imaginaria de V, y el flujo por línea es P_ij = (θ_i − θ_j) / X_ij.

Por esta misma razón, en el flujo DC las magnitudes de voltaje quedan
prácticamente en 1 p.u.; la información relevante está en los ángulos y en
los flujos por línea.

## Estado del proyecto

- **Hito 1 (completado)**: arquitectura orientada a objetos,
  encapsulamiento de los límites físicos del sistema y esqueleto funcional
  del código.
- **Hito 2 (completado)**: implementación de Mergesort para el despacho
  económico, uso de tablas hash para el acceso a las barras y análisis de
  complejidad Big-O.
- **Hito 3 (completado)**: vectorización con NumPy para el ensamblaje de
  la matriz Ybus y la resolución del flujo de red, gráficos bajo estándar
  IEEE y código conforme a PEP8 y documentado con docstrings. Como
  innovación, se integró el despacho económico con el flujo de red.

## Ejecución

El proyecto requiere Python 3 con las librerías `numpy` y `matplotlib`:

```
pip install numpy matplotlib
```

El archivo `main.py` construye una red de ejemplo y permite verificar el
correcto funcionamiento de las clases y sus validaciones, el acceso a las
barras por su identificador, el despacho económico y el flujo de red, y
exporta los gráficos `perfil_voltajes_ieee.pdf` (flujo con inyecciones de
corriente dadas) y `flujos_lineas_ieee.pdf` (despacho integrado con el
flujo DC). Para ejecutarlo, basta con correr, desde la raíz del
repositorio:

```
python main.py
```
