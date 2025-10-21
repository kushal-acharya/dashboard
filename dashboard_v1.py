import pandas as pd
import psycopg2
from psycopg2 import sql 
import pathlib

# --- 1. Define Filter Mappings ---
# This logic translates user-friendly names into database values

def get_filter_values(filters):
    """
    Takes a dictionary of user filters and returns tuples
    of database-ready values.
    """
    
    # --- Year Filter ---
    p_years = tuple(filters.get('years', [2024])) # Default to 2024 if not provided
    
    # --- Month Filter ---
    # Assuming 'months' is a list of integers, e.g., [1, 2, 3]
    p_months = tuple(filters.get('months', list(range(1, 13))))

    # --- Facility (HW) Filter ---
    # Assuming 'facility' is a list, e.g., ['I-95', 'DTR']
    # If "All Facilities" is chosen, you'd pass the full list from the DB
    p_facility = tuple(filters.get('facility', ['I-95']))

    # --- Day Type (wd_we) Filter ---
    day_type_map = {
        "All Days": ('Weekday', 'Saturday', 'Sunday', 'Holiday'),
        "Weekdays": ('Weekday', 'Holiday'), # Adjust if Holiday is separate
        "Weekends": ('Saturday', 'Sunday')
    }
    # Add single day types if needed:
    day_type_map["Saturday"] = ('Saturday',)
    day_type_map["Sunday"] = ('Sunday',)
    day_type_map["Holiday"] = ('Holiday',)
    
    p_day_type = day_type_map.get(filters.get('day_type', 'All Days'))

    # --- Direction Filter ---
    direction_map = {
        "All Directions": ('NB', 'SB', 'EB', 'WB'), # Use your DB's actual values
        "Northbound/Eastbound": ('NB', 'EB'),
        "Southbound/Westbound": ('SB', 'WB')
    }
    p_direction = direction_map.get(filters.get('direction', 'All Directions'))

    # --- TOD Filter (with your custom logic) ---
    tod_map = {
        "All Day": ('N1', 'AM1', 'AM2', 'M1', 'M2', 'PM', 'N2'),
        "AM": ('AM1', 'AM2'),
        "PM": ('PM',),
        "Peak Hours": ('AM1', 'AM2', 'PM'),
        "Off Peak": ('N1', 'M1', 'M2', 'N2')
    }
    # Add your individual categories:
    tod_map["N1"] = ('N1',)
    tod_map["AM1"] = ('AM1',)
    tod_map["AM2"] = ('AM2',)
    tod_map["M1"] = ('M1',)
    tod_map["M2"] = ('M2',)
    tod_map["PM"] = ('PM',)
    # ...etc.
    
    p_tod_category = tod_map.get(filters.get('tod_category', 'All Day'))
    
    return {
        "years": p_years,
        "months": p_months,
        "facility": p_facility,
        "day_type": p_day_type,
        "direction": p_direction,
        "tod_category": p_tod_category
    }

# --- 2. Main Function to Get Data ---

def get_dashboard_table(user_filters):
    """
    Connects to the DB, runs the master query, and returns a DataFrame.
    """
    
    # Get the tuple of values for our placeholders
    filter_values = get_filter_values(user_filters)

    # --- THIS IS THE FIX ---
    # 1. Get the directory where this python script is located
    SCRIPT_DIR = pathlib.Path(__file__).parent
    
    # 2. Join that directory path with the SQL file name
    SQL_FILE_PATH = SCRIPT_DIR / 'get_dashboard.sql'
    
    # 3. Open the full, correct path
    with open(SQL_FILE_PATH, 'r') as f:
        query_template = f.read()

    # --- THIS IS THE SAFE WAY TO INSERT PLACEHOLDERS ---
    # It avoids SQL injection by letting the database driver handle formatting.
    
    query = sql.SQL(query_template).format(
        years_placeholder = sql.Literal(filter_values["years"]),
        months_placeholder = sql.Literal(filter_values["months"]),
        facility_placeholder = sql.Literal(filter_values["facility"]),
        day_type_placeholder = sql.Literal(filter_values["day_type"]),
        direction_placeholder = sql.Literal(filter_values["direction"]),
        tod_category_placeholder = sql.Literal(filter_values["tod_category"])
    )

    # --- Connect to DB and run query ---
    try:
        # Replace with your connection details
        conn = psycopg2.connect(
            dbname="vdotdb", 
            user="postgres", 
            password="1234", 
            host="10.0.3.111",
            port="5433"
        )
        
        # Convert the safe query object into a plain string for pandas
        final_query_string = query.as_string(conn)

        # Execute the query and load directly into a pandas DataFrame
        df = pd.read_sql(final_query_string, conn)
        
        conn.close()
        
        return df

    except Exception as e:
        print(f"An error occurred: {e}")
        return pd.DataFrame() # Return empty on error

def get_charts_data(user_filters):
    """
    Connects to the DB, runs the chart query, and returns a DataFrame.
    """
    filter_values = get_filter_values(user_filters)

    SCRIPT_DIR = pathlib.Path(__file__).parent
    SQL_FILE_PATH = SCRIPT_DIR / 'get_charts_data.sql'
    
    with open(SQL_FILE_PATH, 'r') as f:
        query_template = f.read()

    query = sql.SQL(query_template).format(
        years_placeholder=sql.Literal(filter_values["years"]),
        months_placeholder=sql.Literal(filter_values["months"]),
        facility_placeholder=sql.Literal(filter_values["facility"]),
        day_type_placeholder=sql.Literal(filter_values["day_type"]),
        direction_placeholder=sql.Literal(filter_values["direction"]),
        tod_category_placeholder=sql.Literal(filter_values["tod_category"])
    )

    try:
        conn = psycopg2.connect(
            dbname="vdotdb",
            user="postgres",
            password="1234",
            host="10.0.3.111",
            port="5433"
        )
        
        final_query_string = query.as_string(conn)
        df = pd.read_sql(final_query_string, conn)
        conn.close()
        
        return df

    except Exception as e:
        print(f"An error occurred while fetching chart data: {e}")
        return pd.DataFrame()

# --- 3. Example of how to use it ---

if __name__ == "__main__":
    
    # Simulate user choosing filters on the dashboard
    user_selections = {
        "years": [2024],
        "months": [6], # June and July
        "facility": ["I-95"],
        "day_type": "Weekdays",
        "direction": "Northbound/Eastbound",
        "tod_category": "Peak Hours"
    }
    
    print("Fetching data with filters:", user_selections)
    
    # Get the final table
    final_table_df = get_dashboard_table(user_selections)
    
    print("\n--- Final Dashboard Table ---")
    print(final_table_df.to_string())