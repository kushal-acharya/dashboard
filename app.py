import dash
from dash import dcc, html, Input, Output, State, dash_table
import pandas as pd
import plotly.express as px

# Import the main data functions from your other script
from dashboard_v1 import get_dashboard_table, get_charts_data

# --- 1. Define your filter options ---
MONTH_OPTIONS = [
    {'label': 'January', 'value': 1}, {'label': 'February', 'value': 2},
    {'label': 'March', 'value': 3}, {'label': 'April', 'value': 4},
    {'label': 'May', 'value': 5}, {'label': 'June', 'value': 6},
    {'label': 'July', 'value': 7}, {'label': 'August', 'value': 8},
    {'label': 'September', 'value': 9}, {'label': 'October', 'value': 10},
    {'label': 'November', 'value': 11}, {'label': 'December', 'value': 12},
]
FACILITY_OPTIONS = [
    {'label': 'DTR', 'value': 'DTR'},
    {'label': 'Greenway', 'value': 'Greenway'},
    {'label': 'I-395', 'value': 'I-395'},
    {'label': 'I-495CBE', 'value': 'I-495CBE'},
    {'label': 'I-66ItB', 'value': 'I-66ItB'},
    {'label': 'I-66OtB', 'value': 'I-66OtB'},
    {'label': 'I-95', 'value': 'I-95'},
    {'label': 'I-95FredEx', 'value': 'I-95FredEx'},
]
DAY_TYPE_OPTIONS = [
    {'label': 'All Days', 'value': 'All Days'},
    {'label': 'Weekdays', 'value': 'Weekdays'},
    {'label': 'Weekends', 'value': 'Weekends'},
    {'label': 'Saturday', 'value': 'Saturday'},
    {'label': 'Sunday', 'value': 'Sunday'},
    {'label': 'Holiday', 'value': 'Holiday'},
]
DIRECTION_OPTIONS = [
    {'label': 'All Directions', 'value': 'All Directions'},
    {'label': 'Northbound/Eastbound', 'value': 'Northbound/Eastbound'},
    {'label': 'Southbound/Westbound', 'value': 'Southbound/Westbound'},
]
TOD_OPTIONS = [
    {'label': 'All Day', 'value': 'All Day'},
    {'label': 'Peak Hours (5:30-9:30 AM, 3:00-7:00 PM)', 'value': 'Peak Hours'},
    {'label': 'Off Peak', 'value': 'Off Peak'},
    {'label': 'AM (5:30-9:30 AM)', 'value': 'AM'},
    {'label': 'PM (3:00-7:00 PM)', 'value': 'PM'},
    {'label': 'N1 (12:00-5:30 AM)', 'value': 'N1'},
    {'label': 'AM1 (5:30-8:00 AM)', 'value': 'AM1'},
    {'label': 'AM2 (8:00-9:30 AM)', 'value': 'AM2'},
    {'label': 'M1 (9:30 AM-12:00 PM)', 'value': 'M1'},
    {'label': 'M2 (12:00-3:00 PM)', 'value': 'M2'},
    {'label': 'N2 (7:00 PM-12:00 AM)', 'value': 'N2'},
]
YEAR_OPTIONS = [
    {'label': str(year), 'value': year} for year in range(2019, 2026)
]

# --- 2. Initialize the Dash App ---
app = dash.Dash(__name__, external_scripts=['https://cdn.tailwindcss.com'])

