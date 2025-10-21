import dash
from dash import dcc, html, Input, Output, State, dash_table
import pandas as pd

# Import the main data function from your other script
from dashboard_v1 import get_dashboard_table

# --- 1. Define your filter options ---
# (You could also query these from the DB)

MONTH_OPTIONS = [
    {'label': 'January', 'value': 1}, {'label': 'February', 'value': 2},
    {'label': 'March', 'value': 3}, {'label': 'April', 'value': 4},
    {'label': 'May', 'value': 5}, {'label': 'June', 'value': 6},
    {'label': 'July', 'value': 7}, {'label': 'August', 'value': 8},
    {'label': 'September', 'value': 9}, {'label': 'October', 'value': 10},
    {'label': 'November', 'value': 11}, {'label': 'December', 'value': 12},
]

FACILITY_OPTIONS = [
    {'label': 'I-95', 'value': 'I-95'},
    {'label': 'DTR', 'value': 'DTR'},
    {'label': 'Greenway', 'value': 'Greenway'},
    {'label': 'I-495', 'value': 'I-495'},
    # ... add all your facilities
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
    {'label': 'Peak Hours', 'value': 'Peak Hours'},
    {'label': 'Off Peak', 'value': 'Off Peak'},
    {'label': 'AM', 'value': 'AM'},
    {'label': 'PM', 'value': 'PM'},
    {'label': 'AM1', 'value': 'AM1'},
    {'label': 'AM2', 'value': 'AM2'},
    {'label': 'M1', 'value': 'M1'},
    {'label': 'M2', 'value': 'M2'},
    {'label': 'N1', 'value': 'N1'},
    {'label': 'N2', 'value': 'N2'},
]

YEAR_OPTIONS = [
    {'label': str(year), 'value': year} for year in range(2019, 2026) # e.g., 2019 to 2025
]

# --- 2. Initialize the Dash App ---
app = dash.Dash(__name__)

# --- 3. Define the App Layout (the UI) ---
app.layout = html.Div([
    html.H1("Toll Revenue & Transactions Dashboard"),
    
    # --- Filter Container ---
    html.Div([
        # Year Filter
        html.Div([
            html.Label("Select Year(s):"),
            dcc.Dropdown(
                id='year-filter',
                options=YEAR_OPTIONS,
                value=[2024],  # Default value
                multi=True
            )
        ], style={'width': '20%', 'display': 'inline-block', 'padding': '5px'}),
        
        # Month Filter
        html.Div([
            html.Label("Select Month(s):"),
            dcc.Dropdown(
                id='month-filter',
                options=MONTH_OPTIONS,
                value=[6, 7],  # Default value
                multi=True
            )
        ], style={'width': '20%', 'display': 'inline-block', 'padding': '5px'}),

        # Facility Filter
        html.Div([
            html.Label("Select Facility:"),
            dcc.Dropdown(
                id='facility-filter',
                options=FACILITY_OPTIONS,
                value=['I-95'], # Default value
                multi=True
            )
        ], style={'width': '20%', 'display': 'inline-block', 'padding': '5px'}),

        # Day Type Filter
        html.Div([
            html.Label("Select Day Type:"),
            dcc.Dropdown(
                id='day-type-filter',
                options=DAY_TYPE_OPTIONS,
                value='Weekdays', # Default value
                multi=False
            )
        ], style={'width': '20%', 'display': 'inline-block', 'padding': '5px'}),

        # Direction Filter
        html.Div([
            html.Label("Select Direction:"),
            dcc.Dropdown(
                id='direction-filter',
                options=DIRECTION_OPTIONS,
                value='Northbound/Eastbound', # Default value
                multi=False
            )
        ], style={'width': '20%', 'display': 'inline-block', 'padding': '5px'}),
        
        # TOD Filter
        html.Div([
            html.Label("Select Time of Day:"),
            dcc.Dropdown(
                id='tod-filter',
                options=TOD_OPTIONS,
                value='Peak Hours', # Default value
                multi=False
            )
        ], style={'width': '18%', 'display': 'inline-block', 'padding': '5px'}),

    ], style={'padding': '10px', 'border': '1px solid #ddd', 'borderRadius': '5px'}),

    # --- Submit Button ---
    html.Button('Submit', id='submit-button', n_clicks=0, 
                style={'marginTop': '10px', 'fontSize': '16px'}),
    
    # --- Output Table ---
    html.Div([
        # This is where the results will go
        dash_table.DataTable(
            id='output-table',
            columns=[], # Start with no columns
            data=[],     # Start with no data
            sort_action="native",
            page_action="native",
            page_current=0,
            page_size=10,
            style_table={'overflowX': 'auto'},
        )
    ], style={'marginTop': '20px'})

])

# --- 4. Define the Callback (the "Brain") ---
@app.callback(
    Output('output-table', 'columns'), # Output 1: The table's columns
    Output('output-table', 'data'),     # Output 2: The table's data
    Input('submit-button', 'n_clicks'),  # Trigger: The submit button
    State('year-filter', 'value'),       # Input from new Year filter
    State('month-filter', 'value'),      # Input 1: Month value
    State('facility-filter', 'value'),   # Input 2: Facility value
    State('day-type-filter', 'value'),   # Input 3: Day Type value
    State('direction-filter', 'value'),  # Input 4: Direction value
    State('tod-filter', 'value')         # Input 5: TOD value
)
def update_output_table(n_clicks, years, months, facility, day_type, direction, tod_category):
    # This prevents the callback from firing when the app first loads
    if n_clicks == 0:
        return [], []

    # 1. Create the filter dictionary
    user_selections = {
        "years": years,
        "months": months,
        "facility": facility,
        "day_type": day_type,
        "direction": direction,
        "tod_category": tod_category
    }
    
    print(f"Callback triggered. Fetching data with: {user_selections}")

    # 2. Call your data function
    try:
        df = get_dashboard_table(user_selections)
    except Exception as e:
        print(f"Error during data fetch: {e}")
        return [], [] # Return empty table on error

    # 3. Format the DataFrame for the Dash DataTable
    if not df.empty:
        # We can format the numbers nicely here
        df['Daily Revenue'] = df['Daily Revenue'].map('${:,.0f}'.format)
        df['Average Toll'] = df['Average Toll'].map('${:,.2f}'.format) # <--- FIXED LINE
        df['Average Toll per Mile'] = df['Average Toll per Mile'].map('${:,.2f}'.format)
        df['HOV Share'] = df['HOV Share'].map('{:,.1%}'.format)

        # Truncate floats for cleaner display
        df = df.round(2)
        
        columns = [{"name": i, "id": i} for i in df.columns]
        data = df.to_dict('records')
        return columns, data
    
    # Return empty if DataFrame is empty
    return [], []

# --- 5. Run the App ---
if __name__ == '__main__':
    app.run(debug=True)