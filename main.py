from nicegui import ui
import plotly.graph_objects as go
from datetime import datetime, timedelta

# Lagring av data (i en ekte app ville dette vært i en database)
data = {
    'history': [95.0, 94.2, 93.5],  # Eksempeldata (cm)
    'dates': [datetime.now() - timedelta(days=14), datetime.now() - timedelta(days=7), datetime.now()],
    'target': 90.0,
    'healthy_min': 91.0,
    'healthy_max': 102.0
}


def calculate_eta():
    if len(data['history']) < 2:
        return "Trenger mer data for å beregne trend..."

    # Beregn gjennomsnittlig endring per uke
    diff = data['history'][-1] - data['history'][0]
    weeks = (data['dates'][-1] - data['dates'][0]).days / 7

    if weeks == 0 or diff >= 0:
        return "Ingen nedgang registrert ennå."

    rate_per_week = diff / weeks
    remaining = data['target'] - data['history'][-1]
    weeks_left = remaining / rate_per_week

    eta_date = datetime.now() + timedelta(weeks=weeks_left)
    return f"Estimert dato for mål: {eta_date.strftime('%d. %B %Y')} ({round(weeks_left, 1)} uker)"


def update_chart():
    chart_container.clear()
    with chart_container:
        fig = go.Figure()

        # Grønn sone (Sunn hoftebredde)
        fig.add_hrect(y0=data['healthy_min'], y1=data['healthy_max'],
                      fillcolor="rgba(0, 255, 0, 0.1)", line_width=0, label=dict(text="Grønn sone"))

        # Trendlinje
        fig.add_trace(go.Scatter(x=data['dates'], y=data['history'], mode='lines+markers', name='Fremgang'))

        # Mållinje
        fig.add_hline(y=data['target'], line_dash="dash", line_color="red", annotation_text="Ditt Mål")

        fig.update_layout(title="Trend for hoftebredde", xaxis_title="Dato", yaxis_title="cm")
        ui.plotly(fig).classes('w-full h-96')


def add_measurement():
    try:
        val = float(new_val.value)
        data['history'].append(val)
        data['dates'].append(datetime.now())
        eta_label.set_text(calculate_eta())
        update_chart()
        ui.notify(f"Lagt til: {val} cm")
    except ValueError:
        ui.notify("Vennligst skriv inn et gyldig tall", type='negative')


# --- UI DESIGN ---
ui.query('body').style('background-color: #f8f9fa')

with ui.card().classes('w-full max-w-2xl mx-auto q-pa-md mt-10'):
    ui.label('Hofte-Tracker 📉').classes('text-h4 mb-4')

    with ui.row().classes('w-full items-center'):
        new_val = ui.number(label='Ny måling (cm)', format='%.1f').classes('flex-grow')
        ui.button('Legg til', on_click=add_measurement).props('elevated')

    eta_label = ui.label(calculate_eta()).classes('text-positive font-bold mt-4')

    chart_container = ui.element('div').classes('w-full mt-6')
    update_chart()

ui.run()