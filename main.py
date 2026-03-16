from nicegui import ui
import plotly.graph_objects as go
from datetime import datetime, timedelta

history = []


def calculate_stats(height, target):
    if len(history) < 2:
        return "Legg til minst to målinger for trend."

    sorted_data = sorted(history, key=lambda x: x['date'])
    first, last = sorted_data[0], sorted_data[-1]

    days_passed = (last['date'] - first['date']).days
    if days_passed <= 0: return "Registrer målinger over flere dager."

    diff = last['value'] - first['value']
    cm_per_day = diff / days_passed

    if cm_per_day >= 0:
        return "Trend: Ingen nedgang registrert ennå."

    remaining_cm = last['value'] - target
    days_left = abs(remaining_cm / cm_per_day)
    eta_date = datetime.now() + timedelta(days=days_left)

    return f"Estimert dato for mål: {eta_date.strftime('%d. %B %Y')} ({int(days_left)} dager)"


def update_ui():
    chart_container.clear()
    h = height_input.value
    t = target_input.value
    gender = gender_input.value

    if not history or h <= 0:
        return

    sorted_history = sorted(history, key=lambda x: x['date'])
    first_val = sorted_history[0]['value']
    last_val = sorted_history[-1]['value']
    whtr = last_val / h
    total_diff = last_val - first_val

    if gender == 'Kvinne':
        g_yellow = 80
        g_orange = 88
    else:
        g_yellow = 94
        g_orange = 102

    if whtr <= 0.5:
        status_color, sone_navn = "text-green-600", "Sunn sone"
    elif whtr <= 0.6:
        status_color, sone_navn = "text-orange-600", "Overvekt (Økt risiko)"
    else:
        status_color, sone_navn = "text-red-600", "Fedme (Høy risiko)"

    status_text = f"WHtR: {whtr:.2f} - {sone_navn} (Mål: <{(h * 0.5):.1f} cm). Total endring: {total_diff:.1f} cm"

    with chart_container:
        fig = go.Figure()

        healthy_limit = h * 0.5

        fig.add_hrect(
            y0=0, y1=healthy_limit,
            fillcolor="rgba(0,255,0,0.12)",
            line_width=0,
            annotation_text="Sunn sone",
            annotation_position="inside left"
        )

        fig.add_hrect(
            y0=healthy_limit, y1=g_yellow,
            fillcolor="rgba(255,215,0,0.15)",
            line_width=0,
            annotation_text="Økt risiko",
            annotation_position="inside left"
        )

        fig.add_hrect(
            y0=g_yellow, y1=g_orange,
            fillcolor="rgba(255,69,0,0.15)",
            line_width=0,
            annotation_text="Høy risiko",
            annotation_position="inside right"
        )

        fig.add_hrect(
            y0=g_orange, y1=max(last_val + 5, g_orange + 5),
            fillcolor="rgba(255,0,0,0.08)",
            line_width=0,
            annotation_text="Fedme (Høy risiko)",
            annotation_position="top right"
        )

        fig.add_hline(y=t, line_dash="dash", line_color="red",
                      annotation_text=f"Ditt Mål ({t}cm)", annotation_font_color="red")

        dates = [d['date'] for d in sorted_history]
        values = [d['value'] for d in sorted_history]
        fig.add_trace(go.Scatter(x=dates, y=values, mode='lines+markers',
                                 name='Midjemål', line=dict(color='blue', width=3)))

        fig.update_layout(margin=dict(l=10, r=10, t=30, b=10), height=450,
                          xaxis_title="Dato", yaxis_title="cm",
                          showlegend=False)

        ui.plotly(fig).classes('w-full')

    status_label.set_text(status_text)
    status_label.classes(replace=status_color)
    eta_label.set_text(calculate_stats(h, t))


def add_entry():
    try:
        d = datetime.strptime(date_input.value, '%Y-%m-%d')
        v = float(val_input.value)
        if v <= 0 or v > 250:
            ui.notify("Vennligst oppgi et realistisk midjemål", color='negative')
            return

        history.append({'date': d, 'value': v})
        ui.notify(f"Lagret: {v} cm", color='positive')
        update_ui()
    except Exception as e:
        ui.notify(f"Feil: {str(e)}", color='negative')


# --- UI ---
with ui.column().classes('w-full max-w-3xl mx-auto q-pa-md gap-4'):
    ui.label('The waist-to-height ratio Tracker').classes('text-h3 text-blue-900')

    with ui.card().classes('w-full'):
        ui.label('Din Profil').classes('text-bold')
        with ui.row().classes('items-center gap-4'):
            gender_input = ui.radio(['Kvinne', 'Mann'], value='Kvinne', on_change=update_ui).props('inline')
            height_input = ui.number(label='Høyde (cm)', value=170, on_change=update_ui).classes('w-28')
            target_input = ui.number(label='Mål (cm)', value=75, on_change=update_ui).classes('w-28')

    with ui.card().classes('w-full bg-blue-50'):
        with ui.row().classes('w-full items-center gap-4'):
            val_input = ui.number(label='Måling (cm)', value=85).classes('w-32')
            with ui.input('Dato') as date_input:
                date_input.set_value(datetime.now().strftime('%Y-%m-%d'))
                with date_input.add_slot('append'):
                    ui.icon('calendar_today').on('click', lambda: menu.open()).classes('cursor-pointer')
                    with ui.menu() as menu:
                        ui.date().bind_value(date_input).on('change', lambda: menu.close())
            ui.button('Lagre Måling', on_click=add_entry).props('elevated color=primary')

    with ui.card().classes('w-full shadow-lg'):
        status_label = ui.label('Legg inn høyde og mål for å starte').classes('text-xl font-bold')
        eta_label = ui.label().classes('text-md italic text-blue-700')
        chart_container = ui.element('div').classes('w-full')

ui.run()