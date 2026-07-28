"""Fase 2: motor de convolución (correlación) con bucles explícitos."""

import numpy as np

from src.fase1_entrada import aplicar_padding


def convolucionar(
    matriz_imagen: np.ndarray,
    kernel: np.ndarray,
    padding: str = "zero",
) -> np.ndarray:
    """
    Aplica correlación 2D entre la imagen y el kernel (sin rotar el kernel).

    Retorna una matriz float64 del mismo tamaño que matriz_imagen,
    sin recortar ni normalizar valores.
    """
    if matriz_imagen.ndim != 2:
        raise ValueError("matriz_imagen debe ser una matriz 2D")

    if kernel.ndim != 2:
        raise ValueError("kernel debe ser una matriz 2D")

    filas_k, columnas_k = kernel.shape
    if filas_k != columnas_k:
        raise ValueError("kernel debe ser cuadrado")

    if filas_k % 2 == 0:
        raise ValueError("kernel debe tener tamaño impar")

    k = filas_k // 2
    imagen_padded = aplicar_padding(matriz_imagen, grosor=k, modo=padding)

    alto, ancho = matriz_imagen.shape
    resultado = np.zeros((alto, ancho), dtype=np.float64)

    for i in range(alto):
        for j in range(ancho):
            suma = 0.0
            for ki in range(filas_k):
                for kj in range(columnas_k):
                    suma += (
                        imagen_padded[i + ki, j + kj]
                        * kernel[ki, kj]
                    )
            resultado[i, j] = suma

    return resultado
