import dash
from dash import dcc, html, Input, Output
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ==========================================
# 1. CONFIGURACIÓN DEL SERVIDOR Y DATOS
# ==========================================
external_stylesheets = [
    dbc.themes.DARKLY,
    "https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap"
]

app = dash.Dash(__name__, external_stylesheets=external_stylesheets)
server = app.server

def load_data():
    url = "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv"
    df = pd.read_csv(url)
    df['TotalCharges'] = pd.to_numeric(df['TotalCharges'], errors='coerce')
    df.dropna(inplace=True)
    df['Churn_Num'] = df['Churn'].apply(lambda x: 1 if x == 'Yes' else 0)
    
    # TRADUCCIÓN TÉCNICA DEL DATASET AL ESPAÑOL
    dict_contrato = {"Month-to-month": "Mes a Mes", "One year": "Anual", "Two year": "Bianual"}
    dict_internet = {"Fiber optic": "Fibra Óptica", "DSL": "DSL", "No": "Sin Internet"}
    dict_pago = {
        "Electronic check": "Cheque Electrónico", 
        "Mailed check": "Cheque por Correo",
        "Bank transfer (automatic)": "Transferencia Bancaria",
        "Credit card (automatic)": "Tarjeta de Crédito"
    }
    dict_churn = {"Yes": "Cancelado", "No": "Retenido"}
    dict_sino = {"Yes": "Sí", "No": "No", "No internet service": "Sin Servicio"}
    
    df['Contract'] = df['Contract'].map(dict_contrato)
    df['InternetService'] = df['InternetService'].map(dict_internet)
    df['PaymentMethod'] = df['PaymentMethod'].map(dict_pago)
    df['Churn_Esp'] = df['Churn'].map(dict_churn)
    
    # Nuevas variables demográficas y de servicio
    df['SeniorCitizen_Esp'] = df['SeniorCitizen'].map({0: "No Jubilado", 1: "Jubilado"})
    df['TechSupport_Esp'] = df['TechSupport'].map(dict_sino)
    
    return df

df = load_data()

# Paleta de colores UI/UX Premium
COLORS = {
    "background_main": "#0B0F19",
    "background_card": "#151E2D",
    "border": "#2A3441",
    "text_primary": "#F3F4F6",
    "text_muted": "#9CA3AF",
    "accent_teal": "#10B981",
    "accent_rose": "#F43F5E",
    "accent_blue": "#3B82F6",
    "accent_purple": "#8B5CF6"
}

# Estilos CSS Estructurados
STYLE_SIDEBAR = {
    "position": "fixed",
    "top": 0, "left": 0, "bottom": 0,
    "width": "22rem",
    "padding": "2rem 1.5rem",
    "backgroundColor": COLORS["background_card"],
    "borderRight": f"1px solid {COLORS['border']}",
    "fontFamily": "'Inter', sans-serif",
    "zIndex": 100,
    "overflowY": "auto"
}

STYLE_CONTENT = {
    "marginLeft": "22rem",
    "padding": "2rem 3rem",
    "backgroundColor": COLORS["background_main"],
    "minHeight": "100vh",
    "fontFamily": "'Inter', sans-serif"
}

STYLE_CARD = {
    "backgroundColor": COLORS["background_card"],
    "border": f"1px solid {COLORS['border']}",
    "borderRadius": "12px",
    "padding": "1.5rem",
    "boxShadow": "0 4px 6px -1px rgba(0, 0, 0, 0.1)",
    "height": "100%"
}

# ==========================================
# 2. ARQUITECTURA DE INTERFAZ (FRONTEND)
# ==========================================

