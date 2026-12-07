# Calculadora de Estadísticas Básicas desde CSV

Proyecto sencillo en Python que lee un archivo CSV con encabezados, detecta automáticamente las columnas numéricas y calcula estadísticas descriptivas básicas por consola.

## Características

- Detección automática de columnas numéricas (ignora columnas de texto y celdas vacías).
- Cálculo de:
  - Cantidad de datos válidos
  - Suma
  - Media (promedio)
  - Mediana
  - Moda (soporta distribuciones multimodales)
  - Mínimo, máximo y rango
  - Desviación estándar muestral y varianza muestral
- Opción para analizar todas las columnas numéricas o una columna específica.
- Exportación opcional de los resultados a un archivo JSON estructurado (`--exportar`).
- Implementado solo con la biblioteca estándar de Python (sin dependencias externas).

## Estructura del Proyecto

```text
Pruebas-Antigravity/
├── data/
│   └── datos.csv                 # Archivo CSV de ejemplo
├── src/
│   ├── __init__.py               # Exportación del paquete
│   └── calculator.py             # Carga de CSV y cálculos estadísticos
├── tests/
│   └── test_calculator.py        # Pruebas unitarias (unittest)
├── main.py                       # Punto de entrada por línea de comandos (CLI)
├── requirements.txt              # Dependencias del proyecto
└── README.md                     # Documentación e instrucciones de uso
```

## Requisitos

- **Python 3.10 o superior** (no es necesario instalar librerías adicionales).

Si deseas crear un entorno virtual de forma opcional:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Uso

### 1. Ejecutar con el archivo de ejemplo (`data/datos.csv`)

```powershell
python main.py
```

### 2. Analizar solo una columna específica

```powershell
python main.py --columna precio
```

También puedes usar la versión corta `-c`:

```powershell
python main.py -c cantidad
```

### 3. Usar un archivo CSV propio

```powershell
python main.py --archivo ruta/a/tu_archivo.csv
```

Combinando archivo personalizado y columna:

```powershell
python main.py -f ruta/a/tu_archivo.csv -c ventas
```

### 4. Exportar resultados a JSON

Usa `--exportar` (o `-e`) para guardar los resultados en un archivo JSON (se crean las carpetas padre automáticamente si no existen):

```powershell
python main.py --exportar resultados.json
```

También puedes combinarlo con `--archivo` y `--columna`:

```powershell
python main.py -f data/datos.csv -c precio --exportar salida/precio.json
```

Estructura del JSON generado:

```json
{
  "archivo_origen": "...\\data\\datos.csv",
  "columnas": {
    "precio": {
      "count": 12,
      "total": 2173.0,
      "mean": 181.08333333333334,
      "median": 60.0,
      "modes": [25.5, 60.0],
      "minimum": 12.0,
      "maximum": 1200.0,
      "value_range": 1188.0,
      "stdev": 332.91418723239485,
      "variance": 110831.85606060606
    }
  }
}
```

### 5. Ver ayuda de argumentos

```powershell
python main.py --help
```

## Ejemplo de Salida

```text
======================================================
CALCULADORA DE ESTADÍSTICAS BÁSICAS (CSV)
Archivo: ...\data\datos.csv
======================================================

Columna: precio
------------------------------------------------------
  Cantidad de datos:       12
  Suma:                    2,173.00
  Media (promedio):        181.08
  Mediana:                 60.00
  Moda:                    25.50, 60.00
  Mínimo:                  12.00
  Máximo:                  1,200.00
  Rango:                   1,188.00
  Desviación estándar:     332.91
  Varianza:                110,831.86
======================================================
```

## Pruebas

Ejecuta la suite de pruebas unitarias con:

```powershell
python -m unittest discover -s tests -v
```
