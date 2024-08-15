import pandas as pd

# Path to the CSV file
file_path = r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-master\qshot\sql\maintenance\count_column_use.csv'

# Read the CSV file into a DataFrame
df = pd.read_csv(file_path, delimiter='\t')

# Filter the DataFrame to get rows where count is 0 and sqa is 'x'
filtered_df = df[(df.count == 0) & (df.sqa == 'x')]

import ace_tools as tools; tools.display_dataframe_to_user(name="Filtered DataFrame", dataframe=filtered_df)
