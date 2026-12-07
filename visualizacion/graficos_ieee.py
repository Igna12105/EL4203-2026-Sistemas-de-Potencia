"""Módulo de visualización bajo estándar IEEE para el sistema de potencia."""

import matplotlib.pyplot as plt
import numpy as np


def exportar_perfil_voltajes(
    voltajes_por_barra,
    ruta_salida="perfil_voltajes.pdf",
    caption=(
        "Fig. 1. Perfil de magnitudes de voltaje nodal obtenido mediante\n "
        "resolución vectorizada del flujo de red (Y · V = I)."
    ),
):
    """Genera y exporta el perfil de voltajes cumpliendo el estándar IEEE.

    Args:
        voltajes_por_barra (dict[str, complex | float]): Diccionario con el
            ID de cada barra y su voltaje (complejo o magnitud en p.u.).
        ruta_salida (str): Ruta del archivo a exportar (.pdf o .png).
        caption (str): Descripción técnica inferior (estándar IEEE).
    """
    barras = list(voltajes_por_barra.keys())
    magnitudes = np.abs(np.array(list(voltajes_por_barra.values())))

    fig, ax = plt.subplots(figsize=(7.5, 4.5))

    # Gráfico de barras con paleta legible de alto contraste
    colores = plt.cm.viridis(np.linspace(0.25, 0.75, len(barras)))
    ax.bar(
        barras,
        magnitudes,
        color=colores,
        edgecolor="#1f2937",
        linewidth=0.9,
        width=0.55,
        zorder=3,
    )

    # Línea de referencia nominal (1.0 p.u.)
    ax.axhline(
        1.0,
        color="#d62728",
        linestyle="--",
        linewidth=1.2,
        label="Voltaje nominal (1.0 p.u.)",
        zorder=4,
    )

    # Ejes rotulados explícitamente con magnitud y unidad (sin título superior)
    ax.set_xlabel("Barra del Sistema [-]", fontsize=10, fontweight="bold")
    ax.set_ylabel("Magnitud de Voltaje [p.u.]", fontsize=10, fontweight="bold")

    # Grilla de apoyo visible
    ax.grid(True, linestyle=":", linewidth=0.7, alpha=0.8, zorder=0)
    ax.set_ylim(0, max(1.2, float(np.max(magnitudes)) * 1.15))
    ax.legend(loc="upper right", frameon=True)

    # Espacio inferior reservado para el caption IEEE
    fig.subplots_adjust(bottom=0.22)
    fig.text(
        0.5,
        0.04,
        caption,
        ha="center",
        va="center",
        fontsize=9,
        style="italic",
        wrap=True,
    )

    fig.savefig(ruta_salida, dpi=300, bbox_inches="tight")
    plt.close(fig)


def exportar_flujos_lineas(
    flujos_por_linea,
    ruta_salida="flujos_lineas.pdf",
    caption=(
        "Fig. 2. Flujo de potencia activa por línea obtenido mediante\n "
        "flujo DC a partir del despacho económico."
    ),
):
    """Genera y exporta el flujo de potencia por línea (estándar IEEE).

    Cada barra del gráfico es una línea de transmisión. Un valor positivo
    indica que la potencia va de la barra de origen a la de destino, y uno
    negativo, el sentido contrario.

    Args:
        flujos_por_linea (dict[str, float]): ID de cada línea y su flujo
            de potencia activa, en MW.
        ruta_salida (str): Ruta del archivo a exportar (.pdf o .png).
        caption (str): Descripción técnica inferior (estándar IEEE).
    """
    lineas = list(flujos_por_linea.keys())
    flujos = np.array(list(flujos_por_linea.values()), dtype=float)

    fig, ax = plt.subplots(figsize=(7.5, 4.5))

    colores = plt.cm.viridis(np.linspace(0.25, 0.75, len(lineas)))
    ax.bar(
        lineas,
        flujos,
        color=colores,
        edgecolor="#1f2937",
        linewidth=0.9,
        width=0.55,
        zorder=3,
    )

    # Valor de cada flujo sobre su barra
    for x, valor in enumerate(flujos):
        ax.annotate(
            f"{valor:.1f}",
            (x, valor),
            xytext=(0, 4 if valor >= 0 else -12),
            textcoords="offset points",
            ha="center",
            fontsize=9,
        )

    # Referencia en 0 MW para distinguir el sentido del flujo
    ax.axhline(0.0, color="#1f2937", linewidth=0.9, zorder=4)

    ax.set_xlabel("Línea de Transmisión [-]", fontsize=10, fontweight="bold")
    ax.set_ylabel("Flujo de Potencia Activa [MW]", fontsize=10,
                  fontweight="bold")
    ax.grid(True, linestyle=":", linewidth=0.7, alpha=0.8, zorder=0)

    margen = 0.2 * max(float(np.max(np.abs(flujos))), 1.0)
    ax.set_ylim(min(0.0, float(np.min(flujos))) - margen,
                max(0.0, float(np.max(flujos))) + margen)

    fig.subplots_adjust(bottom=0.22)
    fig.text(
        0.5,
        0.04,
        caption,
        ha="center",
        va="center",
        fontsize=9,
        style="italic",
        wrap=True,
    )

    fig.savefig(ruta_salida, dpi=300, bbox_inches="tight")
    plt.close(fig)
