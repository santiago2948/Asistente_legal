"""Ejecuta los casos de data/test/casos.xlsx contra el sistema RAG.

Lee la columna "Pregunta" y guarda cada respuesta en la columna "Resultado",
para revisarla a mano contra "esperado". Cada ejecución reemplaza los
resultados anteriores.

Uso (con el Excel cerrado):
    python scripts/tests.py              # todos los casos
    python scripts/tests.py --limite 3   # solo los 3 primeros
"""

import argparse
import math
import os
import sys
from copy import copy
from pathlib import Path

from openpyxl import load_workbook

# config.py usa rutas relativas a la raíz del proyecto
RAIZ = Path(__file__).resolve().parent.parent
os.chdir(RAIZ)
sys.path.insert(0, str(RAIZ))

from RAG_system import inicialize_RAG_system

EXCEL = RAIZ / "data" / "test" / "casos.xlsx"
ALTO_LINEA = 14.4
ALTO_MAXIMO = 409  # límite de Excel por fila


def buscar_columnas(hoja):
    """Devuelve {nombre en minúsculas: número de columna} según la fila 1."""
    columnas = {
        str(celda.value).strip().lower(): celda.column
        for celda in hoja[1]
        if celda.value
    }
    for nombre in ("pregunta", "resultado"):
        if nombre not in columnas:
            raise SystemExit(f"Falta la columna '{nombre}' en {EXCEL.name}")
    return columnas


def guardar(libro):
    try:
        libro.save(EXCEL)
    except PermissionError:
        raise SystemExit(f"No se puede escribir en {EXCEL.name}. Cierra Excel y reintenta.")


def escribir_resultado(hoja, fila, columna, texto):
    """Escribe la respuesta y ajusta el alto de la fila para que se lea entera."""
    celda = hoja.cell(fila, columna)
    celda.value = texto
    celda.data_type = "s"  # siempre texto, aunque empiece por "="
    alineacion = copy(celda.alignment)
    alineacion.wrap_text = True
    alineacion.vertical = "top"
    celda.alignment = alineacion

    ancho = hoja.column_dimensions[celda.column_letter].width
    lineas = sum(max(1, math.ceil(len(l) / (ancho - 3))) for l in texto.split("\n"))
    alto_actual = hoja.row_dimensions[fila].height or ALTO_LINEA
    hoja.row_dimensions[fila].height = min(max(alto_actual, lineas * ALTO_LINEA), ALTO_MAXIMO)


def main():
    parser = argparse.ArgumentParser(description="Ejecuta los casos de prueba del RAG")
    parser.add_argument("--limite", type=int, help="ejecutar solo los primeros N casos")
    args = parser.parse_args()

    libro = load_workbook(EXCEL)
    hoja = libro.active
    columnas = buscar_columnas(hoja)
    col_pregunta, col_resultado = columnas["pregunta"], columnas["resultado"]

    filas = [
        f for f in range(2, hoja.max_row + 1) if hoja.cell(f, col_pregunta).value
    ][: args.limite]

    # Borrar primero evita mezclar respuestas de dos ejecuciones distintas,
    # y detecta si el Excel está abierto antes de gastar llamadas a la API.
    for fila in range(2, hoja.max_row + 1):
        hoja.cell(fila, col_resultado).value = None
    hoja.column_dimensions[hoja.cell(1, col_resultado).column_letter].width = 80
    guardar(libro)

    # Se usa la cadena directamente y no query_rag(), porque query_rag()
    # devuelve los errores como si fueran respuestas del modelo.
    cadena, _ = inicialize_RAG_system()

    errores = 0
    for n, fila in enumerate(filas, 1):
        pregunta = str(hoja.cell(fila, col_pregunta).value).strip()
        print(f"[{n}/{len(filas)}] {' '.join(pregunta.split())[:80]}", flush=True)
        try:
            respuesta = cadena.invoke(pregunta)
        except Exception as e:
            errores += 1
            respuesta = f"ERROR DE EJECUCIÓN: {type(e).__name__}: {e}"
            print(f"    {respuesta}")
        escribir_resultado(hoja, fila, col_resultado, respuesta)
        guardar(libro)  # tras cada caso, para no perder lo ya hecho

    print(f"\nCasos ejecutados: {len(filas)} | Errores: {errores}")
    print(f"Resultados en {EXCEL}")
    return 1 if errores else 0


if __name__ == "__main__":
    sys.exit(main())
