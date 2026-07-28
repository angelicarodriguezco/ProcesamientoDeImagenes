"""Fase 1: lectura de imagen, escala de grises y padding."""

from PIL import Image
import numpy as np


def leer_imagen(ruta: str) -> Image.Image:
    """Abre una imagen desde disco y la asegura en modo RGB."""
    imagen = Image.open(ruta)
    if imagen.mode != "RGB":
        imagen = imagen.convert("RGB")
    return imagen


def a_escala_grises(imagen: Image.Image) -> np.ndarray:
    """
    Convierte una imagen RGB a escala de grises.

    Usa Y = 0.299*R + 0.587*G + 0.114*B.
    Retorna una matriz float64 2D con valores en [0, 255], sin normalizar.
    """
    arreglo = np.asarray(imagen, dtype=np.float64)
    gris = (
        0.299 * arreglo[:, :, 0]
        + 0.587 * arreglo[:, :, 1]
        + 0.114 * arreglo[:, :, 2]
    )
    return gris


def aplicar_padding(
    matriz: np.ndarray,
    grosor: int,
    modo: str = "zero",
) -> np.ndarray:
    """
    Extiende los bordes de la matriz según el modo indicado.

    - "zero": relleno con ceros.
    - "replicate": repite el valor del borde.
    """
    if grosor < 0:
        raise ValueError(f"grosor inválido: {grosor}")
    if grosor == 0:
        return matriz.copy()

    alto, ancho = matriz.shape
    resultado = np.zeros(
        (alto + 2 * grosor, ancho + 2 * grosor),
        dtype=np.float64,
    )

    if modo == "zero":
        resultado[grosor : grosor + alto, grosor : grosor + ancho] = matriz
        return resultado

    if modo == "replicate":
        # Región central
        resultado[grosor : grosor + alto, grosor : grosor + ancho] = matriz

        # Bordes superior e inferior (filas)
        for i in range(grosor):
            resultado[i, grosor : grosor + ancho] = matriz[0, :]
            resultado[grosor + alto + i, grosor : grosor + ancho] = matriz[-1, :]

        # Bordes izquierdo y derecho (columnas), incluidas esquinas
        for j in range(grosor):
            resultado[:, j] = resultado[:, grosor]
            resultado[:, grosor + ancho + j] = resultado[:, grosor + ancho - 1]

        return resultado

    raise ValueError(f"modo de padding inválido: {modo!r}")
