"""Modelo de una barra (nodo) de la red eléctrica."""

from .elemento_red import ElementoRed


class Barra(ElementoRed):
    """Barra (nodo) de la red.

    En ella se conectan generadores, cargas y extremos de líneas de
    transmisión.

    Attributes:
        voltaje (float): magnitud del voltaje de la barra, en p.u.
    """

    def __init__(self, id_elemento, nombre, voltaje=1.0):
        """Crea una barra con su voltaje inicial.

        Args:
            id_elemento: identificador único de la barra.
            nombre (str): nombre de la barra (ej. ubicación).
            voltaje (float): magnitud inicial del voltaje, en p.u.

        Raises:
            ValueError: si el voltaje es negativo.
        """
        super().__init__(id_elemento, nombre)
        self.voltaje = voltaje

    @property
    def voltaje(self):
        """Magnitud del voltaje de la barra, en p.u."""
        return self.__voltaje

    @voltaje.setter
    def voltaje(self, valor):
        if valor < 0:
            raise ValueError("El voltaje de una barra no puede ser negativo.")
        self.__voltaje = float(valor)

    def resumen(self):
        """Descripción de una línea de la barra."""
        return (f"Barra {self.id_elemento} ({self.nombre}): "
                f"{self.voltaje} p.u.")
