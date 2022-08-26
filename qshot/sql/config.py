_DEPARTMENT_ROLES = True

TABLES_JOIN = {}
"""Populated by qshot.sql.helpers.setup_many_to_many()"""

FLASK_SQA_HACK = False

EXCEPTION_CALLBACK = None
"""
Very hacky way of showing sessions errors in Qshot gui.
This is set to a callable by Qshot's gui
"""

USE_SESSION_ERROR_CALLBACK = True

CATCH_SQL_COMMIT_ERRORS = False

CONNECTION_POOLING = True
"""Impose a limit on the number of open connections"""

AUTO_REPLACE_SESSION = True

##CHECK_CONNECTION_BEFORE_QUERY = False
##"""Hack to test for broken SQL connections before executing a query."""


MAX_ALLOWED_SESSION_AGE = 60 * 30
"""Seconds between each automatic session recycle"""

_SESSION_TIMES_CONNECTED = 0
# Value increased on each connect by session.init()

_SESSION_COUNT = 0
# Value increased by helpers._sq_exe/execute_query()


PRINT_SESSION_ID = False

LAZYLOAD = {
    #'Shot.tasks': 'select',

    'Shot.media': 'select',
    'Media.shot': 'select',

    'Version.media': 'select',
    'Media.version': 'select',

    'Shot.versions': 'select',
    'Version.shot': 'subquery',

    'Take.versions': 'select',
    'Version.take': 'select',

    'Sequence.versions': 'select',
    'Version.sequence': 'select',
}