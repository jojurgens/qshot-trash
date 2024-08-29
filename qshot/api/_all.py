from __future__ import absolute_import as _absolute_import

import time, os, sys

if '-api2' in sys.argv  and 'api2' not in __file__:
	import qshot as _qshot
	_qshot.RAISE_HELL('This was meant to be api2')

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

_tm_total = time.time()
__prnt__ = os.getenv('PRINT_IMPORT_API_TIMING')=='1'
if __prnt__:
	def _print_time(x, tm):
		print(
			'    api imports: {time:<5} ({total:<5}): {module}'
			.format(
				time = str(round(time.time()-tm,3)).rjust(5),
				total = round(time.time()-_tm_total,3),
				module = x
			)
		)
		return time.time()

	tm = time.time()

import _qshot_bootstrap
_qshot_bootstrap.CustomImports.sqalchemy()
if __prnt__: tm = _print_time('import sqlalchemy', tm)

if os.getenv('QSHOT_SQLITE'):
	# When creating an SqLite session, the model must be imported BEFORE the
	# session, or tables won't be created correctly
	# 2023-04: Not sure if this is still true, at least it isnt in qshot 4
	import qshot.sql.model_sqlite as m
	import qshot.sql.model_sqlite as model

import qshot.sql.session as _session
##if __prnt__: tm = _print_time('sql.session', tm)

import qshot.sql.events as events
if __prnt__: tm = _print_time('sql.events', tm)

if __prnt__: import qshot.sql.base as _base
if __prnt__: tm = _print_time('sql.base', tm)

if not os.getenv('QSHOT_SQLITE'):
	import qshot.sql.model as m
	import qshot.sql.model as model
	from qshot.sql.helpers import print_query, format_query
if __prnt__: tm = _print_time('sql.model', tm)

from ._base import *
if __prnt__: tm = _print_time('api._base', tm)

from . import db
from .db import *
if __prnt__: tm = _print_time('db', tm)

from .query import *
from . import query
if __prnt__: tm = _print_time('query', tm)

from . import query_condition
if __prnt__: tm = _print_time('query_condition', tm)

import qshot.config.tasks as config_tasks
if __prnt__: tm = _print_time('qshot.config.tasks', tm)


from .find import *
from .find import _gui_find, _gui_find_one, _fnd
if __prnt__: tm = _print_time('find', tm)

from .entitylist_base import Entity, EntityList
from . import entitylist
from .entitylist import *
if __prnt__: tm = _print_time('entitylist', tm)

from .cache import *
import qshot
from .custom_columns import *
from . import custom_columns

if __prnt__: tm = _print_time('cache', tm)

from . import requests
#from requests import *
if __prnt__: tm = _print_time('requests', tm)

from .update import set_column_value, batch_update2, batch_update, _set_record_value

# Moving project.py to subfolder. Deal with outdated pycs
#from importlib.util import cache_from_source as _cache_from_source
_here = os.path.dirname(__file__)
for _wrong_pyc in (
	_here + '/project.pyc',
	_here + '/__pycache__/project.cpython-37.pyc',
	_here + '/__pycache__/project.cpython-311.pyc',
	):
	if os.path.exists(_wrong_pyc):
		print('Deleting outdated pyc: %s' % _wrong_pyc)
		os.remove(_wrong_pyc)
del _here, _wrong_pyc

from . import asset
from . import cache
from . import gallery
from . import movie
from . import note
##from . import project
from . import retire
from . import publish
from . import sequence
from . import shot
from . import slate
from . import take
from . import task
from . import taskwork
from . import taskgroup
from . import update
from . import user
from . import version

from .project import create_project
from .asset import create_asset
from .gallery import create_galleryitem
from .sequence import create_sequence
from .shot import create_shot
from .slate import create_slate
from .take import create_take, update_take
from .user import create_user

# private shortcut functions - makes finding usages easier
from .task import _create_task
from .note import _create_note


if __prnt__:
	_print_time('Rest of the stuff', tm)
if __prnt__ or '-print_imports' in sys.argv:
	print(('Imported api in %s seconds' % round(time.time()-_tm_total, 3)))

os = sys = time = x = AND = OR = NOT = DELETES = api_cache = tm = __prnt__ = 0
del(os, sys, time, x, AND, OR, NOT, DELETES, api_cache, tm, query_condition, __prnt__)