from qshot.sql.model import TABLE_LIST
from qshot.sql.helpers import _sq_exe as exquery

def get_tables():
    """
    Retrieve all table names in the database.

    Parameters:
        cursor (mysql.connector.cursor): Database cursor.

    Returns:
        tables (list): List of table names.
    """
    #result =  exquery('SHOW TABLES from qshot4')
    #return [list(x.values())[0] for x in result]
    return [x.__tablename__ for x in TABLE_LIST]

def filter_tables(tables):
    """
    Filter out tables that start with underscore or are in a predefined list.

    Parameters:
        tables (list): List of table dictionaries.

    Returns:
        filtered_tables (list): List of filtered table names.
    """
    ignore_tables = ['asset_copy1','baserole','benchmark','nc_evolutions', 'activity', 'eventlog', 'role_xxx']
    filtered_tables = [table['Tables_in_qshot4'] for table in tables if not table['Tables_in_qshot4'].startswith('_') and table['Tables_in_qshot4'] not in ignore_tables]
    return filtered_tables

def get_columns_with_only_null_or_zero(table):
    """
    Retrieve column names which have only NULL or '' or 0 as their values.

    Parameters:
        cursor (mysql.connector.cursor): Database cursor.
        table (str): Table name.

    Returns:
        exclusive_columns (list): List of column names which have only NULL or '' or 0 as their values.
    """
    describe = exquery(f"DESCRIBE {table}")
    columns = [column['Field'] for column in describe]

    exclusive_columns = []
    for column in columns:
        count = exquery(f"SELECT COUNT(*) FROM {table} WHERE `{column}` NOT IN ('', '0') AND `{column}` IS NOT NULL")
        count = count[0]['COUNT(*)']
        if count == 0:
            exclusive_columns.append(column)

    return exclusive_columns

##tables = get_tables()
##tables = filter_tables(tables)
##
##for table in tables:
##    exclusive_columns = get_columns_with_only_null_or_zero(table)
##    if exclusive_columns:
##        print(f"For table {table}, the columns with only NULL, '' or 0 values are: {exclusive_columns}")

if __name__=='__main__':

    tables = get_tables()
    lines = ['table\tcolname\tcount\tlatest\tmaxlen\tsqa']
    print('{table:<15}{colname:<20}{count:<12}{latest:<25}{maxlen:<10}{sqa}'
          .format(table='table', colname='colname', latest='latest',
                  count='count', maxlen='maxlen', sqa='sqa'))

    for table in tables:
        exclusive_columns = get_columns_with_only_null_or_zero(table)
        if exclusive_columns:
            for col in exclusive_columns:
                print('{table:<15}{colname:<20}{count:<12}{latest:<25}{maxlen:<10}{sqa}'
                      .format(table=table, colname=col, count=0, latest='', maxlen=0, sqa='x'))
                lines.append('{table}\t{colname}\t{count}\t{latest}\t{maxlen}\t{sqa}'
                             .format(table=table, colname=col, count=0, latest='', maxlen=0, sqa='x'))

    # Write to file
    with open('count_column_use.csv', 'w') as f:
        f.write('\n'.join(lines))