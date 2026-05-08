import dash
from dash import dcc, html, dash_table
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import requests
import os

# Inicializar la aplicación de Dash con un tema oscuro y elegante
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.SLATE], title="Mortalidad en Colombia 2019")
server = app.server

# ==========================================
# 1. Carga y Procesamiento de Datos
# ==========================================

# Descargar y cargar GeoJSON de Colombia
geojson_url = "https://gist.githubusercontent.com/john-guerra/43c7656821069d00dcbc/raw/be6a6e239cd5b5b803c6e7c2ec405b793a9064dd/Colombia.geo.json"
r = requests.get(geojson_url)
colombia_geojson = r.json()

# Cargar datos de Divipola (Nombres de Departamentos y Municipios)
# Se leen solo las columnas relevantes para optimizar memoria
print("Cargando Divipola...")
divipola_path = os.path.join("data", "Divipola_CE_.xlsx")
df_divi = pd.read_excel(divipola_path, usecols=['COD_DEPARTAMENTO', 'DEPARTAMENTO', 'COD_MUNICIPIO', 'MUNICIPIO'])
df_divi['COD_DEPARTAMENTO_STR'] = df_divi['COD_DEPARTAMENTO'].astype(str).str.zfill(2)
df_divi['COD_MUNICIPIO_STR'] = df_divi['COD_DEPARTAMENTO_STR'] + df_divi['COD_MUNICIPIO'].astype(str).str.zfill(3)
# Eliminar duplicados de divipola asegurando que el índice (código) sea único
df_deptos = df_divi[['COD_DEPARTAMENTO_STR', 'DEPARTAMENTO']].drop_duplicates(subset=['COD_DEPARTAMENTO_STR']).set_index('COD_DEPARTAMENTO_STR')
df_mupios = df_divi[['COD_MUNICIPIO_STR', 'MUNICIPIO']].drop_duplicates(subset=['COD_MUNICIPIO_STR']).set_index('COD_MUNICIPIO_STR')

# Cargar datos de Mortalidad (Anexo 1)
print("Cargando Anexo 1 (Mortalidad)...")
anexo1_path = os.path.join("data", "Anexo1.NoFetal2019_CE_15-03-23.xlsx")
# Usamos cols especificas para ahorrar memoria
cols_to_use = ['COD_DEPARTAMENTO', 'COD_MUNICIPIO', 'MES', 'SEXO', 'GRUPO_EDAD1', 'COD_MUERTE']
df = pd.read_excel(anexo1_path, usecols=cols_to_use)

# Cargar Anexo 2 (Causas de muerte)
print("Cargando Anexo 2 (Causas)...")
anexo2_path = os.path.join("data", "Anexo2.CodigosDeMuerte_CE_15-03-23.xlsx")
# Saltamos las primeras 7 filas porque allí empiezan los encabezados
df_causas = pd.read_excel(anexo2_path, skiprows=7)
# Nos quedamos con los códigos de 3 caracteres y su descripción (columnas índice 2 y 3)
df_causas_3 = df_causas.iloc[:, [2, 3]].dropna()
df_causas_3.columns = ['COD_3', 'DESCRIPCION']
df_causas_3['COD_3'] = df_causas_3['COD_3'].astype(str).str.strip()
df_causas_3 = df_causas_3.drop_duplicates(subset=['COD_3']).set_index('COD_3')

# Transformaciones en el dataframe principal
print("Procesando datos...")
# Formato de códigos geográficos
df['COD_DEPARTAMENTO_STR'] = df['COD_DEPARTAMENTO'].astype(str).str.zfill(2)
df['COD_MUNICIPIO_STR'] = df['COD_DEPARTAMENTO_STR'] + df['COD_MUNICIPIO'].astype(str).str.zfill(3)

# Mapear nombres geográficos
df['DEPARTAMENTO'] = df['COD_DEPARTAMENTO_STR'].map(df_deptos['DEPARTAMENTO']).fillna('DESCONOCIDO')
df['MUNICIPIO'] = df['COD_MUNICIPIO_STR'].map(df_mupios['MUNICIPIO']).fillna('DESCONOCIDO')

