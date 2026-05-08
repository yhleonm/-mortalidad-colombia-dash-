# Dashboard de Análisis de Mortalidad en Colombia (2019)

## Introducción del proyecto
Este proyecto consiste en una aplicación web interactiva desarrollada en Python utilizando Dash y Plotly. Su propósito principal es procesar y visualizar de manera dinámica los datos demográficos y regionales de mortalidad en Colombia durante el año 2019, utilizando microdatos oficiales proporcionados por el DANE.

## Objetivo
El objetivo de la aplicación es transformar conjuntos de datos complejos (Anexo 1 de Mortalidad, Anexo 2 de Códigos CIE-10, y Divipola) en representaciones visuales comprensibles. Esto permite a investigadores, estudiantes y público en general identificar rápidamente patrones, tendencias (como la evolución mensual), causas principales de deceso, impacto de la violencia y diferencias significativas de mortalidad entre regiones, sexos y ciclos de vida.

## Estructura del proyecto
La estructura del repositorio es la siguiente:
```text
/
├── app.py                # Archivo principal de la aplicación con la lógica de Dash y Plotly
├── requirements.txt      # Lista de dependencias de Python necesarias para la ejecución
├── README.md             # Documentación del proyecto (este archivo)
└── data/                 # Carpeta que contiene los datos del DANE (no incluidos en el repo por tamaño)
    ├── Anexo1.NoFetal2019_CE_15-03-23.xlsx
    ├── Anexo2.CodigosDeMuerte_CE_15-03-23.xlsx
    └── Divipola_CE_.xlsx
```
*Nota: Por el peso de los archivos, es posible que la carpeta `data` se ignore en `.gitignore` o se deba manejar cuidadosamente. Para Render, subiremos los archivos si están por debajo del límite de GitHub (100MB), de lo contrario se requeriría Git LFS o una base de datos externa.*

## Requisitos
Las librerías principales necesarias para ejecutar la aplicación se encuentran en `requirements.txt`:
- `dash` y `dash-bootstrap-components` (Para la interfaz web y estructura HTML/CSS)
- `pandas` y `openpyxl` (Para manipulación y lectura de los archivos Excel)
- `plotly` (Para la generación de gráficos interactivos)
- `requests` (Para consumir el GeoJSON de Colombia)
- `gunicorn` (Servidor WSGI para el despliegue en producción)

## Despliegue en Render (Paso a Paso)
Render es una plataforma PaaS (Platform as a Service) gratuita y fácil de usar. A continuación, los pasos seguidos para desplegar esta aplicación:

