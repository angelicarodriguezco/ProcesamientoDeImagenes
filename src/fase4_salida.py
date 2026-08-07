"""Fase 4: normalización, reconstrucción y guardado de imágenes."""

from pathlib import Path

import numpy as np
from PIL import Image


def normalizar(matriz: np.ndarray) -> np.ndarray:
    """Normaliza una matriz numérica al rango de 0 a 255."""

    if matriz.ndim != 2:
        raise ValueError("La matriz debe ser bidimensional")

    minimo = float(np.min(matriz))
    maximo = float(np.max(matriz))

    if maximo == minimo:
        return np.zeros_like(
            matriz,
            dtype=np.uint8,
        )

    resultado = (
        (matriz - minimo)
        * 255.0
        / (maximo - minimo)
    )

    resultado = np.clip(
        resultado,
        0,
        255,
    )

    return resultado.astype(np.uint8)


def guardar_imagen(
    matriz: np.ndarray,
    nombre_archivo: str | Path,
    aplicar_normalizacion: bool = False,
) -> Path:
    """Convierte una matriz en imagen y la guarda en disco."""

    if matriz.ndim != 2:
        raise ValueError("La matriz debe ser bidimensional")

    ruta = Path(nombre_archivo)

    ruta.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    if aplicar_normalizacion:
        matriz_salida = normalizar(matriz)
    else:
        matriz_salida = np.clip(
            matriz,
            0,
            255,
        ).astype(np.uint8)

    imagen = Image.fromarray(
        matriz_salida,
        mode="L",
    )

    imagen.save(ruta)

    print(f"Imagen guardada como: {ruta}")

    return ruta


def normalizar_y_guardar(
    matriz: np.ndarray,
    nombre_archivo: str | Path,
) -> Path:
    """Normaliza una matriz y guarda el resultado como imagen."""

    return guardar_imagen(
        matriz,
        nombre_archivo,
        aplicar_normalizacion=True,
    )