# Extraer el código de causa de muerte de 3 caracteres (ej: X950 -> X95)
df['COD_MUERTE'] = df['COD_MUERTE'].astype(str)
df['COD_MUERTE_3'] = df['COD_MUERTE'].str[:3]

# Diccionario para GRUPO_EDAD1
def map_grupo_edad(cod):
    try:
        cod = int(cod)
        if 0 <= cod <= 4: return "Mortalidad neonatal (Menor de 1 mes)"
        elif 5 <= cod <= 6: return "Mortalidad infantil (1 a 11 meses)"
        elif 7 <= cod <= 8: return "Primera infancia (1 a 4 años)"
        elif 9 <= cod <= 10: return "Niñez (5 a 14 años)"
        elif cod == 11: return "Adolescencia (15 a 19 años)"
        elif 12 <= cod <= 13: return "Juventud (20 a 29 años)"
        elif 14 <= cod <= 16: return "Adultez temprana (30 a 44 años)"
        elif 17 <= cod <= 19: return "Adultez intermedia (45 a 59 años)"
        elif 20 <= cod <= 24: return "Vejez (60 a 84 años)"
        elif 25 <= cod <= 28: return "Longevidad (85 a 100+ años)"
        elif cod == 29: return "Edad desconocida (Sin información)"
        else: return "Desconocido"
    except:
        return "Desconocido"

df['CATEGORIA_EDAD'] = df['GRUPO_EDAD1'].apply(map_grupo_edad)

# Diccionario de meses
meses = {1:'Enero', 2:'Febrero', 3:'Marzo', 4:'Abril', 5:'Mayo', 6:'Junio', 
         7:'Julio', 8:'Agosto', 9:'Septiembre', 10:'Octubre', 11:'Noviembre', 12:'Diciembre'}
df['NOMBRE_MES'] = df['MES'].map(meses)

# ==========================================
# 2. Generación de Gráficos (Plotly)
# ==========================================
print("Generando gráficos...")

# Colores premium
PLOT_BG = "rgba(0,0,0,0)"
PAPER_BG = "rgba(0,0,0,0)"
FONT_COLOR = "#E2E2E2"

def update_layout_premium(fig):
    fig.update_layout(
        plot_bgcolor=PLOT_BG,
        paper_bgcolor=PAPER_BG,
        font_color=FONT_COLOR,
        margin=dict(l=20, r=20, t=40, b=20),
        xaxis=dict(showgrid=False, zeroline=False),
        yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.1)', zeroline=False),
        hovermode="closest"
    )
    return fig

# 1. Mapa: Distribución total de muertes por departamento
df_mapa = df.groupby(['COD_DEPARTAMENTO_STR', 'DEPARTAMENTO']).size().reset_index(name='Total')
# Ajustar ID para el mapa
for feature in colombia_geojson['features']:
    feature['id'] = feature['properties']['DPTO']

fig_mapa = px.choropleth_mapbox(
    df_mapa, geojson=colombia_geojson, locations='COD_DEPARTAMENTO_STR', color='Total',
    color_continuous_scale="Viridis", mapbox_style="carto-darkmatter",
    zoom=4, center={"lat": 4.5709, "lon": -74.2973},
    hover_name='DEPARTAMENTO', labels={'Total': 'Muertes Totales'}
)
fig_mapa = update_layout_premium(fig_mapa)
fig_mapa.update_layout(margin={"r":0,"t":0,"l":0,"b":0})

# 2. Gráfico de líneas: Total de muertes por mes
df_mes = df.groupby('MES').size().reset_index(name='Total')
df_mes['Mes_Nombre'] = df_mes['MES'].map(meses)
fig_lineas = px.line(df_mes, x='Mes_Nombre', y='Total', markers=True, color_discrete_sequence=['#00d2ff'])
fig_lineas = update_layout_premium(fig_lineas)
fig_lineas.update_layout(xaxis_title="Mes", yaxis_title="Total de Muertes")

