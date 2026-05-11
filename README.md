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

Para visualizar correctamente estas imágenes en el repositorio, asegúrate de guardar las capturas de pantalla en la misma carpeta del proyecto con los nombres `dashboard_1.png` y `dashboard_2.png`.

![Dashboard Parte 1](dashboard_1.png)

### 1. Mapa: Distribución Total de Muertes por Departamento

El mapa coroplético evidencia una alta concentración de mortalidad en la región Andina y Pacífica. Departamentos como **Antioquia, Valle del Cauca y Bogotá D.C.** se iluminan en tonos amarillos y verdes claros, indicando el mayor volumen absoluto de muertes (superando los 30k casos). Esto tiene una correlación directa con la densidad demográfica de estas regiones, siendo las zonas más pobladas del país. Las regiones periféricas (Amazonía, Orinoquía) muestran colores oscuros, reflejando su baja población.

### 2. Tabla: Top 10 Principales Causas de Muerte

El análisis clínico demuestra que las enfermedades crónicas no transmisibles lideran la mortalidad en Colombia. El **Infarto Agudo del Miocardio** es, por un amplio margen, la causa principal con **35,323 casos**. Le siguen las **Enfermedades Pulmonares Obstructivas Crónicas (EPOC)** con 15,804 casos. Es alarmante observar que la tercera causa a nivel nacional es externa y violenta: agresiones con armas de fuego (9,273 casos), superando a varios tipos de cáncer (estómago, pulmón, próstata) e incluso a la neumonía y diabetes.

### 3. Gráfico de Líneas: Evolución de Muertes por Mes

La serie de tiempo revela una clara estacionalidad. Se observan **picos de mortalidad en los meses de enero, julio y diciembre** (superando las 21k muertes), lo cual podría estar correlacionado con temporadas vacacionales (mayor accidentabilidad y violencia) o picos epidemiológicos respiratorios a mitad y fin de año. Febrero presenta el valle más pronunciado, en parte por tener menos días.

### 4. Histograma: Distribución por Ciclo de Vida

El gráfico de distribución etaria muestra la curva natural del ciclo biológico. El inmenso pico de mortalidad se ubica en la **Vejez (60 a 84 años)**, sobrepasando las 100,000 muertes, seguido por la Longevidad (85 a 100+ años). Sin embargo, se nota un crecimiento acelerado y anómalo a partir de la etapa de "Juventud (20 a 29 años)" hasta la "Adultez intermedia", un patrón atípico en países desarrollados, explicado principalmente por causas externas (homicidios y accidentes de tránsito) que afectan a la población joven y adulta en edad productiva.

---

![Dashboard Parte 2](dashboard_2.png)

### 5. Gráfico de Barras: Top 5 Ciudades Más Violentas (Armas de Fuego)

Al aislar las causas de muerte violenta (códigos X93, X94, X95), el gráfico de barras expone las ciudades con la situación de seguridad más crítica. **Santiago de Cali** encabeza dramáticamente la lista con **971 homicidios** por arma de fuego en 2019. Le siguen muy por debajo **Bogotá D.C. (601)**, **Medellín (428)**, **Barranquilla (260)** y **San José de Cúcuta (206)**. Es notable que Cali, a pesar de tener mucha menos población que Bogotá, la supera por un margen superior al 60% en este indicador específico.

### 6. Gráfico Circular: Top 10 Ciudades con Menor Número de Muertes

El gráfico pastel muestra municipios como **El Encanto, Alto Baudó, Nuquí, La Tola, Taraira**, entre otros, cada uno representando un 10% del top 10. Al ver el valor absoluto (1 muerte en todo el año), deducimos que son poblaciones o corregimientos departamentales extremadamente remotos, ubicados en regiones selváticas (Amazonas, Chocó, Vaupés), con poblaciones totales ínfimas. Estadísticamente, es el resultado esperado para áreas casi despobladas.

### 7. Barras Apiladas: Comparación de Muertes por Sexo en Cada Departamento

Esta visualización permite comparar la proporción demográfica por género. En absolutamente todos los departamentos con alto volumen de muertes (Bogotá, Antioquia, Valle del Cauca), **la barra de Hombres (color rojo/naranja) es visiblemente superior a la de Mujeres (color azul)**. Esta "sobremortalidad masculina" se explica no solo por factores biológicos, sino también sociales, dado que los hombres en Colombia están mucho más expuestos a las principales causas de muerte externa (homicidios, como se vio en Cali, y accidentes laborales o de tránsito).
