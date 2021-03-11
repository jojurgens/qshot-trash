# Run qshot.sql.util.create_db to set up a new database
# Start Qshot with these arguments to run a test SQLite version
# -sqlite -create_demo_project

from __future__ import print_function
import os, sys

import _qshot_bootstrap
_qshot_bootstrap.bootstrap_sqalchemy()

# 2021 refactor events party
REFACTOR2021 = True
EVENTS_SEPARATE_SESSION = not REFACTOR2021
EVENTS_SQLITE = REFACTOR2021
SESSION_GET_CONNECTION_ID = not REFACTOR2021
SESSION_AS_LIST = not REFACTOR2021

TABLES_JOIN = {}
"""Filled by qshot.sql.helpers.setup_many_to_many()"""

USE_SESSION_ERROR_CALLBACK = True#not qshot.DEV
CATCH_SQL_COMMIT_ERRORS = False

EXCEPTION_CALLBACK = None
"""Very hacky way of showing sessions errors in Qshot gui"""

FLASK_SQA_HACK = False

AUTO_ADD = True
AUTO_COMMIT = True

CONNECTION_POOLING = True
"""Impose a limit on the number of open connections"""

##CHECK_CONNECTION_BEFORE_QUERY = False
##"""Hack to test for broken SQL connections before executing a query."""


AUTO_REPLACE_SESSION = True

MAX_ALLOWED_SESSION_AGE = 60 * 30
"""Seconds between each automatic session recycle"""
_SESSION_TIMES_CONNECTED = 0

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
def use_sqlite():
	os.environ['QSHOT_SQLITE'] = 'True'

def whore(x): # oh, jurgens...
	return x[0].upper() + x[1:]

def capitalize(x):
	return x[0].upper() + x[1:]

def lowercase(x):
	"""
	Make life easier when switching to PostGres. We will probably prefer to
	switch to lower case table names at that point"""
	return x