import pandas as pd
from datetime import datetime
import re


if __name__=='__main__':
    # Define the schema for the data
    schema = {
        'Assetname': str,
        'Title': str,
        'Step': str,
        'Start': str,  # Change to str
        'End': str,    # Change to str
        'Duration days': float,  # Change to float to handle NaN
        'Duration': str,
        'Completed': str,
        'Assigned': str
    }

    FILE = r"C:\Users\jo\Downloads\setsprops_v01.csv"

    # Load the CSV file into a DataFrame, and use parse_dates for date columns
    df = pd.read_csv(FILE, dtype=schema, parse_dates=['Start', 'End'], dayfirst=True)

    # Convert 'Duration' and 'Effort' columns to days
    def convert_duration_to_days(duration):
        if pd.isna(duration):
            return None
        pattern = r'(?:(\d+)mo)? ?(?:(\d+)w)? ?(?:(\d+)d)?'
        match = re.match(pattern, duration)
        months = int(match.group(1)) if match.group(1) else 0
        weeks = int(match.group(2)) if match.group(2) else 0
        days = int(match.group(3)) if match.group(3) else 0
        return months * 30 + weeks * 7 + days

    df['Duration days'] = df['Duration'].apply(convert_duration_to_days)
    df['Effort days'] = df['Effort'].apply(convert_duration_to_days)

    # Convert 'Completed' column to percentage (float)
    df['Completed'] = df['Completed'].str.rstrip('%').astype(float) / 100

    # Convert 'Start' and 'End' from pandas Timestamp to Python datetime
    df['Start'] = df['Start'].apply(lambda x: x.to_pydatetime().date() if pd.notna(x) else None)
    df['End'] = df['End'].apply(lambda x: x.to_pydatetime().date() if pd.notna(x) else None)

    # Fill missing values
    for col in df.columns:
        if df[col].dtype == 'object':  # For text columns, replace NaN with empty string
            df[col] = df[col].fillna('')
        elif df[col].dtype == 'bool':  # For boolean columns, replace NaN with False
            df[col] = df[col].fillna(False)
        else:  # For other columns, replace NaN with None
            df[col] = df[col].apply(lambda x: None if pd.isna(x) else x)


    # Make a copy of the DataFrame to apply the filtering
    filtered_df = df.copy()

    # Filter by valid steps
    valid_steps = [
        'design',
        'model',
        'look',
        'cloth',
        'groom',
        'shapes',
        'assfx',
        'rig',
        'setdress',
    ]
    filtered_df = filtered_df[filtered_df['Step'].isin(valid_steps)]

    # Filter out rows where 'Assigned' is empty
    filtered_df = filtered_df[filtered_df['Assigned'] != '']

    # Convert to dictionary after filtering
    result_dict_filtered = filtered_df.to_dict(orient='records')


    # Convert to dictionary
    result_dict = filtered_df.to_dict(orient='records')

    result_dict




    # --------------------------------------------------------------------------------------

    from qshot.lib.prettytable import PrettyTable

    # Create a PrettyTable object
    table = PrettyTable()

    # Specify the desired columns
    desired_columns = ['Assetname', 'Title', 'Step', 'Start', 'End', 'Duration days', 'Duration', 'Completed', 'Assigned']

    # Set the table headers to the desired columns
    table.field_names = desired_columns

    # Add rows to the table with only the selected columns
    for row in result_dict:
        table.add_row([row[col] for col in desired_columns])

    # Align text columns to the left and numeric columns to the right
    table.align['Assetname'] = 'l'
    table.align['Title'] = 'l'
    table.align['Step'] = 'l'
    table.align['Start'] = 'l'
    table.align['End'] = 'l'
    table.align['Assigned'] = 'l'

    # Align numeric columns to the right
    table.align['Duration days'] = 'r'
    table.align['Duration'] = 'r'
    table.align['Completed'] = 'r'

    # Print the formatted table
    print(table)
