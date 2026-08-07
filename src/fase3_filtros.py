"""Fase 3: implementación de filtros de detección de bordes.

Utiliza la función convolucionar() desarrollada en la Fase 2.
"""

import numpy as np

from src.fase2_convolucion import convolucionar


# ==========================
# Kernels
# ==========================

SOBEL_X = np.array(
    [
        [-1, 0, 1],
        [-2, 0, 2],
        [-1, 0, 1],
    ],
    dtype=np.float64,
)

SOBEL_Y = np.array(
    [
        [-1, -2, -1],
        [0, 0, 0],
        [1, 2, 1],
    ],
    dtype=np.float64,
)

PREWITT_X = np.array(
    [
        [-1, 0, 1],
        [-1, 0, 1],
        [-1, 0, 1],
    ],
    dtype=np.float64,
)

PREWITT_Y = np.array(
    [
        [-1, -1, -1],
        [0, 0, 0],
        [1, 1, 1],
    ],
    dtype=np.float64,
)

SCHARR_X = np.array(
    [
        [-3, 0, 3],
        [-10, 0, 10],
        [-3, 0, 3],
    ],
    dtype=np.float64,
)

SCHARR_Y = np.array(
    [
        [-3, -10, -3],
        [0, 0, 0],
        [3, 10, 3],
    ],
    dtype=np.float64,
)

LAPLACIANO = np.array(
    [
        [0, 1, 0],
        [1, -4, 1],
        [0, 1, 0],
    ],
    dtype=np.float64,
)

PROMEDIO = np.ones(
    (3, 3),
    dtype=np.float64,
) / 9.0


# ==========================
# Funciones generales
# ==========================

def filtro_gradiente(
    imagen: np.ndarray,
    kernel_x: np.ndarray,
    kernel_y: np.ndarray,
    umbral: float = 120,
    padding: str = "replicate",
) -> np.ndarray:
    """Calcula Gx, Gy, la magnitud del gradiente y aplica un umbral."""

    gx = convolucionar(
        imagen,
        kernel_x,
        padding=padding,
    )

    gy = convolucionar(
        imagen,
        kernel_y,
        padding=padding,
    )

    magnitud = np.sqrt(
        np.square(gx)
        + np.square(gy)
    )

    salida = np.where(
        magnitud >= umbral,
        255,
        0,
    )

    return salida.astype(np.uint8)


# ==========================
# Sobel
# ==========================

def aplicar_sobel(
    imagen: np.ndarray,
    umbral: float = 120,
    padding: str = "replicate",
) -> np.ndarray:
    """Aplica el filtro Sobel."""

    return filtro_gradiente(
        imagen,
        SOBEL_X,
        SOBEL_Y,
        umbral,
        padding,
    )


# ==========================
# Prewitt
# ==========================

def aplicar_prewitt(
    imagen: np.ndarray,
    umbral: float = 120,
    padding: str = "replicate",
) -> np.ndarray:
    """Aplica el filtro Prewitt."""

    return filtro_gradiente(
        imagen,
        PREWITT_X,
        PREWITT_Y,
        umbral,
        padding,
    )


# ==========================
# Scharr
# ==========================

def aplicar_scharr(
    imagen: np.ndarray,
    umbral: float = 120,
    padding: str = "replicate",
) -> np.ndarray:
    """Aplica el filtro Scharr."""

    return filtro_gradiente(
        imagen,
        SCHARR_X,
        SCHARR_Y,
        umbral,
        padding,
    )


# ==========================
# Laplaciano
# ==========================

def aplicar_laplaciano(
    imagen: np.ndarray,
    umbral: float = 20,
    padding: str = "replicate",
) -> np.ndarray:
    """Suaviza la imagen, aplica Laplaciano y posteriormente un umbral."""

    suavizada = convolucionar(
        imagen,
        PROMEDIO,
        padding=padding,
    )

    laplaciano = convolucionar(
        suavizada,
        LAPLACIANO,
        padding=padding,
    )

    salida = np.where(
        np.abs(laplaciano) >= umbral,
        255,
        0,
    )

    return salida.astype(np.uint8)