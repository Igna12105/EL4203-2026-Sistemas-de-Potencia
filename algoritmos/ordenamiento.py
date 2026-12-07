"""Algoritmos de ordenamiento implementados desde cero."""


def merge_sort(lista, clave=lambda x: x):
    """Ordena una lista de menor a mayor con Mergesort.

    Divide la lista en dos mitades, ordena cada una recursivamente y las
    mezcla. Es estable: si dos elementos tienen la misma clave, conservan
    su orden original. No modifica la lista recibida.

    Complejidad: O(n log n) en el peor caso, con O(n) de memoria extra.

    Args:
        lista (list): elementos a ordenar.
        clave (callable): función que retorna el valor por el que se
            compara cada elemento. Por defecto, el elemento mismo.

    Returns:
        list: nueva lista con los elementos ordenados.
    """
    # Caso base: una lista de 0 o 1 elementos ya está ordenada
    if len(lista) <= 1:
        return list(lista)

    # Dividir: ordenar cada mitad por separado
    mitad = len(lista) // 2
    izquierda = merge_sort(lista[:mitad], clave)
    derecha = merge_sort(lista[mitad:], clave)

    # Mezclar: combinar las dos mitades ya ordenadas
    return _mezclar(izquierda, derecha, clave)


def _mezclar(izquierda, derecha, clave):
    """Mezcla dos listas ya ordenadas en una sola lista ordenada.

    Complejidad: O(n), con n el total de elementos de ambas listas.

    Args:
        izquierda (list): primera lista, ordenada según ``clave``.
        derecha (list): segunda lista, ordenada según ``clave``.
        clave (callable): función de comparación de los elementos.

    Returns:
        list: lista ordenada con los elementos de ambas.
    """
    resultado = []
    i = 0
    j = 0
    while i < len(izquierda) and j < len(derecha):
        if clave(izquierda[i]) <= clave(derecha[j]):
            resultado.append(izquierda[i])
            i += 1
        else:
            resultado.append(derecha[j])
            j += 1

    # Una de las dos mitades se acabó
    resultado.extend(izquierda[i:])
    resultado.extend(derecha[j:])
    return resultado
