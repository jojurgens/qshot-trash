import datetime as dt
from dateutil.relativedelta import relativedelta

if __name__ == "__main__":
    import sys
    from qshot.apps.qclock.api.queries import taskwork_pivot_query as piv

    piv._test_find_dates()
    # piv.unittest.main()
    sys.exit(0)

import qshot
from qshot import api, Path
from qshot.qsix import map2
from qshot import loggers
from qshot.apps.qclock.config import columnkeys as _
from ...api import _sqlite_check

if qshot.TYPE_CHECKING:
    import sqlalchemy

LOG = loggers.getLogger(__name__)


TASKGROUP_PIVOT_QUERY = (
    Path(Path(__file__).parent, "taskwork_pivot_query.sql").read().strip()
)


if qshot.database_config().sqlite:
    TASKGROUP_PIVOT_QUERY = TASKGROUP_PIVOT_QUERY.replace("IF", "IIF")

from qshot.sql import session
from sqlalchemy.sql import text


def fetch_taskworks_pivot(
        qshot_filters, # type: dict
		year = None, # type: int | None
		month = None,  # type: int | None
		connection = None,  # type: sqlalchemy.engine.base.Connection | None
	    engine = None, # type: sqlalchemy.engine.Engine | None
	    close = True,
        api2 = False
	):
    """
    Fetches task works pivot data based on the provided filters.

    Args:
    `qshot_filters` (dict):
            Filters to be applied to the query.
    `year` (int):
            Year for the query. This is extracted from the filters if not provided.
    `month` (int):
            Month for the query. This is extracted from the filters if not provided.
    `connection` (sqlalchemy.engine.base.Connection, optional):
            Database connection to use (default: None).
    `engine` (sqlalchemy.engine.Engine, optional):
            Database engine to use (default: None).
    `close` (bool, optional):
            Whether to close the connection after execution (default: True).

    Returns:
            list: List of dicts
    """
    # type: (...) -> list[dict]
    from qshot.apps.qclock.api.taskworks import _is_missing_comment

    # Temp hack for hours page
    if not qshot_filters:
        qshot_filters = {
            "conditions": [{
                "conditions": [[
                        "date", "larger_or_equal",
                        dt.date.today() - relativedelta(day=1),
                    ],[
                        "date","smaller_or_equal",
                        dt.date.today() + relativedelta(day=31),
                    ]
                ],
                "operator": "all",
                },
                ["hours", "larger", 0],
                ["hours", "is_not", None],
                ["user_id", "is", qshot.LoggedInUser.id],
            ],
            "operator": "all",
        }

    if qshot.database_config().sqlite:
        _sqlite_check()  # Raise an exception if SQLite version is < 3.32.0

    # Find the date condition in order to extract year and month if not provided
    if not year:
        dates = find_dates(qshot_filters)
        if dates:
            year = dates[0].year
            month = dates[0].month
        else:
            year = dt.datetime.now().year
            month = dt.datetime.now().month

    querystr_orig = TASKGROUP_PIVOT_QUERY.format(year=year, month=month)

    if qshot_filters:
        # QClock only passes specific parameters, while we need to use full
        # QShot API filters for the TaskWork page. Since we're using a custom
        # SQL query here, rather than one created using QShot API and SqlAlchemy,
        # what we'll do is we build a standard api.QuerySet object that uses the
        # qshot filters, and format that as a string. We then chop off everything
        # before the WHERE clause in that standard query, then glue it together
        # with our custom query. Hackballz horror, but it works!

        # Get the standard QShot api query, that uses the passed `qshot_filters`
        querystr = querystr_orig.split("WHERE")[0]
        api_querystr = api.find(
            "TaskWork", qshot_filters, query_name="fetch_taskworks_pivot", api2=api2
        )._queryset.format_query()

        # Combine end of standard query with our custom query
        clauses_hack = api_querystr.split("WHERE ")[-1].split("ORDER BY")[0]
        querystr = (
            "{querystr} /*api_query*/\nWHERE  {clauses_hack}"
            " GROUP BY TaskWork.task_id, TaskWork.user_id"
            " ORDER BY TaskWork.code DESC".format(**locals())
        )
    else:
        querystr = querystr_orig.format(**locals())

    # Print the modified query for debugging
    ##print1 = "\nAND".join(querystr.split("AND"))
    ##print2 = "\nGROUP BY".join(print1.split("GROUP BY"))
    ##print(print2)

    # If no connection is specified, get one from SqlAlchemy
    if connection is None:
        if engine is None:
            engine = session.get_engine()
        connection = engine.connect()  # type: sqlalchemy.engine.base.Connection
    close = False

    resultset = connection.execute(text(querystr))  # type: ignore
    result = resultset.fetchall()
    result = map2(dict, result)

    if close:
        connection.close()

    for row in result:
        # Add extra data required by gui
        row.update({
            "entity_type": "TaskWorkPivot",
            _.tpiv_year: year,
            _.tpiv_month: month,
            #"taskgroup_id": row["id"],
            "_hello": "we323hd",
        })
        if row['total'] is None:
            row['total'] = 0
        days = row['total'] / 7.5

        row['total_days'] = str(round(days, 1))
        if row['total_days'].endswith('.0'):
            row['total_days'] = row['total_days'].split('.')[0]
        row['total_days'] += ' d'

        row['total'] = str(round(row['total'], 1))
        if row['total'].endswith('.0'):
            row['total'] = row['total'].split('.')[0]
        row['total'] += ' h'

        row[_.tpiv_dates] = {}
        for day in map(str, range(1, 32)):
            if row[day]:
                row[day] = round(float(row[day]), 2)
            else:
                row[day] = 0
            try:
                date = dt.date(year, month, int(day))
                datestr = date.strftime("%y-%m-%d")

                daydict = row[_.tpiv_dates][datestr] = {
                    'id':      row.pop('%s_id' % day),
                    'date':    date,
                    'hours':   row[day],
                    'comment': row.pop('%s_comment' % day),
                    'status':  row.pop('%s_status' % day),
                    'hello': 'ieieiedi',
                    'taskgroup.number': row['taskgroup.number']
                }
                daydict[_.tw_comment_missing_auto] =  _is_missing_comment(daydict)

            except ValueError:
                # Probably invalid date - I don't care
                pass

        statuses = [
            day['status'] for day in row[_.tpiv_dates].values() if day['id']
        ]
        if statuses and len(set(statuses))==1:
            row['status'] = statuses[0]
        else:
            row['status'] = ''

        for k, v in row.copy().items():
            if '.' in k:
                group, key = k.split('.')
                row.setdefault(group, {})
                row[group][key] = v
        row['user']['code'] = row['user']['shortname']
    return result


