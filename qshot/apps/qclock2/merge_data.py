##def merge_data(week, user):
##    if
##
import qshot.lib.helpers as h
import datetime
##today = datetime.datetime.today()
##today.isocalendar()[1]
##
##days_in_week = h.days_in_week()
###(datetime.date(2022, 5, 2), datetime.date(2022, 5, 8))
from qshot.apps.qclock import qore_readers

WEEK = 18 # split over 2 moths, so using for testing

def get_fm_week(user_fm, week):
    week_start = h.days_in_week(2022, week)[0]
    dates = [week_start + datetime.timedelta(days=d) for d in range(7)]

    ##import datetime
    ##theday = datetime.date.today()
    ##weekday = theday.isoweekday()
    ### The start of the week
    ##start = theday - datetime.timedelta(days=weekday)
    ### build a simple range
    ##dates = [start + datetime.timedelta(days=d) for d in range(7)]

    ##h.days_in_week(2022, 13)
    ##week_start, week_end = (datetime.date(2022, 3, 28), datetime.date(2022, 4, 3))
    if dates[0].month == dates[6].month:
        month = dates[0].month
    else:
        month = [dates[0].month, dates[6].month]

    ##conditions = [['sheet_employee_id', 'is', 375],
    ##              ['sheet_year', 'is', 2022]] # Qore will be dead by the time we reach 2023, so dont bother with years

    filters = {
        'conditions': [
            {'_hello': u'basjepung',
             'conditions': [['sheet_employee_id', 'is', 375],
                            ['sheet_year', 'is', 2022],
                            ['sheet_month', 'is', month],
                            ],

             # fix if week split over several months
             'operator': 'all'}]}
    fm_hours = qore_readers.normalize_hours_NEW(filters, qshot_activities=True,
                                                filter_dates=dates)
    for hr in fm_hours:
        hr['entity_type'] = 'qclock'
        hr['daystr'] = hr['date'].strftime('%a').lower()
    got_dates = sorted(set([hr['date'] for hr in fm_hours]))
    return fm_hours

from qshot import api, constants as c
def shitBallzsBanana(user, week):
    shitshaker = get_fm_week(user['fm'], week)
    rows = {}
    default_row = {day: 0 for day in ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun')}
    default_row.update({
        '_thumbnail': None,
        'type': 'Qore Activity',
        'entity_type': c.QCLOCK_DATA,
        'fetched': datetime.datetime.now()
    })
    for hr in shitshaker:
        rows.setdefault(hr['fm'], default_row.copy())
        rows[hr['fm']].update(hr)
        rows[hr['fm']].update({
            hr['daystr']: float(hr['hours'] or 0),
            'id': hr['fm']
            })


    #qshit = api.find('TaskWork', fm=376)
    #qshit
    return rows.values()