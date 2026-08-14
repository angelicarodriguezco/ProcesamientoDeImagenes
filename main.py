from pathlib import Path
from time import monotonic, perf_counter
from multiprocessing import Pipe, Process, freeze_support

import tkinter as tk

from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk

from src.fase1_entrada import a_escala_grises, leer_imagen
from src.fase3_filtros import (
    aplicar_laplaciano,
    aplicar_prewitt,
    aplicar_scharr,
    aplicar_sobel,
)
from src.fase4_salida import guardar_imagen


BASE_DIR = Path(__file__).resolve().parent
CARPETA_DATOS = BASE_DIR / "data"
CARPETA_ANTIGUA = CARPETA_DATOS / "salidas"

FUENTE = "Segoe UI"

COLOR_FONDO = "#0F172A"
COLOR_PANEL = "#111827"
COLOR_TARJETA = "#1E293B"
COLOR_PRIMARIO = "#38BDF8"
COLOR_PRIMARIO_HOVER = "#0EA5E9"
COLOR_VERDE = "#22C55E"
COLOR_VERDE_HOVER = "#16A34A"
COLOR_ROJO = "#F87171"
COLOR_ROJO_HOVER = "#EF4444"
COLOR_TEXTO = "#F8FAFC"
COLOR_TEXTO_SECUNDARIO = "#94A3B8"
COLOR_BORDE = "#334155"
COLOR_BLANCO = "#FFFFFF"

ESTADO_NORMAL = "normal"
ESTADO_DESHABILITADO = "disabled"

TEXTO_PROCESAR = "Procesar imagen"
TEXTO_PROCESANDO = "Procesando..."
TEXTO_LISTO = "Proceso listo"
TEXTO_CERRAR = "Cerrar app"
TEXTO_SELECCIONAR = "Seleccionar imagen"

TIEMPO_MINIMO_CARGA = 9.0


PASOS_PROGRESO = {
    50: (
        "Aplicando filtro Sobel...",
        "Calculando gradientes horizontal y vertical.",
        1000,
        60,
    ),
    60: (
        "Aplicando filtro Prewitt...",
        "Analizando cambios de intensidad entre píxeles.",
        1000,
        70,
    ),
    70: (
        "Aplicando filtro Scharr...",
        "Detectando bordes y detalles finos.",
        1000,
        75,
    ),
    75: (
        "Procesando gradientes...",
        "Combinando los resultados obtenidos.",
        750,
        80,
    ),
    80: (
        "Aplicando filtro Laplaciano...",
        "Analizando la segunda derivada de la imagen.",
        1000,
        85,
    ),
    85: (
        "Aplicando umbralización...",
        "Clasificando los píxeles como borde o fondo.",
        750,
        90,
    ),
    90: (
        "Reconstruyendo imágenes...",
        "Preparando los archivos de salida.",
        900,
        95,
    ),
}


def procesar_imagen_worker(
    ruta_imagen,
    carpeta_salida,
    conexion,
):
    try:
        ruta_imagen = Path(ruta_imagen)
        carpeta_salida = Path(carpeta_salida)

        extension = ruta_imagen.suffix.lower()

        extensiones_validas = {
            ".png",
            ".jpg",
            ".jpeg",
            ".bmp",
            ".webp",
        }

        if extension not in extensiones_validas:
            extension = ".png"

        imagen = leer_imagen(
            str(ruta_imagen)
        )

        imagen.save(
            carpeta_salida
            / f"imagen_original{extension}"
        )

        imagen_gris = a_escala_grises(
            imagen
        )

        guardar_imagen(
            imagen_gris,
            carpeta_salida
            / "escala_grises.png",
        )

        filtros = (
            (
                "Sobel",
                aplicar_sobel,
                "resultado_sobel.png",
            ),
            (
                "Prewitt",
                aplicar_prewitt,
                "resultado_prewitt.png",
            ),
            (
                "Scharr",
                aplicar_scharr,
                "resultado_scharr.png",
            ),
            (
                "Laplaciano",
                aplicar_laplaciano,
                "resultado_laplaciano.png",
            ),
        )

        tiempos = {}

        for nombre, funcion, archivo in filtros:
            inicio = perf_counter()

            resultado = funcion(
                imagen_gris
            )

            tiempos[nombre] = (
                perf_counter() - inicio
            )

            guardar_imagen(
                resultado,
                carpeta_salida / archivo,
            )

        conexion.send(
            {
                "ok": True,
                "tiempos": tiempos,
            }
        )

    except Exception as error:
        try:
            conexion.send(
                {
                    "ok": False,
                    "error": str(error),
                }
            )
        except OSError:
            pass

    finally:
        conexion.close()


