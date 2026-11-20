from types import MappingProxyType
from algoritmos.ordenamiento import merge_sort
from modelos.barra import Barra
from modelos.carga import Carga
from modelos.generador import Generador
from modelos.linea_transmision import LineaTransmision
import numpy as np

class SistemaPotencia:
    """Clase gestora que administra la topología y elementos de la red."""
    def __init__(self):
        self.__generadores = {}
        self.__cargas = {}
        self.__lineas = {}
        self.__barras = {}

    @property
    def generadores(self):
        return MappingProxyType(self.__generadores)  ## para dejar solo lectura, no se puede modificar desde afuera
    @property
    def cargas(self):
        return MappingProxyType(self.__cargas)
    @property
    def lineas(self):
        return MappingProxyType(self.__lineas)
    @property
    def barras(self):
        return MappingProxyType(self.__barras)

    def _verificar_barra_registrada(self, barra):
        if self.__barras.get(barra.id_elemento) is not barra:
            raise ValueError(
                f"La barra {barra.id_elemento!r} no está registrada en el "
                "sistema. Agréguela antes con agregar_barra().")

    def agregar_generador(self, generador):
        if not isinstance(generador, Generador):
            raise TypeError("Se esperaba un objeto de la clase Generador.")
        if generador.id_elemento in self.__generadores:
            raise ValueError(f"Ya existe un generador con ID {generador.id_elemento}.")
        self._verificar_barra_registrada(generador.barra)
        self.__generadores[generador.id_elemento] = generador

    def agregar_carga(self, carga):
        if not isinstance(carga, Carga):
            raise TypeError("Se esperaba un objeto de la clase Carga.")
        if carga.id_elemento in self.cargas:
            raise ValueError(f"Ya existe una carga con ID {carga.id_elemento}.")
        self._verificar_barra_registrada(carga.barra)
        self.__cargas[carga.id_elemento] = carga

    def agregar_linea(self, linea):
        if not isinstance(linea, LineaTransmision):
            raise TypeError("Se esperaba un objeto de la clase LineaTransmision.")
        if linea.id_elemento in self.lineas:
            raise ValueError(f"Ya existe una línea con ID {linea.id_elemento}.")
        self._verificar_barra_registrada(linea.barra_origen)
        self._verificar_barra_registrada(linea.barra_destino)
        self.__lineas[linea.id_elemento] = linea
        
    def agregar_barra(self, barra):
        if not isinstance(barra, Barra):
            raise TypeError("Se esperaba un objeto de la clase Barra.")
        if barra.id_elemento in self.barras:
            raise ValueError(f"Ya existe una barra con ID {barra.id_elemento}.")
        self.__barras[barra.id_elemento] = barra
 
    def demanda_total(self):
        return sum(c.demanda_activa for c in self.__cargas.values())
 
    def capacidad_total(self):
        return sum(g.potencia_maxima for g in self.__generadores.values())
 
    def resumen(self):
        elementos = [
            *self.__barras.values(),
            *self.__generadores.values(),
            *self.__cargas.values(),
            *self.__lineas.values(),
        ]
        return "\n".join(e.resumen() for e in elementos)
 
    def obtener_barra(self, id_barra):
        """Retorna la barra con el ID indicado.

        El acceso es O(1) en promedio, porque las barras se guardan en un
        diccionario (tabla hash) indexado por su ID.

        Raises:
            KeyError: si no existe una barra con ese ID.
        """
        if id_barra not in self.__barras:
            raise KeyError(f"No existe una barra con ID {id_barra!r}.")
        return self.__barras[id_barra]

    def despacho_economico(self):
        """Asigna la potencia despachada de cada generador (en MW).

        Ordena los generadores por costo operativo, de menor a mayor, con
        Mergesort, y los despacha en ese orden hasta cubrir
        ``demanda_total()``. Cada generador entrega lo que falta por cubrir,
        sin superar su potencia máxima. Si dos generadores tienen el mismo
        costo, se despacha primero el de menor ID.

        Antes de despachar, la potencia de todos los generadores se
        reinicia a 0, de modo que el método se puede ejecutar varias veces.

        Complejidad: O(n log n) por el ordenamiento, más O(n) del recorrido,
        con n generadores. En total, O(n log n) también en el peor caso.

        Returns:
            Diccionario {id del generador: potencia despachada}, en orden
            de despacho (del más barato al más caro).

        Raises:
            ValueError: si la demanda total supera la capacidad total.
        """
        demanda = self.demanda_total()
        capacidad = self.capacidad_total()
        if demanda > capacidad:
            raise ValueError(
                f"La demanda total ({demanda} MW) supera la capacidad "
                f"total de generación ({capacidad} MW).")

        for generador in self.__generadores.values():
            generador.potencia_despachada = 0.0

        orden = merge_sort(
            list(self.__generadores.values()),
            clave=lambda g: (g.costo_operativo, str(g.id_elemento)))

        resultado = {}
        restante = demanda
        for generador in orden:
            potencia = min(restante, generador.potencia_maxima)
            generador.potencia_despachada = potencia
            resultado[generador.id_elemento] = potencia
            restante -= potencia
        return resultado
    
    def construir_ybus(self):
        """Ensambla la matriz de admitancia nodal (Ybus) usando NumPy.

        Utiliza operaciones vectorizadas (np.add.at) para evitar ciclos
        for sobre filas o columnas de la matriz.
        Returns:
            tuple[np.ndarray, list[str]]: Matriz compleja Ybus de
            dimensión (N, N) y lista ordenada con los IDs de las barras.

        Raises:
            ValueError: Si no existen barras registradas en el sistema.
        """
        ids_barras = list(self.__barras.keys())
        n_barras = len(ids_barras)
        if n_barras == 0:
            raise ValueError("No hay barras registradas para construir Ybus.")

        y_bus = np.zeros((n_barras, n_barras), dtype=complex)
        lineas = list(self.__lineas.values())
        if not lineas:
            return y_bus, ids_barras

        id_a_idx = {id_b: idx for idx, id_b in enumerate(ids_barras)}

        origenes = np.array(
            [id_a_idx[lin.barra_origen.id_elemento] for lin in lineas],
            dtype=int,
        )
        destinos = np.array(
            [id_a_idx[lin.barra_destino.id_elemento] for lin in lineas],
            dtype=int,
        )
        reactancias = np.array(
            [lin.reactancia for lin in lineas],
            dtype=float,
        )

        # Admitancia serie puramente inductiva: y = 1 / (j * X)
        admitancias = 1.0 / (1j * reactancias)

        # Ensamblaje vectorizado (soporta líneas en paralelo)
        np.add.at(y_bus, (origenes, origenes), admitancias)
        np.add.at(y_bus, (destinos, destinos), admitancias)
        np.add.at(y_bus, (origenes, destinos), -admitancias)
        np.add.at(y_bus, (destinos, origenes), -admitancias)

        return y_bus, ids_barras

    def resolver_flujo(self, inyecciones, id_barra_ref=None):
        """Resuelve el sistema lineal Y · V = I mediante numpy.linalg.solve.

        Fija una barra de referencia (slack) para garantizar que la matriz
        no sea singular y actualiza la magnitud de voltaje en cada barra.

        Args:
            inyecciones (dict[str, complex] | np.ndarray): Inyecciones de
                corriente por barra (diccionario {id_barra: I} o vector).
            id_barra_ref (str | None): ID de la barra de referencia. Si es
                None, se utiliza la primera barra registrada.

        Returns:
            dict[str, complex]: Voltaje complejo resultante por barra.

        Raises:
            ValueError: Si la barra de referencia no existe o la dimensión
                del vector de inyecciones no coincide con el número de barras.
        """
        y_bus, ids_barras = self.construir_ybus()
        n_barras = len(ids_barras)

        if id_barra_ref is None:
            id_barra_ref = ids_barras[0]
        if id_barra_ref not in self.__barras:
            raise ValueError(
                f"La barra de referencia {id_barra_ref!r} no está registrada."
            )

        if isinstance(inyecciones, dict):
            vec_i = np.array(
                [inyecciones.get(id_b, 0.0 + 0.0j) for id_b in ids_barras],
                dtype=complex,
            )
        else:
            vec_i = np.asarray(inyecciones, dtype=complex)
            if vec_i.shape != (n_barras,):
                raise ValueError(
                    f"Se esperaban {n_barras} inyecciones, "
                    f"se recibieron {vec_i.shape}."
                )

        # Condición de borde en barra de referencia (evita matriz singular)
        idx_ref = ids_barras.index(id_barra_ref)
        y_mod = y_bus.copy()
        i_mod = vec_i.copy()

        y_mod[idx_ref, :] = 0.0 + 0.0j
        y_mod[idx_ref, idx_ref] = 1.0 + 0.0j
        i_mod[idx_ref] = complex(self.__barras[id_barra_ref].voltaje, 0.0)

        voltajes_vec = np.linalg.solve(y_mod, i_mod)

        # Actualizar magnitud de voltaje en cada objeto Barra
        resultados = {}
        for id_b, v_comp in zip(ids_barras, voltajes_vec):
            self.__barras[id_b].voltaje = float(np.abs(v_comp))
            resultados[id_b] = v_comp

        return resultados
    

'Si una red solo tiene líneas serie (sin admitancias shunt a tierra), '
'Y_bus es matemáticamente singular (det(Y_bus) = 0) y np.linalg.solve lanzaría LinAlgError. '
'Fijar la fila de la barra de referencia (y_mod[idx_ref, idx_ref] = 1.0) modela el nodo slack y '
'garantiza que el código nunca falle en la ejecución en vivo.'