"""Modelo de una línea de transmisión entre dos barras."""

from .elemento_red import ElementoRed
from .barra import Barra


class LineaTransmision(ElementoRed):
    """Línea de transmisión que conecta dos barras distintas.

    Se modela solo con su reactancia serie.

    Attributes:
        barra_origen (Barra): barra de un extremo de la línea.
        barra_destino (Barra): barra del otro extremo de la línea.
        reactancia (float): reactancia serie de la línea, en p.u.
    """

    def __init__(self, id_elemento, nombre, barra_origen, barra_destino,
                 reactancia):
        """Crea una línea entre dos barras.

        Args:
            id_elemento: identificador único de la línea.
            nombre (str): nombre de la línea.
            barra_origen (Barra): barra de un extremo.
            barra_destino (Barra): barra del otro extremo.
            reactancia (float): reactancia serie, en p.u. (> 0).

        Raises:
            TypeError: si alguna barra no es un objeto Barra.
            ValueError: si origen y destino son la misma barra, o si la
                reactancia no es positiva.
        """
        super().__init__(id_elemento, nombre)
        self.barra_origen = barra_origen
        self.barra_destino = barra_destino
        if barra_origen.id_elemento == barra_destino.id_elemento:
            raise ValueError("Origen y destino deben ser barras distintas.")
        self.reactancia = reactancia

    @property
    def barra_origen(self):
        """Barra de un extremo de la línea."""
        return self.__barra_origen

    @property
    def barra_destino(self):
        """Barra del otro extremo de la línea."""
        return self.__barra_destino

    @property
    def reactancia(self):
        """Reactancia serie de la línea, en p.u."""
        return self.__reactancia

    @barra_origen.setter
    def barra_origen(self, valor):
        if not isinstance(valor, Barra):
            raise TypeError(
                "barra_origen debe ser un objeto de la clase Barra.")
        self.__barra_origen = valor

    @barra_destino.setter
    def barra_destino(self, valor):
        if not isinstance(valor, Barra):
            raise TypeError(
                "barra_destino debe ser un objeto de la clase Barra.")
        self.__barra_destino = valor

    @reactancia.setter
    def reactancia(self, valor):
        if valor <= 0:
            raise ValueError("La reactancia debe ser mayor que cero.")
        self.__reactancia = valor

    def resumen(self):
        """Descripción de una línea de la línea de transmisión."""
        return (f"Línea {self.id_elemento} ({self.nombre}): "
                f"{self.barra_origen.id_elemento} -> "
                f"{self.barra_destino.id_elemento}, X = {self.reactancia}")