sidebar = html.Div(
    [
        html.H2("Telco Analytics", style={"color": COLORS["text_primary"], "fontWeight": "700", "fontSize": "24px"}),
        html.P("Inteligencia de Retención", style={"color": COLORS["accent_teal"], "fontSize": "14px", "fontWeight": "500", "letterSpacing": "1px", "textTransform": "uppercase"}),
        html.Hr(style={"borderColor": COLORS["border"], "marginTop": "20px", "marginBottom": "20px"}),
        
        html.Div([
            html.Label("Estructura de Contrato", style={"color": COLORS["text_muted"], "fontSize": "12px", "fontWeight": "600", "marginBottom": "8px"}),
            dcc.Dropdown(
                id="contract-filter",
                options=[{"label": i, "value": i} for i in df["Contract"].unique()],
                value=df["Contract"].unique().tolist(),
                multi=True,
                style={"backgroundColor": COLORS["background_main"], "color": "#000", "borderRadius": "8px"}
            ),
        ], style={"marginBottom": "24px"}),
        
        html.Div([
            html.Label("Infraestructura Web", style={"color": COLORS["text_muted"], "fontSize": "12px", "fontWeight": "600", "marginBottom": "8px"}),
            dcc.Dropdown(
                id="internet-filter",
                options=[{"label": i, "value": i} for i in df["InternetService"].unique()],
                value=df["InternetService"].unique().tolist(),
                multi=True,
                style={"backgroundColor": COLORS["background_main"], "color": "#000", "borderRadius": "8px"}
            ),
        ]),
        
        html.Div(
            [
                html.Hr(style={"borderColor": COLORS["border"]}),
                html.P("Universidad de Cundinamarca", style={"color": COLORS["text_primary"], "fontWeight": "600", "fontSize": "14px", "marginBottom": "4px"}),
                html.P("Proyecto de Business Analytics", style={"color": COLORS["text_muted"], "fontSize": "12px"}),
            ],
            style={"position": "absolute", "bottom": "2rem", "left": "1.5rem", "right": "1.5rem"}
        )
    ],
    style=STYLE_SIDEBAR,
)

