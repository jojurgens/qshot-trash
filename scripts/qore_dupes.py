from __future__ import print_function
import sys, time
import datetime as dt
from qshot.qsix import raw_input
sys.path.append(r'C:\qvisten_pipeline\qshot\qshot-master')
from qshot.apps.qclock.api.filemaker import execute_fm_query


NOW = dt.datetime.now()

QUERY = """SELECT
    COUNT(*)            AS count,
    empl.shortname      AS employee,
    hr.project_name     AS projectname,
    hr.activity_name    AS `activity_name`,
    hr.activity_label   AS `activity_label`,
    hr.activity_number  AS `activity_number`,
    hr.sheet_employee_id   AS `employee_id`
FROM `qa_hours` AS hr
    LEFT JOIN `qa_employees_safe` AS empl ON  empl.id = hr.sheet_employee_id
    LEFT JOIN `qa_activities`     AS ac   ON  ac.id = hr.sheet_activity_id
WHERE hr.`sheet_year`=%i
AND hr.`sheet_month`=%i
GROUP BY hr.sheet_employee_id, ac.id
HAVING COUNT(*)>1""" % (NOW.year, 10)

rows = execute_fm_query(QUERY)
if not rows:
    print('Found no duplicates')
else:
    import qshot.lib.prettytable
    headers = ('count employee projectname activity_name activity_label'
               ' activity_number employee_id').split(' ')
    for row in rows:
        row['activity_label'] = row['activity_label'].split('\n')[0].split('\r')[0]
    table = qshot.lib.prettytable.main(headers, rows)
    print(table)
    raw_input('\n')