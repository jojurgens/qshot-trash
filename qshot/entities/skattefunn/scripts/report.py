from __future__ import print_function

import os, sys
try:
    import pandas as pd, numpy as np
except:
    pass
from qshot.api import execute_query

def aggfunc(vals):
    return int(np.sum(vals))

def get_hours():
    columns = 'projectname AS qproject, ac_label AS label, date, month, skatteproject AS project, skatteactivity AS activity, skattefunny, skattehours AS hours, username AS user'
    records = execute_query("SELECT %s FROM Skattefunn WHERE skattefunny!=0 AND username!='yaprak' AND skatteproject!=''" % columns)
    for rec in records:
        rec['hours'] = rec['hours'] or 0
        rec['qproject'] = 'Kardemommeby' if 'kardemomme' in rec['qproject'].lower() else rec['qproject']
        rec['qproject'] = 'Pipe/It' if 'it-drift' in rec['qproject'].lower() else rec['qproject']
        rec['user'] = rec['user'].replace('Henrik.Dyrkorn', 'Dyrkorn')
    return records

def get_pivots():
    records = get_hours()
    df = pd.DataFrame(records)

    pivots = []


    piv = pd.pivot_table(df[df.project.isin(['realtime', 'batch'])],
                   values='hours',
                   index=['project'],
                   columns=['user'], aggfunc=aggfunc , margins=True)
    pivots.append(['Total', piv.replace(np.nan, '-')])

    piv = pd.pivot_table(df[~df.project.isin(['realtime', 'batch'])],
                   values='hours',
                   index=['project'],
                   columns=['user'], aggfunc=aggfunc , margins=True)
    pivots.append(['Maybe Baby', piv.replace(np.nan, '-')])

    piv = pd.pivot_table(df[df.project=='realtime'],
                   values='hours',
                   index=['project', 'activity'],
                   columns=['user'], aggfunc=aggfunc , margins=True)
    pivots.append(['Realtime Hours', piv.replace(np.nan, '-')])
    piv = pd.pivot_table(df[df.project=='batch'],
                   values='hours',
                   index=['project', 'activity'],
                   columns=['user'], aggfunc=aggfunc , margins=True)
    pivots.append(['Batch Hours', piv.replace(np.nan, '-')])


    piv = pd.pivot_table(df,
                   values='hours',
                   index=['user'],
                   columns=['qproject'], aggfunc=aggfunc , margins=True)
    pivots.append(['By User', piv.replace(np.nan, '-')])

    return pivots

def generate_html():
    pivots = get_pivots()
    pivots_html = []
    for label, piv in pivots:
        pivots_html.append('<hr>\n<h4>%s</h2>\n%s' % (label.upper(), piv.to_html()))
    pivots_html.insert(1, """
<b>BATCH 2020 timer:</b> 769<br>
<b>REALT 2020 timer:</b> 4205<br>

<b>BATCH budsjettert 2020/2021:</b> 1,084,000  / 2,205,000<br>
<b>REALT budsjettert 2020/2021:</b> 2,320,000 / 4,329,000<br>""")

    html = """
    <head>
        <link rel="stylesheet" href="https://maxcdn.bootstrapcdn.com/bootstrap/3.3.6/css/bootstrap.min.css" integrity="sha384-1q8mTJOASx8j1Au+a5WDVnPi2lkFfwwEAa8hDDdjZlpLegxhjVME1fgjWPGmkzs7" crossorigin="anonymous">

    <style>
    thead {font-size: small}
    tbody {font-color: red}
    th {font-color: blue; text-align:left}
    td {font-size: small; padding:5px}

    table.table tbody tr td,
    table.table thead tr th,
    table.table thead {
      border-left: 1px solid #dddddd;
      border-right: 1px solid #dddddd;
      text-align:right
    }

</style>

    <body style="font-size: small">  %s </body><head>
    """ % '\n<br>'.join(pivots_html)
    html = html.replace('<table border="1" class="dataframe">', '<table class="table table-hover" style="font-size: small">')
    return html

if __name__=='__main__':
    pivots = get_pivots()
    for label, piv in pivots:
        print('-'*100)
        print(label)
        print(piv)