content = html.Div(
    [
        html.H3("Cuadro de Mando Estratégico Integral", style={"color": COLORS["text_primary"], "fontWeight": "700", "marginBottom": "24px"}),
        
        # SECCIÓN METODOLÓGICA (Alineada en 3 Columnas)
        dbc.Row(
            [
                dbc.Col(html.Div([
                    html.H5("1. Planteamiento de la Problemática", style={"color": COLORS["accent_blue"], "fontWeight": "600", "fontSize": "16px", "marginBottom": "12px"}),
                    html.P("La adquisición de nuevos clientes genera una alta presión financiera debido al incremento constante del Costo de Adquisición (CAC). Paralelamente, la organización enfrenta una tasa de cancelación ('Churn') que erosiona el Ingreso Recurrente (MRR). El problema central es la falta de visibilidad para anticipar qué perfiles comerciales o demográficos presentan mayor riesgo, volviendo las campañas reactivas.", style={"fontSize": "13px", "lineHeight": "1.6", "color": COLORS["text_muted"], "textAlign": "justify", "margin": "0"})
                ], style=STYLE_CARD), md=4),
                
                dbc.Col(html.Div([
                    html.H5("2. Objetivos del Proyecto", style={"color": COLORS["accent_purple"], "fontWeight": "600", "fontSize": "16px", "marginBottom": "12px"}),
                    html.Ul([
                        html.Li("Desarrollar una plataforma que identifique patrones previos al abandono.", style={"fontSize": "13px", "lineHeight": "1.5", "color": COLORS["text_muted"], "textAlign": "justify", "marginBottom": "6px"}),
                        html.Li("Aislar el impacto financiero en capital en riesgo mensual (MRR).", style={"fontSize": "13px", "lineHeight": "1.5", "color": COLORS["text_muted"], "textAlign": "justify", "marginBottom": "6px"}),
                        html.Li("Evaluar la ventana temporal crítica de deserción de usuarios.", style={"fontSize": "13px", "lineHeight": "1.5", "color": COLORS["text_muted"], "textAlign": "justify"})
                    ], style={"paddingLeft": "1rem", "margin": "0"})
                ], style=STYLE_CARD), md=4),
                
                dbc.Col(html.Div([
                    html.H5("3. Glosario Técnico", style={"color": COLORS["accent_teal"], "fontWeight": "600", "fontSize": "16px", "marginBottom": "12px"}),
                    html.P([html.Strong("Tasa de Churn: ", style={"color": COLORS["text_primary"]}), "Porcentaje de clientes que suspenden su suscripción en un periodo de tiempo."], style={"fontSize": "13px", "color": COLORS["text_muted"], "textAlign": "justify", "marginBottom": "8px"}),
                    html.P([html.Strong("MRR: ", style={"color": COLORS["text_primary"]}), "Ingreso Recurrente Mensual, el flujo financiero que los clientes activos aportan mes a mes."], style={"fontSize": "13px", "color": COLORS["text_muted"], "textAlign": "justify", "marginBottom": "8px"}),
                    html.P([html.Strong("Antigüedad: ", style={"color": COLORS["text_primary"]}), "Meses continuos que un usuario ha permanecido con la empresa."], style={"fontSize": "13px", "color": COLORS["text_muted"], "textAlign": "justify", "margin": "0"})
                ], style=STYLE_CARD), md=4),
            ],
            style={"marginBottom": "24px"}
        ),
        
        # Tarjetas de KPIs
        dbc.Row(
            [
                dbc.Col(html.Div([
                    html.P("Volumen de Clientes Analizados", style={"color": COLORS["text_muted"], "fontSize": "14px", "fontWeight": "500", "marginBottom": "8px"}),
                    html.H2(id="kpi-total", style={"color": COLORS["text_primary"], "fontWeight": "700", "margin": "0"})
                ], style=STYLE_CARD), md=4),
                
                dbc.Col(html.Div([
                    html.P("Tasa de Cancelación Global", style={"color": COLORS["text_muted"], "fontSize": "14px", "fontWeight": "500", "marginBottom": "8px"}),
                    html.H2(id="kpi-churn", style={"color": COLORS["accent_rose"], "fontWeight": "700", "margin": "0"})
                ], style=STYLE_CARD), md=4),
                
                dbc.Col(html.Div([
                    html.P("Ingreso Mensual en Riesgo (MRR)", style={"color": COLORS["text_muted"], "fontSize": "14px", "fontWeight": "500", "marginBottom": "8px"}),
                    html.H2(id="kpi-mrr", style={"color": COLORS["accent_teal"], "fontWeight": "700", "margin": "0"})
                ], style=STYLE_CARD), md=4),
            ],
            style={"marginBottom": "24px"}
        ),
        
        # Fila de Gráficos 1: Contrato y Pagos
        dbc.Row(
            [
                dbc.Col(html.Div([
                    html.H5("Vulnerabilidad por Estructura de Contrato", style={"color": COLORS["text_primary"], "fontSize": "16px", "fontWeight": "500", "marginBottom": "5px"}),
                    html.P("Distribución de clientes retenidos frente a cancelados.", style={"color": COLORS["text_muted"], "fontSize": "12px", "marginBottom": "0"}),
                    dcc.Graph(id="bar-chart", config={'displayModeBar': False}, style={"height": "320px"})
                ], style=STYLE_CARD), md=7),
                
                dbc.Col(html.Div([
                    html.H5("Fricción por Canal de Pago", style={"color": COLORS["text_primary"], "fontSize": "16px", "fontWeight": "500", "marginBottom": "5px"}),
                    html.P("Proporción de fuga según el medio de cobro.", style={"color": COLORS["text_muted"], "fontSize": "12px", "marginBottom": "0"}),
                    dcc.Graph(id="donut-chart", config={'displayModeBar': False}, style={"height": "320px"})
                ], style=STYLE_CARD), md=5),
            ],
            style={"marginBottom": "24px"}
        ),

        # Fila de Gráficos 2: Demografía y Valor Agregado (NUEVOS GRÁFICOS)
        dbc.Row(
            [
                dbc.Col(html.Div([
                    html.H5("Impacto Demográfico (Jubilados)", style={"color": COLORS["text_primary"], "fontSize": "16px", "fontWeight": "500", "marginBottom": "5px"}),
                    html.P("Comportamiento de cancelación por grupo de edad.", style={"color": COLORS["text_muted"], "fontSize": "12px", "marginBottom": "0"}),
                    dcc.Graph(id="demo-chart", config={'displayModeBar': False}, style={"height": "300px"})
                ], style=STYLE_CARD), md=5),
                
                dbc.Col(html.Div([
                    html.H5("Retención mediante Soporte Técnico", style={"color": COLORS["text_primary"], "fontSize": "16px", "fontWeight": "500", "marginBottom": "5px"}),
                    html.P("Cómo la adquisición de soporte técnico reduce significativamente la fuga.", style={"color": COLORS["text_muted"], "fontSize": "12px", "marginBottom": "0"}),
                    dcc.Graph(id="tech-chart", config={'displayModeBar': False}, style={"height": "300px"})
                ], style=STYLE_CARD), md=7),
            ],
            style={"marginBottom": "24px"}
        ),
        
        # Fila de Gráficos 3: Supervivencia y Promedios
        dbc.Row(
            [
                dbc.Col(html.Div([
                    html.H5("Análisis de Supervivencia Temporal", style={"color": COLORS["text_primary"], "fontSize": "16px", "fontWeight": "500", "marginBottom": "5px"}),
                    html.P("Volumen de bajas según los meses de permanencia.", style={"color": COLORS["text_muted"], "fontSize": "12px", "marginBottom": "0"}),
                    dcc.Graph(id="area-chart", config={'displayModeBar': False}, style={"height": "320px"})
                ], style=STYLE_CARD), md=7),
                
                dbc.Col(html.Div([
                    html.H5("Promedio de Facturación Mensual", style={"color": COLORS["text_primary"], "fontSize": "16px", "fontWeight": "500", "marginBottom": "5px"}),
                    html.P("Comparativa clara del gasto promedio.", style={"color": COLORS["text_muted"], "fontSize": "12px", "marginBottom": "0"}),
                    dcc.Graph(id="avg-chart", config={'displayModeBar': False}, style={"height": "320px"})
                ], style=STYLE_CARD), md=5),
            ],
            style={"marginBottom": "24px"}
        ),

        # Fila de Gráficos 4: Matriz
        dbc.Row(
            [
                dbc.Col(html.Div([
                    html.H5("Matriz de Densidad Financiera: Antigüedad vs Valor Mensual", style={"color": COLORS["text_primary"], "fontSize": "16px", "fontWeight": "500", "marginBottom": "5px"}),
                    html.P("Zonas de mayor concentración para enfocar las estrategias de lealtad.", style={"color": COLORS["text_muted"], "fontSize": "12px", "marginBottom": "0"}),
                    dcc.Graph(id="scatter-chart", config={'displayModeBar': False}, style={"height": "400px"})
                ], style=STYLE_CARD), md=12)
            ]
        )
    ],
    style=STYLE_CONTENT,
)

