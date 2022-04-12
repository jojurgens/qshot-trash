import os, sys
try:
    import pandas as pd, numpy as np
except:
    pass
from qshot.api import execute_query

HEAD = """<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="utf-8">
    <meta http-equiv="X-UA-Compatible" content="IE=edge">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Untitled Document</title>
    <!-- Bootstrap -->
    <link href="css/bootstrap-4.4.1.css" rel="stylesheet">
</head>
<body style="margin:20px">
<h3>{skatteproject}</h3>
<h3>{username}</h3>
"""

MONTH = """
    <table>
       <thead><b><font size=large>{month}</b></font></thead>
        <tr>
            <td width=30px>&nbsp;&nbsp;&nbsp;</td>
            <td>
                <table>
                    <tr style="border-bottom: 1px solid lightgrey">
                        <td width=122><b>Dato</b></td>
                        <td width=122><b>Delm&aring;l</b></td>
                        <td width=50><b>Timer</b></td>
                    </tr>
                    {hours_rows}
                </table>
            </td>
        </tr>
    <table>
"""

HOURS = """
                    <tr style="border-bottom: 1px solid lightgrey">
                        <td width=122>{datestr}</td>
                        <td width=122>{skatteactivity}</td>
                        <td width=50>{skattehours}</td>
                    </tr>
"""

from babel.dates import format_date, format_datetime, format_time

def nicename(name):
    return ' '.join([x.capitalize() for x in name.split('.')])

PROJECTS = {
    'batch': 'Batch Prossesering',
    'realtime': 'Realtime Studio'
}
def go_baby(skatteproject):
    import locale
    locale.setlocale(locale.LC_ALL, '')
    querystr = ("SELECT date, month, hours, skatteproject, skatteactivity, skattehours, username"
                " FROM Skattefunn"
                " WHERE Skattefunny=1 AND skatteproject='%s'"
                " ORDER BY date") % skatteproject
    hours = execute_query(querystr)
    by_user_month = {}
    for hr in hours:
        by_user_month.setdefault(hr['username'], {})
        by_user_month[hr['username']].setdefault(hr['month'], [])
        by_user_month[hr['username']][hr['month']].append(hr)

    for user, data in by_user_month.items():
        html = [HEAD.format(username=nicename(user),
                            skatteproject=PROJECTS[skatteproject])]
        for month in sorted(data):
            rows = data[month]
            for row in rows:
                d = row['date']
                row['datestr'] = d.strftime('%d %B')
            hours_rows = [HOURS.format(**row) for row in rows]
            html.append(MONTH.format(hours_rows='\n'.join(hours_rows), month=d.strftime('%B')))

            html.extend(['</table>', '</body>'])
            outfile = r'c:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\entities\skattefunn\scripts\html\%s-%s.html' % (skatteproject, user)
            with open(outfile, 'w') as f:
                f.write('\n'.join(html))

if __name__=='__main__':
    go_baby('batch')
    go_baby('realtime')