def find_dates(dictionary):
    def is_valid_date(date_string):
        # Custom date validation logic
        # Adjust it based on the date format you expect
        try:
            dt.datetime.strptime(date_string, "%Y-%m-%d %H:%M:%S")
            return True
        except ValueError:
            return False

    def _find_dates(data):
        dates = []
        dictionary = data if isinstance(data, dict) else None
        list_ = data if isinstance(data, (list, tuple)) else None

        if dictionary:
            for key, value in dictionary.items():
                if isinstance(value, str) and is_valid_date(value):
                    dates.append(value)
                elif isinstance(value, (dict, list)):
                    dates.extend(_find_dates(value))

        elif list_:
            for item in list_:
                if isinstance(item, (dt.date, dt.datetime)):
                    dates.append(item.strftime("%Y-%m-%d %H:%M:%S"))
                if isinstance(item, str) and is_valid_date(item):
                    dates.append(item)
                elif isinstance(item, (dict, list)):
                    dates.extend(_find_dates(item))

        return dates

    dates = _find_dates(dictionary)
    return sorted([dt.datetime.strptime(date, "%Y-%m-%d %H:%M:%S") for date in dates])


def _test_find_dates():
    qshot_filters = {
        "conditions": {
            "conditions": [{
                    "conditions": [
                        ["date", "larger_or_equal", "2023-03-01 00:00:00"],
                        ["date", "smaller_or_equal", "2023-03-31 23:59:59"],
                    ]
                },
                {
                    "conditions": [["username", "is", ["Jo"]]],
                },
                {
                    "conditions": [["hours", "larger", 0], ["hours", "is_not", None]],
                    "operator": "all",
                },
                ["date", "larger_or_equal", "1975-03-01 00:00:00"],
            ]
        }
    }

    dates = find_dates(qshot_filters)
    datestrs = [date.strftime("1975-03-01") for date in dates]
    assert datestrs == ["1975-03-01", "1975-03-01", "1975-03-01"]
