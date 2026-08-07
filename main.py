"""Prueba completa de las fases 1, 2, 3 y 4."""

from pathlib import Path
from time import perf_counter

from src.fase1_entrada import (
    a_escala_grises,
    leer_imagen,
)
from src.fase3_filtros import (
    aplicar_laplaciano,
    aplicar_prewitt,
    aplicar_scharr,
    aplicar_sobel,
)
from src.fase4_salida import guardar_imagen


BASE_DIR = Path(__file__).resolve().parent
RUTA_IMAGEN = BASE_DIR / "data" / "ejemplo.png"
CARPETA_SALIDA = BASE_DIR / "data" / "salidas"


def ejecutar_filtro(
    nombre: str,
    funcion,
    imagen_gris,
) -> None:
    """Ejecuta un filtro, mide el tiempo y guarda su resultado."""

    inicio = perf_counter()

    resultado = funcion(imagen_gris)

    tiempo = perf_counter() - inicio

    ruta = CARPETA_SALIDA / f"{nombre}.png"

    guardar_imagen(
        resultado,
        ruta,
    )

    print(
        f"{nombre}: {tiempo:.6f} segundos"
    )


def main() -> None:
    """Ejecuta los cuatro filtros."""

    if not RUTA_IMAGEN.is_file():
        print(
            f"No se encontró la imagen: {RUTA_IMAGEN}"
        )
        return

    imagen = leer_imagen(
        str(RUTA_IMAGEN)
    )

    imagen_gris = a_escala_grises(
        imagen
    )

    guardar_imagen(
        imagen_gris,
        CARPETA_SALIDA / "escala_grises.png",
    )

    ejecutar_filtro(
        "resultado_sobel",
        aplicar_sobel,
        imagen_gris,
    )

    ejecutar_filtro(
        "resultado_prewitt",
        aplicar_prewitt,
        imagen_gris,
    )

    ejecutar_filtro(
        "resultado_scharr",
        aplicar_scharr,
        imagen_gris,
    )

    ejecutar_filtro(
        "resultado_laplaciano",
        aplicar_laplaciano,
        imagen_gris,
    )

    print("\nProceso completado correctamente.")


if __name__ == "__main__":
    main()