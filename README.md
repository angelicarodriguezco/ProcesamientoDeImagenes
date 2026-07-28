# ProcesamientoDeImagenes

Repositorio para la aplicación de Cálculo: pipeline de procesamiento de imágenes por fases.

## Requisitos

- Python 3.10 o superior
- Dependencias: `numpy`, `Pillow`

## Instalación

Desde la raíz del proyecto:

```bash
pip install -r requirements.txt
```

## Demo (Fases 1 y 2)

Coloca una imagen de prueba en `data/ejemplo.png` y ejecuta:

```bash
python main.py
```

El script:

1. Lee la imagen y la convierte a escala de grises (`Y = 0.299·R + 0.587·G + 0.114·B`).
2. Aplica convolución con un kernel identidad 3×3 (la salida debe coincidir con la entrada en valores).
3. Aplica convolución con un kernel promedio 3×3 (suavizado).
4. Imprime la forma (`shape`) y estadísticas básicas (`min`, `max`, `mean`) de cada matriz.

Si `data/ejemplo.png` no existe, el programa indica dónde colocar la imagen.

## Pruebas

Los casos de prueba de Fases 1 y 2 son un script ejecutable (no requiere pytest):

```bash
python tests/test_fases_1_2.py
```

También puedes usar pytest si ya lo tienes instalado:

```bash
python -m pytest tests/test_fases_1_2.py -v
```

## Estructura del proyecto

```
ProcesamientoDeImagenes/
├── main.py                   # demo Fases 1–2
├── data/ejemplo.png          # imagen de prueba (añadir manualmente)
├── src/
│   ├── fase1_entrada.py      # leer_imagen, a_escala_grises, aplicar_padding
│   ├── fase2_convolucion.py  # convolucionar
│   ├── fase3_filtros.py      # stub — filtros de bordes (pendiente)
│   └── fase4_salida.py       # stub — normalización y guardado (pendiente)
└── tests/test_fases_1_2.py
```

## Notas técnicas

- La convolución implementada es **correlación** (el kernel no se rota 180°).
- Padding disponible: `"zero"` (por defecto) y `"replicate"`.
- Firma pública: `convolucionar(matriz_imagen, kernel, padding="zero")`.