# --- 3. Define the App Layout (the UI) ---
app.layout = html.Div(className="flex h-screen font-sans", children=[
    
    # --- Sidebar ---
    html.Div(className="w-64 bg-[#2c3e50] text-white p-6", children=[
        html.H2("C&M Associates", className="text-2xl font-bold mb-2"),
        html.P("Traffic and Revenue Analytics", className="text-sm text-gray-400 mb-8"),
        
        html.Nav(children=[
            html.A("Charts", href="#", id="nav-charts", className="block py-2.5 px-4 rounded transition duration-200 bg-[#34495e]"), # Default active link
            html.A("Table", href="#", id="nav-table", className="block py-2.5 px-4 rounded transition duration-200 hover:bg-[#34495e]"),
        ])
    ]),
    
    # --- Main Content ---
    html.Div(className="flex-1 flex flex-col", children=[
        html.Main(className="flex-1 p-8 bg-gray-100 overflow-y-auto", children=[
            
            # --- Filter Controls ---
            html.Div(className="bg-white p-6 rounded-lg shadow-md mb-8", children=[
                 html.Div(className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-5 gap-6 items-center", children=[
                    # Facility Filter
                    html.Div([
                        html.Label("Select Facility:", className="font-semibold text-gray-700 mb-2 block"),
                        dcc.Dropdown(
                            id='facility-filter',
                            options=FACILITY_OPTIONS,
                            value='I-95', # Default to a single value
                            multi=False # Allow only single selection
                        )
                    ]),
                    # Year Filter
                    html.Div(className="col-span-1 md:col-span-2", children=[
                        html.Label("Select Year Range:", className="font-semibold text-gray-700 mb-2 block"),
                        dcc.RangeSlider(
                            id='year-filter',
                            min=min([y['value'] for y in YEAR_OPTIONS]),
                            max=max([y['value'] for y in YEAR_OPTIONS]),
                            step=1,
                            value=[2024, 2024], # Default to a single year
                            marks={str(year): str(year) for year in [y['value'] for y in YEAR_OPTIONS]},
                        )
                    ]),
                    # Month Start Filter
                    html.Div([
                        html.Label("Select Start Month:", className="font-semibold text-gray-700 mb-2 block"),
                        dcc.Dropdown(
                            id='month-filter-start',
                            options=MONTH_OPTIONS,
                            value=6, # Default to June
                            multi=False
                        )
                    ]),
                    # Month End Filter
                    html.Div([
                        html.Label("Select End Month:", className="font-semibold text-gray-700 mb-2 block"),
                        dcc.Dropdown(
                            id='month-filter-end',
                            options=MONTH_OPTIONS,
                            value=7, # Default to July
                            multi=False
                        )
                    ]),
                    # Day Type Filter
                    html.Div([
                        html.Label("Select Day Type:", className="font-semibold text-gray-700 mb-2 block"),
                        dcc.Dropdown(id='day-type-filter', options=DAY_TYPE_OPTIONS, value='Weekdays', multi=False)
                    ]),
                    # Direction Filter
                    html.Div([
                        html.Label("Select Direction:", className="font-semibold text-gray-700 mb-2 block"),
                        dcc.Dropdown(id='direction-filter', options=DIRECTION_OPTIONS, value='Northbound/Eastbound', multi=False)
                    ]),
                    # TOD Filter
                    html.Div([
                        html.Label("Select Time of Day:", className="font-semibold text-gray-700 mb-2 block"),
                        dcc.Dropdown(id='tod-filter', options=TOD_OPTIONS, value='Peak Hours', multi=False)
                    ]),
                ]),
                # --- Submit Button ---
                html.Button('Submit Query', id='submit-button', n_clicks=0, 
                            className="mt-6 w-full bg-[#2c3e50] text-white font-bold py-2 px-4 rounded hover:bg-[#34495e] transition duration-300")
            ]),

            # --- Output Area ---
            html.Div(id='output-area', children=[
                # --- Table View (hidden) ---
                html.Div(id='table-view', style={'display': 'none'}, children=[
                    html.Div(className="bg-white p-6 rounded-lg shadow-md", children=[
                        html.H3("Query Results Table", className="text-xl font-bold text-gray-800 mb-4"),
                        dash_table.DataTable(id='output-table', columns=[], data=[], sort_action="native", page_action="native", page_current=0, page_size=15)
                    ])
                ]),
                # --- Charts View (default) ---
                html.Div(id='charts-view', style={'display': 'block'}, children=[
                    html.Div(className="grid grid-cols-1 lg:grid-cols-2 gap-6", children=[
                        html.Div(className="bg-white p-6 rounded-lg shadow-md flex flex-col h-96", children=[
                             html.H3("Average Monthly Transactions", className="text-xl font-bold text-gray-800 mb-4"),
                            dcc.Graph(id='chart-total-transactions', className="flex-grow")
                        ]),
                        html.Div(className="bg-white p-6 rounded-lg shadow-md flex flex-col h-96", children=[
                             html.H3("Average Monthly Revenue", className="text-xl font-bold text-gray-800 mb-4"),
                            dcc.Graph(id='chart-total-revenue', className="flex-grow")
                        ]),
                        html.Div(className="bg-white p-6 rounded-lg shadow-md lg:col-span-2 flex flex-col h-96", children=[
                             html.H3("Average Monthly Toll Rate per Mile", className="text-xl font-bold text-gray-800 mb-4"),
                            dcc.Graph(id='chart-avg-toll', className="flex-grow")
                        ]),
                    ])
                ])
            ])
        ])
    ])
])

