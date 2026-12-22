# Molecular Bioactivity Pipeline: EGFR Inhibitor Prediction

## 1. Descripción del proyecto

Este proyecto desarrolla un pipeline de bioinformática, quimioinformática y Machine Learning para analizar y predecir la actividad inhibitoria experimental de moléculas frente al receptor del factor de crecimiento epidérmico (EGFR).

El objetivo es investigar si es posible estimar la potencia inhibitoria de una molécula a partir de su estructura química, utilizando datos experimentales provenientes de **[ChEMBL](https://www.ebi.ac.uk/chembl/)**.

**Pregunta de investigación:**

¿Es posible predecir la potencia inhibitoria experimental de una molécula frente a EGFR a partir de su estructura química?

Se plantea un problema de aprendizaje supervisado de regresión, utilizando pIC50 como variable objetivo y representaciones moleculares derivadas de SMILES como variables predictoras.

El proyecto integra las siguientes etapas:

- Ingesta de datos desde la API de ChEMBL.
- Limpieza, filtrado y transformación de datos mediante Polars y DuckDB.
- Persistencia de datos en SQLite mediante SQLAlchemy.
- Generación de características moleculares con RDKit.
- Entrenamiento, optimización y evaluación de modelos de Machine Learning con Scikit-Learn.
- Exportación del modelo entrenado y generación de predicciones a partir de nuevas estructuras químicas.

## 2. Arquitectura del proyecto

```text
molecular-bioactivity-pipeline/
│
├── data/
│   └── processed/
│       ├── egfr_assay_metadata.parquet
│       └── egfr_molecular_dataset.parquet
│
├── database/
│   └── egfr_bioactivity.db
│
├── notebooks/
│   ├── 00_auditoria_chembl.ipynb
│   ├── 01_ingesta_chembl.ipynb
│   ├── 02_procesamiento_etl.ipynb
│   ├── 03_persistencia_base_datos.ipynb
│   └── 04_representacion_molecular_modelado.ipynb
│
├── src/
│   ├── ingestion/
│   │   ├── __init__.py
│   │   └── chembl_api.py
│   ├── processing/
│   │   ├── __init__.py
│   │   └── etl.py
│   ├── database/
│   │   ├── __init__.py
│   │   ├── connection.py
│   │   ├── models.py
│   │   └── operations.py
│   ├── modeling/
│   │   ├── __init__.py
│   │   ├── molecular_features.py
│   │   ├── model_training.py
│   │   └── prediction.py
│   ├── run_pipeline.py
│   └── run_prediction.py
│
├── reports/
│   ├── figures/
│   │   ├── comparacion_modelos.png
│   │   ├── distribucion_residuos.png
│   │   └── valores_reales_vs_predichos.png
│   ├── model_comparison.csv
│   └── model_evaluation.csv
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

**Archivos que no están incluidos en el repositorio público:**

- `data/raw/egfr_ic50_raw.jsonl`: archivo original de registros de ChEMBL. Por su tamaño, no se incluyó en GitHub. Puede generarse nuevamente mediante el proceso de ingesta.
- `models/random_forest_morgan.joblib`: modelo entrenado y exportado localmente. No está incluido en GitHub debido a su tamaño. Debe generarse ejecutando el notebook de modelado.

Los archivos procesados, la base de datos SQLite, los notebooks, el código fuente y los reportes sí están incluidos.

## 3. Fuente de datos

Los datos se obtuvieron de **ChEMBL**, una base de datos de bioactividad molecular que integra información experimental de compuestos, ensayos y blancos biológicos.

- **Blanco molecular:** EGFR.
- **Identificador ChEMBL:** CHEMBL203.
- **Tipo de actividad:** IC50.
- **Registros originales recuperados:** 26.600.
- **Moléculas únicas en los registros originales:** 14.776.
- **Moléculas en el dataset final:** 8.327.

Se seleccionaron registros con unidades nM, relaciones de medida exactas, valores positivos y estructuras químicas disponibles. También se filtraron los registros según su relación con el blanco molecular.

Las mediciones de una misma molécula se agregaron utilizando la mediana de pIC50, conservando metadatos sobre la cantidad y variabilidad de las mediciones.

### Variable objetivo

La variable objetivo es pIC50, calculada a partir de IC50 expresada en nM:

\[
pIC50 = 9 - \log_{10}(IC50\ [nM])
\]

Un valor mayor de pIC50 representa una mayor potencia inhibitoria experimental.

## 4. Tecnologías utilizadas

| Área | Herramientas |
|---|---|
| Ingesta | Python, Requests, ChEMBL API |
| Procesamiento | Polars, DuckDB, PyArrow |
| Base de datos | SQLite, SQLAlchemy |
| Química computacional | RDKit |
| Machine Learning | Scikit-Learn |
| Análisis y visualización | NumPy, Pandas, SciPy, Matplotlib |
| Entorno | JupyterLab |

## 5. Instalación y configuración

### Requisitos previos

- Python 3.12.
- Conda o un entorno virtual de Python.
- Git (opcional, para clonar el repositorio).

### Obtener el repositorio

```bash
git clone https://github.com/luisina14BIO/molecular-bioactivity-pipeline.git
cd molecular-bioactivity-pipeline
```

### Crear el entorno

Con Conda:

```bash
conda create -n molecular_bioactivity python=3.12
conda activate molecular_bioactivity
```

### Instalar dependencias

```bash
pip install -r requirements.txt
```

### Configurar variables de entorno

Crear un archivo `.env` a partir de `.env.example`:

```bash
cp .env.example .env
```

El archivo contiene los parámetros de conexión y consulta a ChEMBL:

```env
CHEMBL_BASE_URL=https://www.ebi.ac.uk/chembl/api/data
CHEMBL_TARGET_ID=CHEMBL203
CHEMBL_STANDARD_TYPE=IC50
CHEMBL_PAGE_SIZE=1000
```

La API pública de ChEMBL no requiere una clave de autenticación.

## 6. Ejecución del proyecto

El proyecto incluye cinco notebooks que documentan las etapas de investigación y desarrollo:

| Notebook | Contenido |
|---|---|
| 00 | Auditoría exploratoria de ChEMBL y selección del blanco molecular. |
| 01 | Ingesta de registros de actividad experimental. |
| 02 | Limpieza, transformación y construcción del dataset molecular. |
| 03 | Persistencia y verificación de los datos en SQLite. |
| 04 | Representación molecular, entrenamiento y evaluación de modelos. |

### 6.1. Ingesta y reconstrucción del pipeline

El archivo original `egfr_ic50_raw.jsonl` no está incluido en el repositorio. Para reconstruirlo, ejecutar el proceso de ingesta documentado en:

`notebooks/01_ingesta_chembl.ipynb`

Una vez generado el archivo original y disponibles los metadatos de ensayos, ejecutar desde la raíz del proyecto:

```bash
python src/run_pipeline.py
```

Este script:

1. Verifica la disponibilidad de los archivos de entrada.
2. Carga los registros originales de ChEMBL.
3. Recupera los metadatos de ensayos.
4. Construye el dataset molecular mediante el módulo ETL.
5. Guarda el dataset procesado en formato Parquet.
6. Persiste los datos en SQLite.
7. Verifica la lectura de los registros desde la base de datos.

El pipeline integrado reutiliza los archivos locales existentes y no vuelve a descargar los registros originales de la API.

### 6.2. Entrenamiento y evaluación del modelo

La base de datos `database/egfr_bioactivity.db` está incluida en el repositorio.

Por lo tanto, es posible ejecutar las etapas de representación molecular, entrenamiento y evaluación sin descargar nuevamente los registros originales de ChEMBL ni reconstruir el pipeline completo.

Para entrenar el modelo, ejecutar:

`notebooks/04_representacion_molecular_modelado.ipynb`

Al finalizar el entrenamiento, el modelo seleccionado se exporta localmente a:

`models/random_forest_morgan.joblib`

Este archivo no está incluido en el repositorio público y debe generarse mediante la ejecución del notebook.

### 6.3. Ejecutar predicciones

Las predicciones requieren disponer previamente del modelo entrenado en:

`models/random_forest_morgan.joblib`

Una vez generado, ejecutar desde la raíz del proyecto:

```bash
python src/run_prediction.py --smiles "CCO"
```

También es posible ingresar varias moléculas:

```bash
python src/run_prediction.py --smiles "CCO" "CC(=O)O"
```

Para guardar los resultados en CSV:

```bash
python src/run_prediction.py --smiles "CCO" --output reports/predictions.csv
```

El script verifica la existencia del modelo antes de realizar las predicciones. Si no está disponible, informa que debe generarse mediante el notebook de modelado.

Los resultados incluyen:

- SMILES de la molécula.
- pIC50 predicho.
- IC50 estimado en nM.

## 7. Representación molecular y modelado

Se compararon tres estrategias de representación molecular:

- **Morgan Fingerprints:** fingerprints circulares con radio 2 y 2048 bits.
- **Descriptores fisicoquímicos:** ocho propiedades moleculares.
- **Representación combinada:** fingerprints Morgan y descriptores fisicoquímicos (2056 características).

Se entrenaron y compararon tres algoritmos de regresión:

- Ridge Regression.
- Random Forest Regressor.
- Extra Trees Regressor.

La optimización de hiperparámetros se realizó mediante GridSearchCV y validación cruzada GroupKFold de cinco particiones.

### Estrategia de validación

Se utilizó una separación por scaffolds moleculares mediante Bemis-Murcko scaffolds y GroupShuffleSplit.

Esta estrategia evita que moléculas con el mismo scaffold aparezcan simultáneamente en entrenamiento y prueba, permitiendo evaluar la capacidad de generalización frente a estructuras químicas no representadas durante el entrenamiento.

- **Conjunto de entrenamiento:** 7.077 moléculas.
- **Conjunto de prueba:** 1.250 moléculas.
- **Scaffolds compartidos entre ambos conjuntos:** 0.

## 8. Resultados

El modelo seleccionado fue **Random Forest con Morgan Fingerprints**, elegido por su desempeño en validación cruzada.

### Comparación de modelos

Los mejores resultados de validación cruzada (RMSE) fueron:

| Modelo y representación | RMSE CV |
|---|---:|
| Random Forest + Morgan | 0.8296 |
| Random Forest + combinada | 0.8397 |
| Extra Trees + combinada | 0.9672 |
| Extra Trees + Morgan | 1.0104 |
| Random Forest + descriptores | 1.0893 |
| Extra Trees + descriptores | 1.0920 |
| Ridge + combinada | 1.1196 |
| Ridge + Morgan | 1.1201 |
| Ridge + descriptores | 1.1838 |

### Evaluación del modelo seleccionado

| Métrica | Entrenamiento | Prueba |
|---|---:|---:|
| R² | 0.9544 | 0.5867 |
| MAE | 0.1895 | 0.5951 |
| RMSE | 0.2703 | 0.7999 |

En el conjunto de prueba, el modelo obtuvo un R² de 0.5867 y un MAE de 0.5951 unidades de pIC50.

La diferencia entre las métricas de entrenamiento y prueba evidencia una brecha de generalización compatible con sobreajuste. Este comportamiento debe considerarse al interpretar las predicciones, especialmente porque la evaluación por scaffolds plantea un escenario exigente: predecir moléculas pertenecientes a familias estructurales no vistas durante el entrenamiento.

El análisis de errores también mostró un mejor desempeño en el rango intermedio de pIC50 que en los extremos de la distribución.

### Visualizaciones y reportes

Los resultados se encuentran disponibles en `reports/`:

- `model_comparison.csv`: comparación de modelos.
- `model_evaluation.csv`: métricas del modelo seleccionado.
- `figures/comparacion_modelos.png`: comparación de desempeño.
- `figures/distribucion_residuos.png`: distribución de errores.
- `figures/valores_reales_vs_predichos.png`: valores experimentales frente a predicciones.

## 9. Limitaciones y consideraciones científicas

- Los valores de pIC50 provienen de mediciones experimentales realizadas bajo diferentes condiciones y formatos de ensayo.
- La mediana utilizada para agregar mediciones representa un resumen de los registros seleccionados para cada molécula, no una constante universal de actividad.
- La predicción estima la potencia inhibitoria experimental reportada frente a EGFR; no representa eficacia clínica ni permite inferir directamente el comportamiento de un fármaco en pacientes.
- La separación por scaffolds evalúa la generalización a familias químicas no vistas y puede producir resultados inferiores a los obtenidos con particiones aleatorias.
- La brecha entre entrenamiento y prueba indica que existe margen para mejorar la generalización del modelo.

## 10. Conclusión

Se desarrolló un pipeline reproducible que integra ingesta de datos de bioactividad, procesamiento y normalización, persistencia en una base de datos relacional, representación molecular y modelado predictivo.

Los resultados muestran que los fingerprints Morgan combinados con Random Forest ofrecieron el mejor desempeño entre las representaciones y algoritmos evaluados.

El proyecto constituye una aplicación de herramientas de ciencia de datos y quimioinformática al análisis de bioactividad molecular, con especial interés en su potencial aplicación a etapas exploratorias de *drug discovery*.

## 11. Autoría

Proyecto desarrollado como trabajo final de Data Science II, con aplicación de técnicas de bioinformática, quimioinformática y Machine Learning a la predicción de bioactividad molecular.
