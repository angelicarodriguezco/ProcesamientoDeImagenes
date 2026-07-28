"""Demo Fases 1–2: lectura, escala de grises y convolución."""

from pathlib import Path

import numpy as np

from src.fase1_entrada import a_escala_grises, leer_imagen
from src.fase2_convolucion import convolucionar

RUTA_IMAGEN = Path(__file__).resolve().parent / "data" / "ejemplo.png"

KERNEL_IDENTIDAD = np.array(
    [[0, 0, 0], [0, 1, 0], [0, 0, 0]],
    dtype=np.float64,
)

KERNEL_PROMEDIO = np.ones((3, 3), dtype=np.float64) / 9.0


def _estadisticas(matriz: np.ndarray, nombre: str) -> None:
    print(f"  {nombre}:")
    print(f"    shape: {matriz.shape}")
    print(f"    min:   {matriz.min():.4f}")
    print(f"    max:   {matriz.max():.4f}")
    print(f"    mean:  {matriz.mean():.4f}")


def main() -> None:
    if not RUTA_IMAGEN.is_file():
        print(f"No se encontró la imagen de prueba: {RUTA_IMAGEN}")
        print("Coloca un archivo PNG en data/ejemplo.png y vuelve a ejecutar.")
        return

    imagen = leer_imagen(str(RUTA_IMAGEN))
    print(f"Imagen cargada: {RUTA_IMAGEN} ({imagen.size[0]}×{imagen.size[1]}, RGB)")

    gris = a_escala_grises(imagen)
    _estadisticas(gris, "Escala de grises")

    resultado_identidad = convolucionar(gris, KERNEL_IDENTIDAD, padding="zero")
    _estadisticas(resultado_identidad, "Convolución (kernel identidad 3×3)")

    resultado_promedio = convolucionar(gris, KERNEL_PROMEDIO, padding="zero")
    _estadisticas(resultado_promedio, "Convolución (kernel promedio 3×3)")


if __name__ == "__main__":
    main()
