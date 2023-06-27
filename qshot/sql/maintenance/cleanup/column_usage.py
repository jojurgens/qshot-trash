from pprint import pprint
from qshot.sql.helpers import execute_query
from qshot.sql.helpers import _sq_exe as exquery

def get_tables():
    """
    Retrieve all table names in the database.

    Parameters:
        cursor (mysql.connector.cursor): Database cursor.

    Returns:
        tables (list): List of table names.
    """
    return exquery('SHOW TABLES from qshot4')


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

def get_columns(table):
    """
    Retrieve the columns of a given table.

    Parameters:
        table (str): Table name.

    Returns:
        columns (list): List of columns.
    """
    return exquery('SHOW COLUMNS FROM %s' % table)

def count_records(table, col):
    """
    Count records in a given column of a table, excluding empty and 'retired' ones if they exist.

    Parameters:
        table (str): Table name.
        col (str): Column name.

    Returns:
        count (int): Record count.
    """
    retired_cond = ' AND retired=0' if 'retired' in col else ''
    count_query = 'SELECT count(*) AS cunt FROM `{}` WHERE `{}` <> "" {}'.format(table, col['Field'], retired_cond)
    count = exquery(count_query)[0]['cunt']
    return count

def get_max_length(table, col):
    """
    Get maximum length of data in a given column of a table, excluding 'retired' ones if they exist.

    Parameters:
        table (str): Table name.
        col (str): Column name.

    Returns:
        max_length (int): Maximum length.
    """
    retired_cond = ' WHERE retired=0' if 'retired' in col else ''
    max_length_query = 'SELECT MAX(CHAR_LENGTH(`{}`)) AS max_length FROM `{}`{}'.format(col['Field'], table, retired_cond)
    max_length = exquery(max_length_query)[0]['max_length']
    return max_length

def get_latest_update(table, col):
    """
    Get the latest update of a given column of a table, excluding empty and 'retired' ones if they exist.

    Parameters:
        table (str): Table name.
        col (str): Column name.

    Returns:
        latest (str): Latest update timestamp. Empty string if not available.
    """
    querystr = (
        "SELECT created_at FROM EventLog "
        "WHERE entity_type='{table}' AND attribute_name='{col}'"
        " ORDER BY created_at DESC LIMIT 1".format(**locals())
    )
    latest = exquery(querystr)
    if latest:
        return latest[0]['created_at']
    return ''

def get_column_usage():
    from qshot.sql.model import TABLES
    sqa_tables = {k.lower(): v for k, v in TABLES.items()}

    tables = get_tables()
    lines = ['table\tcolname\tcount\tlatest\tmaxlen\tsqa']
    print('{table:<15}{colname:<20}{count:<12}{latest:<25}{maxlen:<10}{sqa}'
          .format(table='table', colname='colname', latest='latest',
                  count='count', maxlen='maxlen', sqa='sqa'))

    for table in filter_tables(tables):
        columns = get_columns(table)
        sqa_columns = TABLES.get(table)
        if table in sqa_tables:
            sqa_columns = list(sqa_tables[table].columns().keys())
        else:
            sqa_columns = []
        columnnames = [col['Field'] for col in columns]

        for col in columns:
            if col['Type'].startswith('varchar'):
                count = count_records(table, col)

                # Skip if count is greater than 1000
                if count > 1000:
                    continue

                maxlen = get_max_length(table, col) if count else 0
                latest = get_latest_update(table, col['Field']) if count else ''
                sqa = 'x' if col['Field'] in sqa_columns else ''
                if latest:
                    latest = latest.strftime('%Y-%m-%d %H.%M.%S')
                print('{table:<15}{colname:<20}{count:<12}{latest:<25}{maxlen:<10}{sqa}'
                      .format(colname=col['Field'], **locals()))
                lines.append('{table}\t{colname}\t{count}\t{latest}\t{maxlen}\t{sqa}'
                             .format(colname=col['Field'], **locals()))
    return lines

if __name__=='__main__':
    lines = get_column_usage()

    with open(r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-master\qshot\sql'
                  r'\maintenance\count_column_use.csv', 'w') as f:
            f.write('\n'.join(lines))