class AplicacionProcesamientoImagenes:

    def __init__(self, root):
        self.root = root

        self.root.title(
            "Procesamiento Digital de Imágenes"
        )

        self.root.geometry(
            "1050x720"
        )

        self.root.minsize(
            950,
            650,
        )

        self.root.configure(
            bg=COLOR_FONDO
        )

        self.ruta_imagen = None
        self.imagen_preview = None
        self.ultima_carpeta = None

        self.proceso = None
        self.conexion_resultado = None

        self.procesamiento_terminado = False
        self.error_procesamiento = None
        self.finalizado_visual = False

        self.tiempos = {}
        self.inicio_visual = 0.0
        self.modal_actual = None

        CARPETA_DATOS.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.configurar_estilos()
        self.crear_interfaz()

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.cerrar_aplicacion,
        )

    def configurar_estilos(self):
        estilo = ttk.Style()

        try:
            estilo.theme_use("clam")
        except tk.TclError:
            pass

        estilo.configure(
            "Barra.Horizontal.TProgressbar",
            troughcolor=COLOR_BORDE,
            background=COLOR_PRIMARIO,
            bordercolor=COLOR_BORDE,
            lightcolor=COLOR_PRIMARIO,
            darkcolor=COLOR_PRIMARIO,
            thickness=16,
        )

    def crear_interfaz(self):
        self.crear_encabezado()

        cuerpo = tk.Frame(
            self.root,
            bg=COLOR_FONDO,
        )

        cuerpo.pack(
            fill="both",
            expand=True,
            padx=45,
            pady=20,
        )

        cuerpo.grid_columnconfigure(
            0,
            weight=1,
        )

        cuerpo.grid_columnconfigure(
            1,
            weight=1,
        )

        cuerpo.grid_rowconfigure(
            0,
            weight=1,
        )

        self.crear_panel_imagen(
            cuerpo
        )

        self.crear_panel_control(
            cuerpo
        )

        self.crear_pie()

    def crear_encabezado(self):
        encabezado = tk.Frame(
            self.root,
            bg=COLOR_FONDO,
        )

        encabezado.pack(
            fill="x",
            padx=45,
            pady=(30, 10),
        )

        tk.Label(
            encabezado,
            text="Procesamiento Digital de Imágenes",
            font=(FUENTE, 26, "bold"),
            bg=COLOR_FONDO,
            fg=COLOR_TEXTO,
        ).pack(
            anchor="w"
        )

        tk.Label(
            encabezado,
            text=(
                "Detección de bordes mediante "
                "Sobel, Prewitt, Scharr y Laplaciano"
            ),
            font=(FUENTE, 11),
            bg=COLOR_FONDO,
            fg=COLOR_TEXTO_SECUNDARIO,
        ).pack(
            anchor="w",
            pady=(4, 0),
        )

    def crear_panel_imagen(
        self,
        cuerpo,
    ):
        panel = tk.Frame(
            cuerpo,
            bg=COLOR_PANEL,
            highlightbackground=COLOR_BORDE,
            highlightthickness=1,
        )

        panel.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 12),
        )

        tk.Label(
            panel,
            text="Imagen de entrada",
            font=(FUENTE, 15, "bold"),
            bg=COLOR_PANEL,
            fg=COLOR_TEXTO,
        ).pack(
            anchor="w",
            padx=25,
            pady=(22, 15),
        )

        self.marco_preview = tk.Frame(
            panel,
            bg=COLOR_TARJETA,
            width=400,
            height=360,
            highlightbackground=COLOR_BORDE,
            highlightthickness=1,
        )

        self.marco_preview.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(0, 20),
        )

        self.marco_preview.pack_propagate(
            False
        )

        self.label_preview = tk.Label(
            self.marco_preview,
            text=(
                "No se ha seleccionado\n"
                "ninguna imagen"
            ),
            font=(FUENTE, 13),
            bg=COLOR_TARJETA,
            fg=COLOR_TEXTO_SECUNDARIO,
        )

        self.label_preview.pack(
            expand=True
        )

        self.boton_seleccionar = tk.Button(
            panel,
            text=TEXTO_SELECCIONAR,
            command=self.seleccionar_imagen,
            font=(FUENTE, 11, "bold"),
            bg=COLOR_PRIMARIO,
            fg="#082F49",
            activebackground=COLOR_PRIMARIO_HOVER,
            activeforeground=COLOR_BLANCO,
            disabledforeground="#64748B",
            relief="flat",
            bd=0,
            cursor="hand2",
            padx=20,
            pady=11,
        )

        self.boton_seleccionar.pack(
            fill="x",
            padx=25,
            pady=(0, 25),
        )

    def crear_panel_control(
        self,
        cuerpo,
    ):
        panel = tk.Frame(
            cuerpo,
            bg=COLOR_PANEL,
            highlightbackground=COLOR_BORDE,
            highlightthickness=1,
        )

        panel.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(12, 0),
        )

        tk.Label(
            panel,
            text="Procesamiento",
            font=(FUENTE, 15, "bold"),
            bg=COLOR_PANEL,
            fg=COLOR_TEXTO,
        ).pack(
            anchor="w",
            padx=25,
            pady=(22, 8),
        )

        self.label_archivo = tk.Label(
            panel,
            text="Selecciona una imagen para comenzar.",
            font=(FUENTE, 10),
            bg=COLOR_PANEL,
            fg=COLOR_TEXTO_SECUNDARIO,
            wraplength=400,
            justify="left",
        )

        self.label_archivo.pack(
            anchor="w",
            padx=25,
            pady=(0, 25),
        )

        self.crear_tarjeta_estado(
            panel
        )

        self.label_detalle = tk.Label(
            panel,
            text=(
                "Los resultados se guardarán "
                "automáticamente en la carpeta data."
            ),
            font=(FUENTE, 10),
            bg=COLOR_PANEL,
            fg=COLOR_TEXTO_SECUNDARIO,
            wraplength=400,
            justify="left",
        )

        self.label_detalle.pack(
            anchor="w",
            padx=25,
            pady=(0, 20),
        )

        self.boton_procesar = tk.Button(
            panel,
            text=TEXTO_PROCESAR,
            command=self.iniciar_procesamiento,
            font=(FUENTE, 12, "bold"),
            bg=COLOR_VERDE,
            fg="#052E16",
            activebackground=COLOR_VERDE_HOVER,
            activeforeground=COLOR_BLANCO,
            disabledforeground="#64748B",
            relief="flat",
            bd=0,
            cursor="hand2",
            padx=20,
            pady=12,
            state=ESTADO_DESHABILITADO,
        )

        self.boton_procesar.pack(
            fill="x",
            padx=25,
            pady=(0, 12),
        )

        self.boton_cerrar = tk.Button(
            panel,
            text=TEXTO_CERRAR,
            command=self.cerrar_aplicacion,
            font=(FUENTE, 10, "bold"),
            bg=COLOR_BORDE,
            fg=COLOR_TEXTO,
            activebackground=COLOR_ROJO_HOVER,
            activeforeground=COLOR_BLANCO,
            disabledforeground="#64748B",
            relief="flat",
            bd=0,
            cursor="hand2",
            padx=20,
            pady=10,
        )

        self.boton_cerrar.pack(
            fill="x",
            padx=25,
            pady=(0, 25),
        )

    def crear_tarjeta_estado(
        self,
        panel,
    ):
        tarjeta = tk.Frame(
            panel,
            bg=COLOR_TARJETA,
            highlightbackground=COLOR_BORDE,
            highlightthickness=1,
        )

        tarjeta.pack(
            fill="x",
            padx=25,
            pady=(0, 20),
        )

        self.label_estado = tk.Label(
            tarjeta,
            text="Esperando imagen",
            font=(FUENTE, 12, "bold"),
            bg=COLOR_TARJETA,
            fg=COLOR_PRIMARIO,
        )

        self.label_estado.pack(
            anchor="w",
            padx=20,
            pady=(18, 4),
        )

        self.label_porcentaje = tk.Label(
            tarjeta,
            text="0 %",
            font=(FUENTE, 28, "bold"),
            bg=COLOR_TARJETA,
            fg=COLOR_TEXTO,
        )

        self.label_porcentaje.pack(
            anchor="w",
            padx=20,
        )

        self.barra_progreso = ttk.Progressbar(
            tarjeta,
            orient="horizontal",
            mode="determinate",
            maximum=100,
            style="Barra.Horizontal.TProgressbar",
        )

        self.barra_progreso.pack(
            fill="x",
            padx=20,
            pady=(10, 20),
        )

    def crear_pie(self):
        tk.Label(
            self.root,
            text=(
                "MAT-03 Cálculo Diferencial e Integral  •  "
                "Procesamiento mediante derivadas discretas"
            ),
            font=(FUENTE, 9),
            bg=COLOR_FONDO,
            fg=COLOR_TEXTO_SECUNDARIO,
        ).pack(
            pady=(0, 20)
        )

    def seleccionar_imagen(self):
        ruta = filedialog.askopenfilename(
            title="Seleccionar imagen",
            filetypes=[
                (
                    "Archivos de imagen",
                    "*.png *.jpg *.jpeg *.bmp *.webp",
                ),
                (
                    "PNG",
                    "*.png",
                ),
                (
                    "JPEG",
                    "*.jpg *.jpeg",
                ),
                (
                    "Todos los archivos",
                    "*.*",
                ),
            ],
        )

        if not ruta:
            return

        self.ruta_imagen = Path(
            ruta
        )

        self.reiniciar_estado()

        self.label_archivo.config(
            text=(
                "Archivo seleccionado:\n"
                f"{self.ruta_imagen.name}"
            )
        )

        self.label_estado.config(
            text="Imagen lista para procesar",
            fg=COLOR_PRIMARIO,
        )

        self.label_detalle.config(
            text=(
                "Presiona «Procesar imagen» para aplicar "
                "Sobel, Prewitt, Scharr y Laplaciano."
            )
        )

        self.boton_procesar.config(
            text=TEXTO_PROCESAR,
            state=ESTADO_NORMAL,
            bg=COLOR_VERDE,
        )

        self.mostrar_preview(
            self.ruta_imagen
        )

    def reiniciar_estado(self):
        self.actualizar_progreso(
            0
        )

        self.procesamiento_terminado = False
        self.error_procesamiento = None
        self.finalizado_visual = False
        self.tiempos = {}

    def mostrar_preview(
        self,
        ruta,
    ):
        try:
            with Image.open(ruta) as imagen:
                imagen.thumbnail(
                    (380, 330)
                )

                self.imagen_preview = (
                    ImageTk.PhotoImage(
                        imagen.copy()
                    )
                )

            self.label_preview.config(
                image=self.imagen_preview,
                text="",
            )

        except Exception as error:
            messagebox.showerror(
                "Error",
                (
                    "No fue posible mostrar "
                    f"la imagen.\n\n{error}"
                ),
            )

    def obtener_siguiente_carpeta(self):
        numeros = []

        self.buscar_numeros_ejercicio(
            CARPETA_DATOS,
            numeros,
        )

        if CARPETA_ANTIGUA.exists():
            self.buscar_numeros_ejercicio(
                CARPETA_ANTIGUA,
                numeros,
            )

        siguiente = (
            max(numeros, default=0)
            + 1
        )

        carpeta = (
            CARPETA_DATOS
            / f"ejercicio_{siguiente}"
        )

        carpeta.mkdir(
            parents=True,
            exist_ok=False,
        )

        return carpeta

    @staticmethod
    def buscar_numeros_ejercicio(
        carpeta_base,
        numeros,
    ):
        for carpeta in carpeta_base.iterdir():
            if not carpeta.is_dir():
                continue

            if not carpeta.name.startswith(
                "ejercicio_"
            ):
                continue

            try:
                numero = int(
                    carpeta.name.removeprefix(
                        "ejercicio_"
                    )
                )

                numeros.append(
                    numero
                )

            except ValueError:
                continue

    def iniciar_procesamiento(self):
        if self.ruta_imagen is None:
            messagebox.showwarning(
                "Imagen requerida",
                "Primero debes seleccionar una imagen.",
            )
            return

        self.boton_seleccionar.config(
            state=ESTADO_DESHABILITADO
        )

        self.boton_procesar.config(
            text=TEXTO_PROCESANDO,
            state=ESTADO_DESHABILITADO,
        )

        self.actualizar_progreso(
            0
        )

        self.label_estado.config(
            text="Iniciando procesamiento...",
            fg=COLOR_PRIMARIO,
        )

        self.label_detalle.config(
            text="Preparando imagen y matrices..."
        )

        self.error_procesamiento = None
        self.procesamiento_terminado = False
        self.finalizado_visual = False
        self.tiempos = {}

        self.inicio_visual = monotonic()

        try:
            self.ultima_carpeta = (
                self.obtener_siguiente_carpeta()
            )

        except OSError as error:
            self.finalizar_con_error(
                str(error)
            )
            return

        conexion_lectura, conexion_escritura = (
            Pipe(duplex=False)
        )

        self.conexion_resultado = (
            conexion_lectura
        )

        self.proceso = Process(
            target=procesar_imagen_worker,
            args=(
                str(self.ruta_imagen),
                str(self.ultima_carpeta),
                conexion_escritura,
            ),
        )

        self.proceso.start()

        conexion_escritura.close()

        self.verificar_proceso()
        self.animar_progreso(1)

    def verificar_proceso(self):
        if self.finalizado_visual:
            return

        if self.conexion_resultado is None:
            return

        try:
            if self.conexion_resultado.poll():
                resultado = (
                    self.conexion_resultado.recv()
                )

                self.procesamiento_terminado = True

                if resultado.get("ok"):
                    self.tiempos = resultado.get(
                        "tiempos",
                        {},
                    )

                else:
                    self.error_procesamiento = (
                        resultado.get(
                            "error",
                            "Error desconocido",
                        )
                    )

                self.cerrar_conexion_resultado()
                self.finalizar_proceso_secundario()
                return

        except (EOFError, OSError):
            self.procesamiento_terminado = True
            self.error_procesamiento = (
                "El proceso terminó inesperadamente."
            )

            self.cerrar_conexion_resultado()
            return

        if (
            self.proceso is not None
            and not self.proceso.is_alive()
        ):
            self.procesamiento_terminado = True
            self.error_procesamiento = (
                "El procesamiento terminó "
                "sin devolver resultados."
            )

            self.cerrar_conexion_resultado()
            return

        self.root.after(
            100,
            self.verificar_proceso,
        )

    def animar_progreso(
        self,
        porcentaje,
    ):
        if self.finalizado_visual:
            return

        if self.error_procesamiento:
            self.finalizar_con_error(
                self.error_procesamiento
            )
            return

        if porcentaje < 50:
            self.animar_inicio(
                porcentaje
            )
            return

        if porcentaje in PASOS_PROGRESO:
            self.ejecutar_paso_visual(
                porcentaje
            )
            return

        self.esperar_finalizacion()

    def animar_inicio(
        self,
        porcentaje,
    ):
        self.actualizar_progreso(
            porcentaje
        )

        estado, detalle = (
            self.obtener_estado_inicial(
                porcentaje
            )
        )

        self.label_estado.config(
            text=estado
        )

        self.label_detalle.config(
            text=detalle
        )

        self.root.after(
            40,
            lambda: self.animar_progreso(
                porcentaje + 1
            ),
        )

    @staticmethod
    def obtener_estado_inicial(
        porcentaje,
    ):
        if porcentaje < 12:
            return (
                "Leyendo imagen...",
                "Analizando el archivo seleccionado.",
            )

        if porcentaje < 25:
            return (
                "Convirtiendo a escala de grises...",
                "Calculando la intensidad de cada píxel.",
            )

        if porcentaje < 38:
            return (
                "Preparando matriz de píxeles...",
                "Representando la imagen numéricamente.",
            )

        return (
            "Preparando convolución...",
            "Preparando los kernels y el manejo de bordes.",
        )

    def ejecutar_paso_visual(
        self,
        porcentaje,
    ):
        estado, detalle, espera, siguiente = (
            PASOS_PROGRESO[porcentaje]
        )

        self.actualizar_progreso(
            porcentaje
        )

        self.label_estado.config(
            text=estado
        )

        self.label_detalle.config(
            text=detalle
        )

        self.root.after(
            espera,
            lambda: self.animar_progreso(
                siguiente
            ),
        )

    def esperar_finalizacion(self):
        if self.finalizado_visual:
            return

        self.actualizar_progreso(
            95
        )

        self.label_estado.config(
            text="Finalizando procesamiento..."
        )

        self.label_detalle.config(
            text=(
                "Guardando los resultados "
                "del ejercicio."
            )
        )

        tiempo_transcurrido = (
            monotonic()
            - self.inicio_visual
        )

        if self.error_procesamiento:
            self.finalizar_con_error(
                self.error_procesamiento
            )
            return

        if (
            not self.procesamiento_terminado
            or tiempo_transcurrido
            < TIEMPO_MINIMO_CARGA
        ):
            self.root.after(
                150,
                self.esperar_finalizacion,
            )
            return

        self.root.after(
            500,
            self.actualizar_progreso_final,
        )

    def actualizar_progreso(
        self,
        porcentaje,
    ):
        self.barra_progreso[
            "value"
        ] = porcentaje

        self.label_porcentaje.config(
            text=f"{porcentaje} %"
        )

    def actualizar_progreso_final(self):
        if self.finalizado_visual:
            return

        self.finalizado_visual = True

        self.actualizar_progreso(
            100
        )

        self.label_estado.config(
            text="Procesamiento completado",
            fg=COLOR_VERDE,
        )

        nombre_carpeta = (
            self.ultima_carpeta.name
        )

        texto_tiempos = "\n".join(
            f"{nombre}: {tiempo:.6f} s"
            for nombre, tiempo in self.tiempos.items()
        )

        self.label_detalle.config(
            text=(
                "✓ Proceso finalizado correctamente.\n\n"
                "Resultados guardados en:\n"
                f"data/{nombre_carpeta}\n\n"
                f"{texto_tiempos}"
            )
        )

        self.boton_seleccionar.config(
            state=ESTADO_DESHABILITADO
        )

        self.boton_procesar.config(
            text=TEXTO_LISTO,
            state=ESTADO_DESHABILITADO,
        )

        self.boton_cerrar.config(
            state=ESTADO_DESHABILITADO
        )

        self.root.protocol(
            "WM_DELETE_WINDOW",
            lambda: None,
        )

        self.mostrar_modal_exito(
            nombre_carpeta
        )

    def mostrar_modal_exito(
        self,
        nombre_carpeta,
    ):
        modal = tk.Toplevel(
            self.root
        )

        self.modal_actual = modal

        modal.overrideredirect(
            True
        )

        modal.configure(
            bg=COLOR_FONDO
        )

        modal.transient(
            self.root
        )

        modal.grab_set()

        ancho = 500
        alto = 410

        self.root.update_idletasks()

        x = (
            self.root.winfo_x()
            + self.root.winfo_width() // 2
            - ancho // 2
        )

        y = (
            self.root.winfo_y()
            + self.root.winfo_height() // 2
            - alto // 2
        )

        modal.geometry(
            f"{ancho}x{alto}+{x}+{y}"
        )

        sombra = tk.Frame(
            modal,
            bg="#020617",
        )

        sombra.place(
            x=17,
            y=17,
            width=466,
            height=376,
        )

        tarjeta = tk.Frame(
            modal,
            bg=COLOR_PANEL,
            highlightbackground=COLOR_BORDE,
            highlightthickness=1,
        )

        tarjeta.place(
            x=10,
            y=10,
            width=466,
            height=376,
        )

        canvas = tk.Canvas(
            tarjeta,
            width=90,
            height=90,
            bg=COLOR_PANEL,
            highlightthickness=0,
        )

        canvas.pack(
            pady=(28, 8)
        )

        canvas.create_oval(
            7,
            7,
            83,
            83,
            fill=COLOR_VERDE,
            outline="",
        )

        canvas.create_text(
            45,
            44,
            text="✓",
            fill=COLOR_BLANCO,
            font=(FUENTE, 33, "bold"),
        )

        tk.Label(
            tarjeta,
            text="¡Proceso completado!",
            font=(FUENTE, 21, "bold"),
            bg=COLOR_PANEL,
            fg=COLOR_TEXTO,
        ).pack(
            pady=(2, 6)
        )

        tk.Label(
            tarjeta,
            text=(
                "La imagen fue procesada correctamente."
            ),
            font=(FUENTE, 10),
            bg=COLOR_PANEL,
            fg=COLOR_TEXTO_SECUNDARIO,
        ).pack()

        marco_carpeta = tk.Frame(
            tarjeta,
            bg=COLOR_TARJETA,
            highlightbackground=COLOR_BORDE,
            highlightthickness=1,
        )

        marco_carpeta.pack(
            fill="x",
            padx=45,
            pady=(20, 20),
        )

        tk.Label(
            marco_carpeta,
            text=(
                "APRECIE LOS RESULTADOS "
                "EN LA CARPETA"
            ),
            font=(FUENTE, 8, "bold"),
            bg=COLOR_TARJETA,
            fg=COLOR_TEXTO_SECUNDARIO,
        ).pack(
            pady=(12, 4)
        )

        tk.Label(
            marco_carpeta,
            text=f"data/{nombre_carpeta}",
            font=(FUENTE, 12, "bold"),
            bg=COLOR_TARJETA,
            fg=COLOR_PRIMARIO,
        ).pack(
            pady=(0, 12)
        )

        tk.Button(
            tarjeta,
            text="Aceptar",
            command=self.cerrar_aplicacion,
            font=(FUENTE, 11, "bold"),
            bg=COLOR_VERDE,
            fg="#052E16",
            activebackground=COLOR_VERDE_HOVER,
            activeforeground=COLOR_BLANCO,
            relief="flat",
            bd=0,
            cursor="hand2",
            pady=11,
        ).pack(
            fill="x",
            padx=45,
            pady=(0, 25),
        )

        modal.bind(
            "<Return>",
            lambda _evento: (
                self.cerrar_aplicacion()
            ),
        )

        modal.bind(
            "<Escape>",
            lambda _evento: None,
        )

        modal.focus_force()

    def finalizar_con_error(
        self,
        error,
    ):
        if self.finalizado_visual:
            return

        self.finalizado_visual = True

        self.cerrar_conexion_resultado()
        self.finalizar_proceso_secundario()

        self.label_estado.config(
            text="Error durante el procesamiento",
            fg=COLOR_ROJO,
        )

        self.label_detalle.config(
            text=str(error)
        )

        self.boton_seleccionar.config(
            state=ESTADO_NORMAL
        )

        self.boton_procesar.config(
            text=TEXTO_PROCESAR,
            state=ESTADO_NORMAL,
        )

        self.boton_cerrar.config(
            state=ESTADO_NORMAL
        )

        messagebox.showerror(
            "Error",
            (
                "Ocurrió un error al procesar "
                f"la imagen:\n\n{error}"
            ),
        )

        self.finalizado_visual = False

    def cerrar_conexion_resultado(self):
        if self.conexion_resultado is None:
            return

        try:
            self.conexion_resultado.close()
        except OSError:
            pass

        self.conexion_resultado = None

    def finalizar_proceso_secundario(self):
        if self.proceso is None:
            return

        try:
            if self.proceso.is_alive():
                self.proceso.terminate()

            self.proceso.join(
                timeout=2
            )

            self.proceso.close()

        except (OSError, ValueError):
            pass

        self.proceso = None

    def cerrar_modal_forzado(self):
        if self.modal_actual is None:
            return

        try:
            self.modal_actual.grab_release()
        except tk.TclError:
            pass

        try:
            self.modal_actual.destroy()
        except tk.TclError:
            pass

        self.modal_actual = None

    def cerrar_aplicacion(self):
        self.finalizado_visual = True

        self.cerrar_conexion_resultado()
        self.finalizar_proceso_secundario()
        self.cerrar_modal_forzado()

        try:
            self.root.quit()
        except tk.TclError:
            pass

        try:
            self.root.destroy()
        except tk.TclError:
            pass


def main():
    freeze_support()

    root = tk.Tk()

    AplicacionProcesamientoImagenes(
        root
    )

    root.mainloop()


if __name__ == "__main__":
    main()