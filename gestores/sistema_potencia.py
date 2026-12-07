"""Clase gestora del sistema de potencia: topología, despacho y flujo."""

from collections import deque
from types import MappingProxyType

import numpy as np

from algoritmos.ordenamiento import merge_sort
from modelos.barra import Barra
from modelos.carga import Carga
from modelos.generador import Generador
from modelos.linea_transmision import LineaTransmision


class SistemaPotencia:
    """Clase gestora que administra la topología y elementos de la red.

    Barras, generadores, cargas y líneas se guardan en diccionarios
    (tablas hash) indexados por su ID, lo que permite acceder a cada
    elemento en tiempo O(1) en promedio.
    """

    def __init__(self):
        """Crea un sistema vacío, sin barras ni elementos."""
        self.__generadores = {}
        self.__cargas = {}
        self.__lineas = {}
        self.__barras = {}

    # Las propiedades retornan MappingProxyType para dejar los
    # diccionarios en solo lectura: no se pueden modificar desde afuera
    @property
    def generadores(self):
        """Generadores del sistema, {id: Generador} (solo lectura)."""
        return MappingProxyType(self.__generadores)

    @property
    def cargas(self):
        """Cargas del sistema, {id: Carga} (solo lectura)."""
        return MappingProxyType(self.__cargas)

    @property
    def lineas(self):
        """Líneas del sistema, {id: LineaTransmision} (solo lectura)."""
        return MappingProxyType(self.__lineas)

    @property
    def barras(self):
        """Barras del sistema, {id: Barra} (solo lectura)."""
        return MappingProxyType(self.__barras)

    def _verificar_barra_registrada(self, barra):
        """Verifica que la barra sea exactamente la registrada con su ID.

        Raises:
            ValueError: si la barra no está registrada en el sistema.
        """
        if self.__barras.get(barra.id_elemento) is not barra:
            raise ValueError(
                f"La barra {barra.id_elemento!r} no está registrada en el "
                "sistema. Agréguela antes con agregar_barra().")

    def agregar_generador(self, generador):
        """Agrega un generador conectado a una barra ya registrada.

        Args:
            generador (Generador): generador a agregar.

        Raises:
            TypeError: si no es un objeto Generador.
            ValueError: si el ID ya existe o su barra no está registrada.
        """
        if not isinstance(generador, Generador):
            raise TypeError("Se esperaba un objeto de la clase Generador.")
        if generador.id_elemento in self.__generadores:
            raise ValueError(
                f"Ya existe un generador con ID {generador.id_elemento}.")
        self._verificar_barra_registrada(generador.barra)
        self.__generadores[generador.id_elemento] = generador

    def agregar_carga(self, carga):
        """Agrega una carga conectada a una barra ya registrada.

        Args:
            carga (Carga): carga a agregar.

        Raises:
            TypeError: si no es un objeto Carga.
            ValueError: si el ID ya existe o su barra no está registrada.
        """
        if not isinstance(carga, Carga):
            raise TypeError("Se esperaba un objeto de la clase Carga.")
        if carga.id_elemento in self.__cargas:
            raise ValueError(
                f"Ya existe una carga con ID {carga.id_elemento}.")
        self._verificar_barra_registrada(carga.barra)
        self.__cargas[carga.id_elemento] = carga

    def agregar_linea(self, linea):
        """Agrega una línea entre dos barras ya registradas.

        Args:
            linea (LineaTransmision): línea a agregar.

        Raises:
            TypeError: si no es un objeto LineaTransmision.
            ValueError: si el ID ya existe o alguna de sus barras no está
                registrada.
        """
        if not isinstance(linea, LineaTransmision):
            raise TypeError(
                "Se esperaba un objeto de la clase LineaTransmision.")
        if linea.id_elemento in self.__lineas:
            raise ValueError(
                f"Ya existe una línea con ID {linea.id_elemento}.")
        self._verificar_barra_registrada(linea.barra_origen)
        self._verificar_barra_registrada(linea.barra_destino)
        self.__lineas[linea.id_elemento] = linea

    def agregar_barra(self, barra):
        """Registra una barra en el sistema.

        Args:
            barra (Barra): barra a registrar.

        Raises:
            TypeError: si no es un objeto Barra.
            ValueError: si ya existe una barra con ese ID.
        """
        if not isinstance(barra, Barra):
            raise TypeError("Se esperaba un objeto de la clase Barra.")
        if barra.id_elemento in self.__barras:
            raise ValueError(
                f"Ya existe una barra con ID {barra.id_elemento}.")
        self.__barras[barra.id_elemento] = barra

    def demanda_total(self):
        """Retorna la suma de la demanda de todas las cargas, en MW."""
        return sum(c.demanda_activa for c in self.__cargas.values())

    def capacidad_total(self):
        """Retorna la suma de la potencia máxima de los generadores, en MW."""
        return sum(g.potencia_maxima for g in self.__generadores.values())

    def resumen(self):
        """Retorna una descripción de la red, un elemento por línea.

        Lista primero las barras, luego generadores, cargas y líneas.
        """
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
        costo, se despacha primero el de menor ID en orden alfabético (los
        IDs se comparan como texto, por lo que "G10" va antes que "G2").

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

    def barras_aisladas(self, id_barra_ref):
        """Retorna las barras sin camino eléctrico hasta la de referencia.

        Recorre la red como un grafo (barras = nodos, líneas = aristas)
        con una búsqueda en anchura (BFS) que parte desde la barra de
        referencia. Las barras que no se alcanzan quedan aisladas: su
        voltaje no está definido y harían singular el sistema Y · V = I.

        Usa una cola FIFO (``collections.deque``) para el recorrido y
        tablas hash (diccionario de vecinos y conjunto de visitadas).

        Complejidad: O(N + M), con N barras y M líneas.

        Args:
            id_barra_ref (str): ID de la barra desde la que se recorre.

        Returns:
            list[str]: IDs de las barras no alcanzadas, en orden de
            registro. Lista vacía si la red está conectada.

        Raises:
            KeyError: si la barra de referencia no está registrada.
        """
        if id_barra_ref not in self.__barras:
            raise KeyError(f"No existe una barra con ID {id_barra_ref!r}.")

        # Lista de adyacencia: {id_barra: [ids de barras vecinas]}
        vecinos = {id_b: [] for id_b in self.__barras}
        for linea in self.__lineas.values():
            origen = linea.barra_origen.id_elemento
            destino = linea.barra_destino.id_elemento
            vecinos[origen].append(destino)
            vecinos[destino].append(origen)

        visitadas = {id_barra_ref}
        cola = deque([id_barra_ref])
        while cola:
            actual = cola.popleft()
            for vecina in vecinos[actual]:
                if vecina not in visitadas:
                    visitadas.add(vecina)
                    cola.append(vecina)

        return [id_b for id_b in self.__barras if id_b not in visitadas]

    def resolver_flujo(self, inyecciones, id_barra_ref=None, v_ref=1.0):
        """Resuelve el sistema lineal Y · V = I mediante numpy.linalg.solve.

        Fija una barra de referencia (slack) con voltaje ``v_ref`` y ángulo
        0 para que la matriz no sea singular, y actualiza la magnitud de
        voltaje en cada barra. El voltaje de la referencia se entrega como
        parámetro (y no se lee de la barra) para que el resultado no
        dependa de llamadas anteriores.

        Args:
            inyecciones (dict[str, complex] | np.ndarray): Inyecciones de
                corriente por barra (diccionario {id_barra: I} o vector).
            id_barra_ref (str | None): ID de la barra de referencia. Si es
                None, se utiliza la primera barra registrada.
            v_ref (float): Magnitud del voltaje de la barra de referencia,
                en p.u. Por defecto, 1.0 p.u.

        Returns:
            dict[str, complex]: Voltaje complejo resultante por barra.

        Raises:
            ValueError: Si la barra de referencia no existe, si ``v_ref`` no
                es positivo, si alguna
                inyección corresponde a una barra no registrada, si la
                dimensión del vector de inyecciones no coincide con el
                número de barras, si hay barras sin conexión con la
                referencia o si el sistema resultante es singular.
        """
        y_bus, ids_barras = self.construir_ybus()
        n_barras = len(ids_barras)

        if id_barra_ref is None:
            id_barra_ref = ids_barras[0]
        if id_barra_ref not in self.__barras:
            raise ValueError(
                f"La barra de referencia {id_barra_ref!r} no está registrada."
            )
        if v_ref <= 0:
            raise ValueError(
                "El voltaje de la barra de referencia debe ser positivo.")

        # Validación previa: todas las barras deben estar conectadas
        # (directa o indirectamente) con la barra de referencia
        aisladas = self.barras_aisladas(id_barra_ref)
        if aisladas:
            raise ValueError(
                f"No se puede resolver el flujo: las barras {aisladas} no "
                f"tienen conexión con la barra de referencia "
                f"{id_barra_ref!r}.")

        if isinstance(inyecciones, dict):
            desconocidas = [id_b for id_b in inyecciones
                            if id_b not in self.__barras]
            if desconocidas:
                raise ValueError(
                    f"Se entregaron inyecciones para barras no "
                    f"registradas: {desconocidas}.")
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

        # Condición de borde en barra de referencia. Si la red solo
        # tiene líneas serie, Ybus es singular (det(Ybus) = 0) y
        # np.linalg.solve lanzaría LinAlgError. Reemplazar la fila de la
        # barra de referencia por la identidad modela el nodo slack y
        # elimina esa singularidad.
        idx_ref = ids_barras.index(id_barra_ref)
        y_mod = y_bus.copy()
        i_mod = vec_i.copy()

        y_mod[idx_ref, :] = 0.0 + 0.0j
        y_mod[idx_ref, idx_ref] = 1.0 + 0.0j
        i_mod[idx_ref] = complex(v_ref, 0.0)

        # Respaldo: si aun así la matriz es singular, se informa
        # con un error claro
        try:
            voltajes_vec = np.linalg.solve(y_mod, i_mod)
        except np.linalg.LinAlgError as error:
            raise ValueError(
                "No se pudo resolver el flujo: el sistema Y · V = I es "
                "singular.") from error

        # Actualizar magnitud de voltaje en cada objeto Barra
        resultados = {}
        for id_b, v_comp in zip(ids_barras, voltajes_vec):
            self.__barras[id_b].voltaje = float(np.abs(v_comp))
            resultados[id_b] = v_comp

        return resultados

    def inyecciones_netas(self, potencia_base=100.0):
        """Calcula la inyección neta de potencia activa de cada barra.

        Para cada barra suma la potencia despachada de sus generadores y
        resta la demanda de sus cargas, y expresa el resultado en p.u.
        sobre ``potencia_base``. La suma por barra se hace de forma
        vectorizada con ``np.add.at``.

        Debe llamarse después de ``despacho_economico()``, ya que usa la
        potencia despachada actual de cada generador. Si la generación no
        cubre la demanda (las inyecciones no suman cero), se lanza un error.

        Args:
            potencia_base (float): potencia base del sistema, en MVA.

        Returns:
            dict[str, float]: inyección neta {id_barra: P}, en p.u.
            Positiva si la barra genera más de lo que consume.

        Raises:
            ValueError: si la potencia base no es positiva, o si la
                generación despachada no coincide con la demanda total.
        """
        if potencia_base <= 0:
            raise ValueError("La potencia base debe ser mayor que cero.")

        ids_barras = list(self.__barras.keys())
        id_a_idx = {id_b: idx for idx, id_b in enumerate(ids_barras)}
        p_neta = np.zeros(len(ids_barras))

        generadores = list(self.__generadores.values())
        if generadores:
            idx_gen = np.array(
                [id_a_idx[g.barra.id_elemento] for g in generadores],
                dtype=int)
            p_gen = np.array(
                [g.potencia_despachada for g in generadores], dtype=float)
            np.add.at(p_neta, idx_gen, p_gen)

        cargas = list(self.__cargas.values())
        if cargas:
            idx_carga = np.array(
                [id_a_idx[c.barra.id_elemento] for c in cargas], dtype=int)
            p_carga = np.array(
                [c.demanda_activa for c in cargas], dtype=float)
            np.add.at(p_neta, idx_carga, -p_carga)

        # Balance: generación despachada = demanda (tolerancia numérica)
        desbalance = float(np.sum(p_neta))
        if abs(desbalance) > 1e-6:
            raise ValueError(
                f"La generación despachada no cubre la demanda "
                f"(desbalance de {desbalance:+.2f} MW). Ejecute "
                "despacho_economico() antes de calcular las inyecciones.")

        p_neta /= potencia_base
        return dict(zip(ids_barras, p_neta.tolist()))

    def flujos_lineas(self, angulos, potencia_base=100.0):
        """Calcula el flujo de potencia activa por cada línea (flujo DC).

        Usa la ecuación del flujo DC, P_ij = (theta_i - theta_j) / X_ij,
        evaluada de forma vectorizada para todas las líneas a la vez.

        Args:
            angulos (dict[str, float]): ángulo de cada barra, en rad.
            potencia_base (float): potencia base del sistema, en MVA.

        Returns:
            dict[str, float]: flujo {id_linea: P}, en MW. Positivo si la
            potencia va de la barra de origen a la de destino.

        Raises:
            ValueError: si la potencia base no es positiva o si falta el
                ángulo de alguna barra del sistema.
        """
        if potencia_base <= 0:
            raise ValueError("La potencia base debe ser mayor que cero.")
        faltantes = [id_b for id_b in self.__barras if id_b not in angulos]
        if faltantes:
            raise ValueError(f"Faltan los ángulos de las barras {faltantes}.")

        lineas = list(self.__lineas.values())
        if not lineas:
            return {}

        theta_origen = np.array(
            [angulos[lin.barra_origen.id_elemento] for lin in lineas])
        theta_destino = np.array(
            [angulos[lin.barra_destino.id_elemento] for lin in lineas])
        reactancias = np.array([lin.reactancia for lin in lineas])

        flujos = (theta_origen - theta_destino) / reactancias
        flujos *= potencia_base
        ids_lineas = [lin.id_elemento for lin in lineas]
        return dict(zip(ids_lineas, flujos.tolist()))

    def flujo_dc(self, potencia_base=100.0, id_barra_ref=None):
        """Integra el despacho económico con el flujo de red (flujo DC).

        1. Ejecuta el despacho económico por orden de mérito.
        2. Calcula la inyección neta de potencia activa de cada barra.
        3. Usa esas inyecciones como corrientes en Y · V = I y resuelve
           con ``resolver_flujo()``.
        4. Obtiene el ángulo de cada barra y el flujo por cada línea.

        Aproximación: de S = V · I* se tiene I = (P - jQ) / V*. Con
        voltajes cercanos a 1 p.u. y despreciando la potencia reactiva
        (supuestos del flujo DC), queda I = P en p.u. Como las líneas son
        puramente inductivas (Ybus = -jB) y cada fila de Ybus suma cero,
        la solución es V = 1 + j*theta, y resolver Y · V = P equivale
        exactamente al flujo DC clásico B · theta = P. Por eso el ángulo
        de cada barra se obtiene como la parte imaginaria de V.

        Args:
            potencia_base (float): potencia base del sistema, en MVA.
            id_barra_ref (str | None): barra de referencia (slack). Si es
                None, se usa la primera barra registrada.

        Returns:
            tuple[dict, dict, dict]: despacho {id_generador: MW}, ángulos
            {id_barra: rad} y flujos por línea {id_linea: MW}.

        Raises:
            ValueError: si la demanda supera la capacidad de generación,
                si la potencia base no es válida o si la red no se puede
                resolver (ver ``resolver_flujo()``).
        """
        despacho = self.despacho_economico()
        inyecciones = self.inyecciones_netas(potencia_base)
        voltajes = self.resolver_flujo(inyecciones, id_barra_ref)

        ids_barras = list(voltajes.keys())
        theta = np.imag(np.array(list(voltajes.values())))
        angulos = dict(zip(ids_barras, theta.tolist()))

        flujos = self.flujos_lineas(angulos, potencia_base)
        return despacho, angulos, flujos