# --- 4. Callbacks ---

# Callback to switch between Table and Charts view
@app.callback(
    Output('table-view', 'style'),
    Output('charts-view', 'style'),
    Output('nav-table', 'className'),
    Output('nav-charts', 'className'),
    Input('nav-table', 'n_clicks'),
    Input('nav-charts', 'n_clicks'),
    prevent_initial_call=True
)
def switch_view(table_clicks, chart_clicks):
    ctx = dash.callback_context
    button_id = ctx.triggered[0]['prop_id'].split('.')[0]
    
    if button_id == 'nav-table':
        return {'display': 'block'}, {'display': 'none'}, "block py-2.5 px-4 rounded transition duration-200 bg-[#34495e]", "block py-2.5 px-4 rounded transition duration-200 hover:bg-[#34495e]"
    else: # Default to charts
        return {'display': 'none'}, {'display': 'block'}, "block py-2.5 px-4 rounded transition duration-200 hover:bg-[#34495e]", "block py-2.5 px-4 rounded transition duration-200 bg-[#34495e]"

# Main callback to fetch data and update table and charts
@app.callback(
    Output('output-table', 'columns'),
    Output('output-table', 'data'),
    Output('chart-total-transactions', 'figure'),
    Output('chart-total-revenue', 'figure'),
    Output('chart-avg-toll', 'figure'),
    Input('submit-button', 'n_clicks'),
    State('year-filter', 'value'),
    State('month-filter-start', 'value'),
    State('month-filter-end', 'value'),
    State('facility-filter', 'value'),
    State('day-type-filter', 'value'),
    State('direction-filter', 'value'),
    State('tod-filter', 'value')
)
def update_outputs(n_clicks, year_range, start_month, end_month, facility, day_type, direction, tod_category):
    if n_clicks == 0:
        return [], [], {}, {}, {}

    # Generate year list from range slider
    years = list(range(year_range[0], year_range[1] + 1))

    # Generate month list from start and end months
    months = []
    if start_month and end_month and start_month <= end_month:
        months = list(range(start_month, end_month + 1))

    user_selections = {
        "years": years, "months": months, "facility": facility, 
        "day_type": day_type, "direction": direction, "tod_category": tod_category
    }
    
    table_df = get_dashboard_table(user_selections)
    charts_df = get_charts_data(user_selections)

    # --- Process Table Data ---
    if not table_df.empty:
        table_df['Daily Revenue'] = table_df['Daily Revenue'].map('${:,.0f}'.format)
        table_df['Daily Tolled Transactions'] = table_df['Daily Tolled Transactions'].map('{:,.0f}'.format)
        table_df['Average Toll'] = table_df['Average Toll'].map('${:,.2f}'.format)
        table_df['Average Toll per Mile'] = table_df['Average Toll per Mile'].map('${:,.2f}'.format)
        table_df['HOV Share'] = table_df['HOV Share'].map('{:,.1%}'.format)
        table_df['Total Daily Transactions'] = table_df['Total Daily Transactions'].map('{:,.0f}'.format)
        table_df['Daily Free Transactions'] = table_df['Daily Free Transactions'].map('{:,.0f}'.format)
        table_df = table_df.round(2)
        table_cols = [{"name": i, "id": i} for i in table_df.columns]
        table_data = table_df.to_dict('records')
    else:
        table_cols, table_data = [], []

    # --- Create Chart Figures ---
    if not charts_df.empty:
        # Create figures without default titles and with tight margins
        fig_trans = px.line(charts_df, x='date', y='Total Transactions')
        fig_trans.update_layout(title=None, margin=dict(l=40, r=20, t=20, b=30))
        fig_trans.update_traces(line_color='#3498db')
        
        fig_rev = px.line(charts_df, x='date', y='Total Revenue')
        fig_rev.update_layout(title=None, margin=dict(l=40, r=20, t=20, b=30))
        fig_rev.update_traces(line_color='#e74c3c')

        fig_toll = px.line(charts_df, x='date', y='Average Toll Rate per Mile', title='Average Toll Rate per Mile Over Time')
        fig_toll.update_layout(title=None, margin=dict(l=40, r=20, t=20, b=30))
        fig_toll.update_traces(line_color='#2ecc71')
    else:
        fig_trans, fig_rev, fig_toll = {}, {}, {}

    return table_cols, table_data, fig_trans, fig_rev, fig_toll

# --- 5. Run the App ---
if __name__ == '__main__':
    app.run(debug=True, port=8051)