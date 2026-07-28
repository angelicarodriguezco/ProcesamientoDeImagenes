"""
Casos de prueba para Fases 1 y 2 con matrices pequeñas.

Ejecutar desde la raíz del proyecto:
    python tests/test_fases_1_2.py
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.fase2_convolucion import convolucionar


def _assert_allclose(actual, expected, nombre: str) -> None:
    if not np.allclose(actual, expected):
        raise AssertionError(
            f"{nombre} falló.\nEsperado:\n{expected}\nObtenido:\n{actual}"
        )


def test_kernel_identidad_3x3() -> None:
    """
    Caso 1 — Kernel identidad 3×3 sobre matriz 3×3 conocida.

    Kernel (solo el centro vale 1):
        [[0, 0, 0],
         [0, 1, 0],
         [0, 0, 0]]

    Imagen:
        [[1, 2, 3],
         [4, 5, 6],
         [7, 8, 9]]

    Cada píxel solo se multiplica por sí mismo → salida igual a la entrada.
    """
    imagen = np.array(
        [[1, 2, 3], [4, 5, 6], [7, 8, 9]],
        dtype=np.float64,
    )
    kernel_identidad = np.array(
        [[0, 0, 0], [0, 1, 0], [0, 0, 0]],
        dtype=np.float64,
    )

    resultado = convolucionar(imagen, kernel_identidad, padding="zero")

    _assert_allclose(resultado, imagen, "kernel identidad 3×3")


def test_kernel_suma_central() -> None:
    """
    Caso 2 — Kernel de suma (todos 1) 3×3; verificar píxel central a mano.

    Imagen:
        [[10, 20, 30],
         [40, 50, 60],
         [70, 80, 90]]

    Ventana 3×3 completa en el centro (1,1):
        10 + 20 + 30 + 40 + 50 + 60 + 70 + 80 + 90 = 450

    Esquina (0,0) con padding zero (ceros fuera):
        0 + 0 + 0 + 0 + 10 + 20 + 0 + 40 + 50 = 120
    """
    imagen = np.array(
        [[10, 20, 30], [40, 50, 60], [70, 80, 90]],
        dtype=np.float64,
    )
    kernel_suma = np.ones((3, 3), dtype=np.float64)

    resultado = convolucionar(imagen, kernel_suma, padding="zero")

    assert resultado[1, 1] == 450.0, (
        f"píxel central esperado 450, obtenido {resultado[1, 1]}"
    )
    assert resultado[0, 0] == 120.0, (
        f"esquina (0,0) esperada 120, obtenida {resultado[0, 0]}"
    )


def test_padding_replicate_vs_zero_en_esquina() -> None:
    """
    Caso 3 — Misma imagen y kernel; esquina (0,0) distinta según padding.

    Imagen:
        [[100, 200, 300],
         [400, 500, 600],
         [700, 800, 900]]

    Kernel: todos 1 (3×3).

    padding="zero" en (0,0):
        ventana = [[0, 0, 0], [0, 100, 200], [0, 400, 500]] → 1200

    padding="replicate" en (0,0):
        ventana = [[100, 100, 200],
                   [100, 100, 200],
                   [400, 400, 500]] → 2100
    """
    imagen = np.array(
        [[100, 200, 300], [400, 500, 600], [700, 800, 900]],
        dtype=np.float64,
    )
    kernel_suma = np.ones((3, 3), dtype=np.float64)

    resultado_zero = convolucionar(imagen, kernel_suma, padding="zero")
    resultado_replicate = convolucionar(imagen, kernel_suma, padding="replicate")

    assert resultado_zero[0, 0] == 1200.0, (
        f"zero en (0,0): esperado 1200, obtenido {resultado_zero[0, 0]}"
    )
    assert resultado_replicate[0, 0] == 2100.0, (
        f"replicate en (0,0): esperado 2100, obtenido {resultado_replicate[0, 0]}"
    )
    assert resultado_zero[0, 0] != resultado_replicate[0, 0], (
        "zero y replicate deben dar valores distintos en la esquina"
    )


def main() -> None:
    pruebas = [
        test_kernel_identidad_3x3,
        test_kernel_suma_central,
        test_padding_replicate_vs_zero_en_esquina,
    ]

    for prueba in pruebas:
        prueba()
        print(f"OK  {prueba.__name__}")

    print(f"\n{len(pruebas)} pruebas pasaron.")


if __name__ == "__main__":
    main()