# 3. Gráfico de barras: Top 5 ciudades más violentas (Homicidios Armas Fuego)
# Incluimos X93, X94, X95 (Todas las agresiones con arma de fuego y no especificadas)
df_violencia = df[df['COD_MUERTE'].str.startswith(('X93', 'X94', 'X95'), na=False)]
df_ciudades_violentas = df_violencia.groupby('MUNICIPIO').size().reset_index(name='Casos').sort_values('Casos', ascending=False).head(5)
fig_barras_violencia = px.bar(
    df_ciudades_violentas, x='MUNICIPIO', y='Casos', color='Casos', 
    color_continuous_scale='Reds', text='Casos'
)
fig_barras_violencia = update_layout_premium(fig_barras_violencia)
fig_barras_violencia.update_traces(textposition='outside')

# 4. Gráfico circular: Top 10 ciudades con menor índice de mortalidad (menor absoluto)
# Filtramos primero donde el municipio no sea DESCONOCIDO
df_valid_mupio = df[df['MUNICIPIO'] != 'DESCONOCIDO']
df_menor_mort = df_valid_mupio.groupby('MUNICIPIO').size().reset_index(name='Total').sort_values('Total', ascending=True).head(10)
fig_pie_menor = px.pie(
    df_menor_mort, values='Total', names='MUNICIPIO', hole=0.4, 
    color_discrete_sequence=px.colors.sequential.Teal
)
fig_pie_menor = update_layout_premium(fig_pie_menor)
fig_pie_menor.update_traces(textinfo='label+value')

# 5. Tabla: Top 10 causas de muerte
df_causas_top = df.groupby('COD_MUERTE_3').size().reset_index(name='Total Casos').sort_values('Total Casos', ascending=False).head(10)
df_causas_top['Nombre'] = df_causas_top['COD_MUERTE_3'].map(df_causas_3['DESCRIPCION']).fillna('Descripción no disponible')
df_causas_top = df_causas_top[['COD_MUERTE_3', 'Nombre', 'Total Casos']]
df_causas_top.rename(columns={'COD_MUERTE_3': 'Código CIE-10'}, inplace=True)

# 6. Gráfico de barras apiladas: Total de muertes por sexo en cada departamento
df_sexo_depto = df.groupby(['DEPARTAMENTO', 'SEXO']).size().reset_index(name='Total')
# Reemplazar codigos de sexo si son numericos (1=Hombre, 2=Mujer, etc. según DANE)
sexo_map = {1: 'Hombre', 2: 'Mujer', 3: 'Indeterminado'}
df_sexo_depto['SEXO_LBL'] = df_sexo_depto['SEXO'].map(sexo_map).fillna(df_sexo_depto['SEXO'].astype(str))
fig_barras_sexo = px.bar(
    df_sexo_depto, x='DEPARTAMENTO', y='Total', color='SEXO_LBL', 
    barmode='stack', color_discrete_sequence=['#ff4b4b', '#4b98ff', '#aaaaaa']
)
fig_barras_sexo = update_layout_premium(fig_barras_sexo)
fig_barras_sexo.update_layout(xaxis={'categoryorder':'total descending'}, xaxis_tickangle=-45)

# 7. Histograma: Distribución de muertes por categoría de edad
# Ordenar las categorías lógicamente
orden_edades = [
    "Mortalidad neonatal (Menor de 1 mes)", "Mortalidad infantil (1 a 11 meses)", "Primera infancia (1 a 4 años)",
    "Niñez (5 a 14 años)", "Adolescencia (15 a 19 años)", "Juventud (20 a 29 años)", "Adultez temprana (30 a 44 años)",
    "Adultez intermedia (45 a 59 años)", "Vejez (60 a 84 años)", "Longevidad (85 a 100+ años)", "Edad desconocida (Sin información)", "Desconocido"
]
fig_hist_edad = px.histogram(
    df, x='CATEGORIA_EDAD', category_orders={"CATEGORIA_EDAD": orden_edades},
    color_discrete_sequence=['#bc5090']
)
fig_hist_edad = update_layout_premium(fig_hist_edad)
fig_hist_edad.update_layout(xaxis_title="Ciclo de Vida", yaxis_title="Número de Muertes", xaxis_tickangle=-45)


