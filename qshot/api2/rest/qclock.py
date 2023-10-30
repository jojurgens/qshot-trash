from __future__ import absolute_import
import datetime as dt

if 'api2' in __file_:
    from qshot.api2 import resolve_user
else:
    from qshot.api import resolve_user
    
from qshot.apps.qclock import app, api



def get_week(user, week, hide_empty=True):
    user = resolve_user(user)
    if week in (0, -1., None):
        week = dt.date.today().isocalendar()[1]

    data = api.Api().get_weekview_entries(user, week, hide_empty)

    result = []
    for row in data:
        rowdata = row.__dict__.copy()
        result.append(rowdata)
        #for k in ('fm', '')
        rowdata.pop('user_id')
        rowdata['days'] = {}
        for dayname, day in row['days'].items():
            if isinstance(day, dict):
                day = day.copy()
            else:
                day = day.__dict__.copy()
            rowdata['days'][dayname] = day

            # hacky - gonna refactor original api eventually
            assert row['activity']['id'] == day.pop('activity')['id']
            #assert row['user_id'] == day['user']['id'] # user_idf on row is NOne - why?
            rowdata['user'] = day.pop('user')


    return result
