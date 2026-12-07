"""Pruebas unitarias para la calculadora de estadísticas básicas."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from main import DEFAULT_CSV_PATH, main
from src.calculator import (
    calculate_stats,
    export_to_json,
    format_report,
    load_numeric_columns,
)


class TestCalculator(unittest.TestCase):
    """Pruebas de cálculo estadístico y carga de archivos CSV."""

    def test_calculate_stats_single_mode(self) -> None:
        stats = calculate_stats("valores", [10.0, 20.0, 20.0, 30.0, 40.0])

        self.assertEqual(stats.column, "valores")
        self.assertEqual(stats.count, 5)
        self.assertAlmostEqual(stats.total, 120.0)
        self.assertAlmostEqual(stats.mean, 24.0)
        self.assertAlmostEqual(stats.median, 20.0)
        self.assertEqual(stats.modes, [20.0])
        self.assertAlmostEqual(stats.minimum, 10.0)
        self.assertAlmostEqual(stats.maximum, 40.0)
        self.assertAlmostEqual(stats.value_range, 30.0)
        self.assertIsNotNone(stats.stdev)
        self.assertIsNotNone(stats.variance)
        self.assertAlmostEqual(stats.variance, 130.0)

    def test_calculate_stats_multimodal(self) -> None:
        stats = calculate_stats("precios", [5.0, 10.0, 5.0, 10.0, 15.0])
        self.assertEqual(stats.modes, [5.0, 10.0])

    def test_calculate_stats_no_mode_when_all_unique(self) -> None:
        stats = calculate_stats("unicos", [1.0, 2.0, 3.0, 4.0])
        self.assertEqual(stats.modes, [])

    def test_calculate_stats_single_value(self) -> None:
        stats = calculate_stats("unico", [42.0])
        self.assertEqual(stats.count, 1)
        self.assertAlmostEqual(stats.mean, 42.0)
        self.assertAlmostEqual(stats.median, 42.0)
        self.assertEqual(stats.modes, [42.0])
        self.assertAlmostEqual(stats.value_range, 0.0)
        self.assertIsNone(stats.stdev)
        self.assertIsNone(stats.variance)

    def test_load_sample_csv_all_numeric_columns(self) -> None:
        columns = load_numeric_columns(DEFAULT_CSV_PATH)
        self.assertEqual(list(columns.keys()), ["precio", "cantidad", "total"])
        self.assertEqual(len(columns["precio"]), 12)
        self.assertEqual(len(columns["cantidad"]), 12)
        self.assertEqual(len(columns["total"]), 12)

    def test_load_sample_csv_selected_column(self) -> None:
        columns = load_numeric_columns(DEFAULT_CSV_PATH, selected_column="cantidad")
        self.assertEqual(list(columns.keys()), ["cantidad"])
        stats = calculate_stats("cantidad", columns["cantidad"])
        self.assertEqual(stats.modes, [5.0])

    def test_load_missing_file_raises(self) -> None:
        with self.assertRaises(FileNotFoundError):
            load_numeric_columns("data/no_existe.csv")

    def test_load_missing_column_raises(self) -> None:
        with self.assertRaises(ValueError):
            load_numeric_columns(DEFAULT_CSV_PATH, selected_column="inexistente")

    def test_load_non_numeric_column_raises(self) -> None:
        with self.assertRaises(ValueError):
            load_numeric_columns(DEFAULT_CSV_PATH, selected_column="producto")

    def test_load_empty_csv_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            empty_file = Path(tmp_dir) / "vacio.csv"
            empty_file.write_text("", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_numeric_columns(empty_file)

    def test_format_report_contains_key_sections(self) -> None:
        stats = calculate_stats("cantidad", [2.0, 5.0, 5.0])
        report = format_report([stats], "datos.csv")
        self.assertIn("Columna: cantidad", report)
        self.assertIn("Media (promedio):", report)
        self.assertIn("5.00", report)

    def test_cli_main_success_and_error(self) -> None:
        stdout_buf = io.StringIO()
        with redirect_stdout(stdout_buf):
            exit_code = main(["--columna", "precio"])
        self.assertEqual(exit_code, 0)
        self.assertIn("Columna: precio", stdout_buf.getvalue())

        stderr_buf = io.StringIO()
        with redirect_stderr(stderr_buf):
            err_code = main(["--columna", "no_existe"])
        self.assertEqual(err_code, 1)
        self.assertIn("Error:", stderr_buf.getvalue())

    def test_export_to_json_creates_valid_file_and_dirs(self) -> None:
        stats = [
            calculate_stats("precio", [10.0, 20.0, 20.0]),
            calculate_stats("unico", [5.0]),
        ]
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_file = Path(tmp_dir) / "salidas" / "reporte.json"
            result_path = export_to_json(stats, output_file, "data/datos.csv")

            self.assertEqual(result_path, output_file)
            self.assertTrue(output_file.is_file())

            data = json.loads(output_file.read_text(encoding="utf-8"))
            self.assertEqual(data["archivo_origen"], "data/datos.csv")
            self.assertIn("precio", data["columnas"])
            self.assertIn("unico", data["columnas"])
            self.assertEqual(data["columnas"]["precio"]["count"], 3)
            self.assertEqual(data["columnas"]["precio"]["modes"], [20.0])
            self.assertIsNone(data["columnas"]["unico"]["stdev"])
            self.assertIsNone(data["columnas"]["unico"]["variance"])

    def test_export_to_json_directory_raises(self) -> None:
        stats = [calculate_stats("precio", [10.0, 20.0])]
        with tempfile.TemporaryDirectory() as tmp_dir:
            with self.assertRaises(IsADirectoryError):
                export_to_json(stats, tmp_dir, "data/datos.csv")

    def test_cli_exportar_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_file = Path(tmp_dir) / "resultados.json"
            stdout_buf = io.StringIO()
            with redirect_stdout(stdout_buf):
                exit_code = main(
                    ["--columna", "precio", "--exportar", str(output_file)]
                )

            self.assertEqual(exit_code, 0)
            self.assertTrue(output_file.is_file())
            self.assertIn("Resultados exportados a JSON:", stdout_buf.getvalue())

            payload = json.loads(output_file.read_text(encoding="utf-8"))
            self.assertEqual(list(payload["columnas"].keys()), ["precio"])
            self.assertEqual(payload["columnas"]["precio"]["count"], 12)
            self.assertAlmostEqual(payload["columnas"]["precio"]["total"], 2173.0)

            stderr_buf = io.StringIO()
            with redirect_stderr(stderr_buf):
                err_code = main(["--exportar", tmp_dir])
            self.assertEqual(err_code, 1)
            self.assertIn("Error:", stderr_buf.getvalue())


if __name__ == "__main__":
    unittest.main()
