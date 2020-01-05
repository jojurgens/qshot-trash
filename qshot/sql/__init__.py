from __future__ import print_function as _print_function
import os, sys

import _qshot_bootstrap
_qshot_bootstrap.bootstrap_sqalchemy()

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

CHECK_CONNECTION_BEFORE_QUERY = False # qshot._LOCATION != 'oslo'
"""Hack to test for broken SQL connections before executing a query. Usually
this happens because the Qvisten VPN connection is very unstable, so we
don't do it for users at the Oslo studio. """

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

def whore(x): # oh, jurgens...
	return x[0].upper() + x[1:]

def capitalize(x):
	return x[0].upper() + x[1:]

def lowercase(x):
	"""
	Make life easier when switching to PostGres. We will probably prefer to
	switch to lower case table names at that point"""
	return x