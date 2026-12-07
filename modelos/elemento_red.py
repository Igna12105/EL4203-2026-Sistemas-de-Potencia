"""Superclase abstracta común a todos los elementos de la red eléctrica."""

from abc import ABC, abstractmethod


class ElementoRed(ABC):
    """Elemento genérico de la red de potencia.

    Define los atributos comunes a todos los elementos (identificador y
    nombre) y obliga a cada subclase a implementar ``resumen()``.

    Attributes:
        id_elemento: identificador único del elemento (solo lectura).
        nombre: nombre descriptivo del elemento.
    """

    def __init__(self, id_elemento, nombre):
        """Inicializa el elemento con su identificador y nombre.

        Args:
            id_elemento: identificador único del elemento.
            nombre (str): nombre descriptivo del elemento.

        Raises:
            TypeError: si el nombre no es una cadena de texto.
        """
        self.__id_elemento = id_elemento
        self.nombre = nombre

    @property
    def id_elemento(self):
        """Identificador único del elemento (no se puede modificar)."""
        return self.__id_elemento

    @property
    def nombre(self):
        """Nombre descriptivo del elemento."""
        return self.__nombre

    @nombre.setter
    def nombre(self, valor):
        if not isinstance(valor, str):
            raise TypeError("El nombre debe ser una cadena de texto.")
        self.__nombre = valor

    @abstractmethod
    def resumen(self):
        """Retorna una descripción de una línea del elemento."""

    def __str__(self):
        """Representación legible: delega en ``resumen()``."""
        return self.resumen()

    def __repr__(self):
        """Representación técnica común a todos los elementos."""
        return (f"{type(self).__name__}(id={self.id_elemento}, "
                f"nombre={self.nombre})")