### Paso 1: Subir el código a GitHub
1. Entra a tu cuenta de GitHub (https://github.com) y haz clic en el botón verde **"New"** (o "New repository").
2. Nombra tu repositorio (ejemplo: `mortalidad-colombia-dash`), déjalo como **Público** (Public) y haz clic en **"Create repository"**.
3. En tu computador, abre la terminal o línea de comandos, ve a la carpeta del proyecto (`actividad_4`) y ejecuta estos comandos (uno por uno):
   ```bash
   git init
   git add .
   git commit -m "Primer commit: Dashboard de mortalidad"
   git branch -M main
   git remote add origin https://github.com/TU_USUARIO/mortalidad-colombia-dash.git
   git push -u origin main
   ```
   *(Asegúrate de cambiar la URL por la que te dé GitHub en la pantalla de tu nuevo repo).*

### Paso 2: Conectar GitHub con Render
1. Ve a [Render.com](https://render.com/) y crea una cuenta o inicia sesión con tu cuenta de GitHub.
2. En el panel de control de Render (Dashboard), haz clic en el botón **"New +"** en la esquina superior derecha y selecciona **"Web Service"**.
3. En la página que se abre, busca la opción que dice **"Build and deploy from a Git repository"** y haz clic en **"Next"**.
4. Verás una lista de tus repositorios de GitHub. Encuentra el que acabas de crear (`mortalidad-colombia-dash`) y haz clic en **"Connect"**.

### Paso 3: Configurar el Web Service en Render
Llena el formulario con la siguiente configuración:
- **Name**: `dashboard-mortalidad-tuapellido` (o el que prefieras).
- **Region**: Selecciona cualquiera (ej. `US East (Ohio)`).
- **Branch**: `main`.
- **Runtime**: `Python 3`.
- **Build Command**: `pip install -r requirements.txt`.
- **Start Command**: `gunicorn app:server`. *(Esto es crucial: le dice a Render que use gunicorn para lanzar la variable `server` que definimos en `app.py`)*.
- **Instance Type**: Selecciona **"Free"** ($0/month).

5. Haz clic en el botón **"Create Web Service"** en la parte inferior.
6. ¡Listo! Render empezará a instalar las librerías y a desplegar tu app. En unos minutos, verás un mensaje verde de `Live` y te proporcionará un enlace (URL) en la parte superior izquierda (ejemplo: `https://dashboard-mortalidad-xyz.onrender.com`). Esa es la URL que entregarás en la actividad.

## Software
- **Lenguaje**: Python 3
- **Framework Web**: Dash (por Plotly)
- **Visualización**: Plotly Express y Plotly Graph Objects
- **Estilos**: Dash Bootstrap Components (Tema 'SLATE' para estética premium oscura)

## Instalación (Ejecución Local)
Si deseas clonar el repositorio y ejecutar la aplicación en tu computadora local:
1. Clona el repositorio:
   ```bash
   git clone https://github.com/TU_USUARIO/mortalidad-colombia-dash.git
   ```
2. Accede a la carpeta:
   ```bash
   cd mortalidad-colombia-dash
   ```
3. Instala los requerimientos:
   ```bash
   pip install -r requirements.txt
   ```
4. Ejecuta la aplicación:
   ```bash
   python app.py
   ```
5. Abre tu navegador y dirígete a `http://127.0.0.1:8050/`.

## Visualizaciones con explicaciones de los resultados
La aplicación integra gráficos interactivos que revelan hallazgos clave:
1. **Mapa de Distribución de Muertes**: Permite visualizar espacialmente qué departamentos concentran la mayor cantidad de decesos. Regiones más pobladas como Antioquia o Bogotá D.C. tienden a presentar colores más intensos, evidenciando una correlación directa entre densidad demográfica y volumen de mortalidad.
2. **Top 10 Principales Causas de Muerte (Tabla)**: Ordena los diagnósticos CIE-10 más frecuentes. Frecuentemente, enfermedades del sistema circulatorio e isquémicas del corazón lideran estas estadísticas, lo cual es vital para políticas de salud pública.
3. **Evolución de Muertes por Mes (Líneas)**: Muestra la estacionalidad de las muertes a lo largo del año. Permite detectar si hubo picos inusuales en ciertos meses.
4. **Distribución por Ciclo de Vida (Histograma)**: Agrupa la mortalidad en categorías etarias. Se evidencia claramente que la concentración de decesos ocurre predominantemente en la etapa de 'Vejez' (60 a 84 años) y 'Longevidad'.
5. **Top 5 Ciudades Más Violentas (Barras)**: Filtra los códigos X95 (agresiones con armas de fuego). Revela las zonas críticas que requieren mayor intervención de seguridad ciudadana, típicamente capitales de departamento o municipios con históricos conflictos.
6. **Top 10 Ciudades con Menor Número de Muertes (Circular)**: Refleja los municipios con menor reporte absoluto, frecuentemente municipios con poblaciones muy reducidas.
7. **Muertes por Sexo en Cada Departamento (Barras Apiladas)**: Compara las proporciones de muertes entre hombres y mujeres. Destaca departamentos donde la brecha de mortalidad masculina frente a la femenina es mucho más pronunciada, en parte relacionada con externalidades como violencias.
