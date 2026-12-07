"""Script principal para ejecutar la calculadora de estadísticas básicas desde CSV."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from src.calculator import (
    calculate_stats,
    export_to_json,
    format_report,
    load_numeric_columns,
)

DEFAULT_CSV_PATH = Path(__file__).resolve().parent / "data" / "datos.csv"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Configura y analiza los argumentos de línea de comandos."""
    parser = argparse.ArgumentParser(
        description=(
            "Calcula estadísticas descriptivas básicas (media, mediana, moda, "
            "mínimo, máximo, rango, desviación estándar y varianza) a partir de un CSV."
        )
    )
    parser.add_argument(
        "-f",
        "--archivo",
        type=Path,
        default=DEFAULT_CSV_PATH,
        help="Ruta al archivo CSV de entrada (por defecto: data/datos.csv).",
    )
    parser.add_argument(
        "-c",
        "--columna",
        type=str,
        default=None,
        help=(
            "Nombre de una columna numérica específica a analizar. "
            "Si se omite, se analizan todas las columnas numéricas."
        ),
    )
    parser.add_argument(
        "-e",
        "--exportar",
        type=Path,
        default=None,
        help="Ruta del archivo JSON donde exportar los resultados (opcional).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Punto de entrada principal de la aplicación CLI."""
    args = parse_args(argv)

    try:
        numeric_columns = load_numeric_columns(
            csv_path=args.archivo,
            selected_column=args.columna,
        )
        stats_list = [
            calculate_stats(column_name, values)
            for column_name, values in numeric_columns.items()
        ]
        exported_path: Path | None = None
        if args.exportar is not None:
            exported_path = export_to_json(
                stats_list=stats_list,
                output_path=args.exportar,
                source_path=args.archivo,
            )
    except (FileNotFoundError, ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(format_report(stats_list, args.archivo))
    if exported_path is not None:
        print(f"\nResultados exportados a JSON: {exported_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
