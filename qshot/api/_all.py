import time, os, sys
RETURN_TYPE = 2
LAZY_EXECUTE = True
REFACTOR = {
    # Deprecated passing SqlA expressions as positional args. Too much magic
    'expressions_as_args': False,

    # Resolve kwargs -ie find(code='blargh')
    'keywords_to_expressions': True,

    # Make sure we know what args are used by find(), and passed to
    # _make_binary_expressions_from_keyword_args()
    'raise_on_unknown_kwargs': True,

    # Fix wrongly formatted single filters - ie ['a','is',1] > [['a','is',1]]
     'fix_un_nested_filters': True
}

##__prnt__ = True
##if __prnt__:
##	tm_TOTAL = time.time()
##	def _print_time(x, tm):
##		print(('{0:<5} ({1:<5}): {2}'.format(str(round(time.time()-tm,3)).rjust(5),
##			                                round(time.time()-tm_TOTAL,3),
##			                                x)))
##		return time.time()
##
##	tm = time.time()

import MySQLdb
##if __prnt__: tm = _print_time('MySQLdb', tm)

import sqlalchemy
##if __prnt__: tm = _print_time('sqlalchemy', tm)

import qshot.sql._sqlalchemy_imports as sqa
##if __prnt__: tm = _print_time('sqlalchemy all', tm)
del(sqlalchemy, sqa, MySQLdb)

if os.getenv('QSHOT_SQLITE'):
	# When creating an SqLite session, the model must be imported BEFORE the
	# session, or tables won't be created correctly
	import qshot.sql.model_sqlite as m
	import qshot.sql.model_sqlite as model

import qshot.sql.session as _session
##if __prnt__: tm = _print_time('sql.session', tm)

import qshot.sql.events as events
##if __prnt__: tm = _print_time('sql.events', tm)

##if __prnt__: import qshot.sql.base as _base
##if __prnt__: tm = _print_time('sql.base', tm)

if not os.getenv('QSHOT_SQLITE'):
	import qshot.sql.model as m
	import qshot.sql.model as model
	from qshot.sql.helpers import print_query, format_query
	##if __prnt__: tm = _print_time('sql.model', tm)

from ._base import *
##if __prnt__: tm = _print_time('api._base', tm)

from . import db
from .db import *
##if __prnt__: tm = _print_time('db', tm)

from .query import *
from . import query
##if __prnt__: tm = _print_time('query', tm)

from . import query_condition
##if __prnt__: tm = _print_time('query_condition', tm)

import qshot.config_tasks as config_tasks
##if __prnt__: tm = _print_time('qshot.config_tasks', tm)


from .find import *
from .find import _gui_find
##if __prnt__: tm = _print_time('find', tm)

from .entitylist_base import Entity, EntityList
from . import entitylist
from .entitylist import *
##if __prnt__: tm = _print_time('entitylist', tm)

from .cache import *
import qshot
if qshot.CUSTOM_COLUMNS:
	from .properties import *
	from . import properties

##if __prnt__: tm = _print_time('cache', tm)

from . import requests
#from requests import *
##if __prnt__: tm = _print_time('requests', tm)

from update import set_column_value, batch_update2, _set_record_value

from . import config2
from . import activity
from . import asset
from . import cache
from . import gallery
from . import movie
from . import note
from . import project
from . import retire
from . import publish
from . import sequence
from . import shot
from . import shotgroup
from . import take
from . import task
from . import update
from . import user
from . import version
#cache.ColumnSchemaCache = properties.ColumnSchemaCache # temphack

from .project import create_project
from .asset import create_asset
from .gallery import create_galleryitem
from .note import create_note
from .sequence import create_sequence
from .shot import create_shot
from .task import create_task
from .user import create_user


##if __prnt__: _print_time('REST OF THE SHIT', tm)
##if __prnt__: print(('Imported api in %s seconds' % round(time.time()-tm_TOTAL, 3)))

os = sys = time = x = AND = OR = NOT = DELETES = api_cache = tm = __prnt__ = 0
del(os, sys, time, x, AND, OR, NOT, DELETES, api_cache, tm, query_condition, __prnt__)


##if __name__=='__main__':
##	print find('Shot',projectname='odd')
##if __name__=='__main__':
##	import qshot.lib.helpers as h
##	print h.wordwrap(' '.join([x for x in sorted(globals().keys()) if not x.startswith('_')]))
####	for x in dir(all):
####		print x
####	import sys
####	print sys.argv
####
####	print find(*sys.argv[1:])