# ==========================================
# 3. Diseño del Layout de la App
# ==========================================

navbar = dbc.NavbarSimple(
    brand="Análisis de Mortalidad en Colombia (2019)",
    brand_style={"fontSize": "24px", "fontWeight": "bold"},
    color="primary",
    dark=True,
    fluid=True,
)

app.layout = dbc.Container([
    navbar,
    html.Br(),
    html.P("Exploración visual interactiva de los patrones demográficos y regionales de mortalidad en el país, transformando datos complejos en insights claros.", className="text-muted text-center fs-5 mb-5"),
    
    # Fila 1: Mapa y Top Causas
    dbc.Row([
        dbc.Col(dbc.Card([
            dbc.CardHeader("Distribución Total de Muertes por Departamento", className="fw-bold"),
            dbc.CardBody(dcc.Graph(figure=fig_mapa, config={'displayModeBar': False}))
        ], className="shadow mb-4"), md=7),
        
        dbc.Col(dbc.Card([
            dbc.CardHeader("Top 10 Principales Causas de Muerte", className="fw-bold"),
            dbc.CardBody(
                dash_table.DataTable(
                    data=df_causas_top.to_dict('records'),
                    columns=[{'name': i, 'id': i} for i in df_causas_top.columns],
                    style_header={'backgroundColor': '#2c3e50', 'color': 'white', 'fontWeight': 'bold'},
                    style_cell={'backgroundColor': '#34495e', 'color': 'white', 'textAlign': 'left', 'padding': '10px'},
                    style_table={'overflowX': 'auto'}
                )
            )
        ], className="shadow mb-4"), md=5)
    ]),

    # Fila 2: Línea de Tiempo y Edades
    dbc.Row([
        dbc.Col(dbc.Card([
            dbc.CardHeader("Evolución de Muertes por Mes", className="fw-bold"),
            dbc.CardBody(dcc.Graph(figure=fig_lineas))
        ], className="shadow mb-4"), md=6),
        
        dbc.Col(dbc.Card([
            dbc.CardHeader("Distribución por Ciclo de Vida (Grupo de Edad)", className="fw-bold"),
            dbc.CardBody(dcc.Graph(figure=fig_hist_edad))
        ], className="shadow mb-4"), md=6)
    ]),

    # Fila 3: Violencia y Ciudades con menor índice
    dbc.Row([
        dbc.Col(dbc.Card([
            dbc.CardHeader("Top 5 Ciudades Más Violentas (Homicidios Armas Fuego)", className="fw-bold"),
            dbc.CardBody(dcc.Graph(figure=fig_barras_violencia))
        ], className="shadow mb-4"), md=6),
        
        dbc.Col(dbc.Card([
            dbc.CardHeader("Top 10 Ciudades con Menor Número de Muertes", className="fw-bold"),
            dbc.CardBody(dcc.Graph(figure=fig_pie_menor))
        ], className="shadow mb-4"), md=6)
    ]),

    # Fila 4: Sexo por departamento
    dbc.Row([
        dbc.Col(dbc.Card([
            dbc.CardHeader("Comparación de Muertes por Sexo en Cada Departamento", className="fw-bold"),
            dbc.CardBody(dcc.Graph(figure=fig_barras_sexo))
        ], className="shadow mb-4"), md=12)
    ]),

    html.Footer(
        html.P("Desarrollado para Análisis de Datos - 2019 DANE", className="text-center text-muted mt-4 mb-4"),
    )

], fluid=True, className="bg-dark p-4")

if __name__ == '__main__':
    print("Iniciando servidor local...")
    app.run_server(debug=True, port=8050)