app.layout = html.Div([sidebar, content])

# ==========================================
# 3. LÓGICA DE BACKEND (CALLBACKS)
# ==========================================
@app.callback(
    [
        Output("kpi-total", "children"), Output("kpi-churn", "children"), Output("kpi-mrr", "children"),
        Output("bar-chart", "figure"), Output("donut-chart", "figure"), Output("demo-chart", "figure"), 
        Output("tech-chart", "figure"), Output("area-chart", "figure"), Output("avg-chart", "figure"), 
        Output("scatter-chart", "figure")
    ],
    [Input("contract-filter", "value"), Input("internet-filter", "value")]
)
def update_dashboard(contracts, internet):
    dff = df[df["Contract"].isin(contracts) & df["InternetService"].isin(internet)]
    
    if dff.empty:
        return "0", "0%", "$0", {}, {}, {}, {}, {}, {}, {}
    
    # KPIs
    total_users = len(dff)
    churn_rate = dff["Churn_Num"].mean() * 100
    mrr_risk = dff[dff["Churn"] == "Yes"]["MonthlyCharges"].sum()
    kpi1 = f"{total_users:,}"
    kpi2 = f"{churn_rate:.1f}%"
    kpi3 = f"${mrr_risk:,.0f}"
    
    # Diseño base
    layout_base = dict(
        plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color=COLORS["text_muted"], family="Inter"),
        margin=dict(t=20, b=30, l=40, r=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    color_map = {"Cancelado": COLORS["accent_rose"], "Retenido": COLORS["accent_teal"]}

    # 1. Gráfico de Barras (Contrato)
    churn_counts = dff.groupby(['Contract', 'Churn_Esp']).size().reset_index(name='Cantidad')
    fig_bar = px.bar(churn_counts, x="Contract", y="Cantidad", color="Churn_Esp", barmode="group", color_discrete_map=color_map, labels={"Churn_Esp": "Estado:"})
    fig_bar.update_layout(**layout_base, xaxis_title="", yaxis_title="Usuarios")
    fig_bar.update_yaxes(showgrid=True, gridcolor=COLORS["border"])
    
    # 2. Donut (Método de Pago)
    churn_only = dff[dff['Churn_Esp'] == 'Cancelado']
    fig_donut = px.pie(churn_only, names="PaymentMethod", hole=0.6, color_discrete_sequence=[COLORS["accent_rose"], "#fb7185", "#fecdd3", "#be123c"])
    fig_donut.update_layout(
        plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font=dict(color=COLORS["text_muted"], family="Inter"),
        margin=dict(t=10, b=100, l=10, r=10),
        legend=dict(orientation="h", yanchor="top", y=-0.1, xanchor="center", x=0.5, title=dict(text="Método de Pago:", side="top"))
    )

    # 3. Gráfico Demográfico (Jubilados)
    demo_counts = dff.groupby(['SeniorCitizen_Esp', 'Churn_Esp']).size().reset_index(name='Cantidad')
    fig_demo = px.bar(demo_counts, x="SeniorCitizen_Esp", y="Cantidad", color="Churn_Esp", barmode="stack", color_discrete_map=color_map, labels={"Churn_Esp": "Estado:"})
    fig_demo.update_layout(**layout_base, xaxis_title="", yaxis_title="Usuarios")
    fig_demo.update_yaxes(showgrid=True, gridcolor=COLORS["border"])

    # 4. Gráfico Soporte Técnico
    tech_counts = dff.groupby(['TechSupport_Esp', 'Churn_Esp']).size().reset_index(name='Cantidad')
    fig_tech = px.bar(tech_counts, x="Cantidad", y="TechSupport_Esp", color="Churn_Esp", orientation='h', barmode="group", color_discrete_map=color_map, labels={"Churn_Esp": "Estado:"})
    fig_tech.update_layout(**layout_base, xaxis_title="Usuarios", yaxis_title="Tiene Soporte Técnico")
    fig_tech.update_xaxes(showgrid=True, gridcolor=COLORS["border"])

    # 5. Histograma de Supervivencia
    fig_area = px.histogram(dff, x="tenure", color="Churn_Esp", nbins=40, opacity=0.7, color_discrete_map=color_map, labels={"Churn_Esp": "Estado:"})
    fig_area.update_layout(**layout_base, barmode="overlay", xaxis_title="Meses de Antigüedad", yaxis_title="Usuarios")
    fig_area.update_xaxes(showgrid=False)
    fig_area.update_yaxes(showgrid=True, gridcolor=COLORS["border"])
    
    # 6. Gráfico de Promedios
    avg_charges = dff.groupby("Churn_Esp")["MonthlyCharges"].mean().reset_index()
    fig_avg = px.bar(avg_charges, x="Churn_Esp", y="MonthlyCharges", color="Churn_Esp", color_discrete_map=color_map)
    fig_avg.update_traces(hovertemplate="<b>Estado:</b> %{x}<br><b>Gasto Promedio:</b> $%{y:.2f}<extra></extra>")
    fig_avg.update_layout(**layout_base, xaxis_title="", yaxis_title="Cargo Promedio ($)", showlegend=False)
    fig_avg.update_yaxes(showgrid=True, gridcolor=COLORS["border"])

    # 7. Scatter Plot (Matriz)
    fig_scatter = px.scatter(dff, x="tenure", y="MonthlyCharges", color="Churn_Esp", opacity=0.6, color_discrete_map=color_map, labels={"Churn_Esp": "Estado:"})
    fig_scatter.update_layout(**layout_base, xaxis_title="Meses de Antigüedad", yaxis_title="Cargo Mensual ($)")
    fig_scatter.update_xaxes(showgrid=False)
    fig_scatter.update_yaxes(showgrid=True, gridcolor=COLORS["border"])
    
    return kpi1, kpi2, kpi3, fig_bar, fig_donut, fig_demo, fig_tech, fig_area, fig_avg, fig_scatter

if __name__ == "__main__":
    app.run(debug=True)