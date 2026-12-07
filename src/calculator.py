"""Módulo para cargar archivos CSV y calcular estadísticas descriptivas básicas."""

from __future__ import annotations

import csv
import json
import math
import statistics
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class ColumnStats:
    """Resumen de estadísticas básicas para una columna numérica."""

    column: str
    count: int
    total: float
    mean: float
    median: float
    modes: list[float]
    minimum: float
    maximum: float
    value_range: float
    stdev: float | None
    variance: float | None


def _try_parse_float(raw_value: str | None) -> float | None:
    """Intenta convertir una cadena a float finito; devuelve None si no aplica."""
    if raw_value is None:
        return None
    cleaned = raw_value.strip()
    if not cleaned:
        return None
    try:
        parsed = float(cleaned)
    except ValueError:
        return None
    if not math.isfinite(parsed):
        return None
    return parsed


def load_numeric_columns(
    csv_path: str | Path,
    selected_column: str | None = None,
) -> dict[str, list[float]]:
    """Lee un archivo CSV y extrae las columnas con valores numéricos.

    Args:
        csv_path: Ruta al archivo CSV con encabezados.
        selected_column: Nombre opcional de una columna específica a analizar.

    Returns:
        Diccionario que mapea el nombre de cada columna numérica a su lista de valores.

    Raises:
        FileNotFoundError: Si el archivo CSV no existe.
        ValueError: Si el CSV no tiene encabezados, no contiene filas,
            la columna solicitada no existe o no hay datos numéricos válidos.
    """
    path = Path(csv_path)
    if not path.is_file():
        raise FileNotFoundError(f"No se encontró el archivo CSV: {path}")

    with path.open(mode="r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        if not reader.fieldnames:
            raise ValueError("El archivo CSV está vacío o no contiene encabezados.")

        fieldnames = [name.strip() for name in reader.fieldnames if name is not None]
        if selected_column is not None and selected_column not in fieldnames:
            available = ", ".join(fieldnames)
            raise ValueError(
                f"La columna '{selected_column}' no existe en el CSV. "
                f"Columnas disponibles: {available}"
            )

        target_columns = [selected_column] if selected_column is not None else fieldnames
        values_by_column: dict[str, list[float]] = {col: [] for col in target_columns}
        row_count = 0

        for row in reader:
            row_count += 1
            normalized_row = {
                key.strip(): value for key, value in row.items() if key is not None
            }
            for col in target_columns:
                parsed = _try_parse_float(normalized_row.get(col))
                if parsed is not None:
                    values_by_column[col].append(parsed)

    if row_count == 0:
        raise ValueError("El archivo CSV no contiene registros de datos.")

    numeric_columns = {
        col: values for col, values in values_by_column.items() if values
    }

    if not numeric_columns:
        if selected_column is not None:
            raise ValueError(
                f"La columna '{selected_column}' no contiene valores numéricos válidos."
            )
        raise ValueError("No se encontraron columnas con valores numéricos en el CSV.")

    return numeric_columns


def calculate_stats(column: str, values: list[float]) -> ColumnStats:
    """Calcula estadísticas descriptivas básicas para una lista de números.

    Nota sobre la moda: cuando existen múltiples valores y todos aparecen solo
    una vez, `modes` se devuelve vacío para indicar que no existe moda repetida.
    """
    if not values:
        raise ValueError(f"La columna '{column}' no contiene valores para calcular.")

    count = len(values)
    total = sum(values)
    mean = statistics.fmean(values)
    median = statistics.median(values)
    minimum = min(values)
    maximum = max(values)
    value_range = maximum - minimum

    counts = Counter(values)
    max_freq = max(counts.values())
    if count > 1 and max_freq == 1:
        modes: list[float] = []
    else:
        modes = sorted(val for val, freq in counts.items() if freq == max_freq)

    if count >= 2:
        stdev: float | None = statistics.stdev(values)
        variance: float | None = statistics.variance(values)
    else:
        stdev = None
        variance = None

    return ColumnStats(
        column=column,
        count=count,
        total=total,
        mean=mean,
        median=median,
        modes=modes,
        minimum=minimum,
        maximum=maximum,
        value_range=value_range,
        stdev=stdev,
        variance=variance,
    )


def _format_number(value: float | None) -> str:
    """Formatea un valor numérico con 2 decimales o 'N/A' si es None."""
    if value is None:
        return "N/A (requiere >= 2 datos)"
    return f"{value:,.2f}"


def format_report(stats_list: list[ColumnStats], source_path: str | Path) -> str:
    """Genera un reporte legible en texto plano con las estadísticas calculadas."""
    lines = [
        "=" * 54,
        "CALCULADORA DE ESTADÍSTICAS BÁSICAS (CSV)",
        f"Archivo: {source_path}",
        "=" * 54,
    ]

    for item in stats_list:
        modes_text = (
            ", ".join(f"{mode:,.2f}" for mode in item.modes)
            if item.modes
            else "Sin moda (valores únicos)"
        )
        lines.extend(
            [
                "",
                f"Columna: {item.column}",
                "-" * 54,
                f"  {'Cantidad de datos:':<24} {item.count}",
                f"  {'Suma:':<24} {_format_number(item.total)}",
                f"  {'Media (promedio):':<24} {_format_number(item.mean)}",
                f"  {'Mediana:':<24} {_format_number(item.median)}",
                f"  {'Moda:':<24} {modes_text}",
                f"  {'Mínimo:':<24} {_format_number(item.minimum)}",
                f"  {'Máximo:':<24} {_format_number(item.maximum)}",
                f"  {'Rango:':<24} {_format_number(item.value_range)}",
                f"  {'Desviación estándar:':<24} {_format_number(item.stdev)}",
                f"  {'Varianza:':<24} {_format_number(item.variance)}",
            ]
        )

    lines.append("=" * 54)
    return "\n".join(lines)


def export_to_json(
    stats_list: list[ColumnStats],
    output_path: str | Path,
    source_path: str | Path,
) -> Path:
    """Exporta las estadísticas calculadas a un archivo JSON estructurado.

    Args:
        stats_list: Lista de estadísticas calculadas por columna.
        output_path: Ruta de destino del archivo JSON.
        source_path: Ruta del archivo CSV original analizado.

    Returns:
        Ruta del archivo JSON generado.
    """
    destination = Path(output_path)
    if destination.exists() and destination.is_dir():
        raise IsADirectoryError(
            f"La ruta de exportación es un directorio, no un archivo: {destination}"
        )

    destination.parent.mkdir(parents=True, exist_ok=True)

    columnas_data: dict[str, dict[str, object]] = {}
    for item in stats_list:
        item_dict = asdict(item)
        column_name = item_dict.pop("column")
        columnas_data[column_name] = item_dict

    payload = {
        "archivo_origen": str(source_path),
        "columnas": columnas_data,
    }

    with destination.open(mode="w", encoding="utf-8") as json_file:
        json.dump(payload, json_file, ensure_ascii=False, indent=2)

    return destination
