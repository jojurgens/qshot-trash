# pyright: reportPossiblyUnboundVariable=true
# pyright: reportUnusedImport=false
from __future__ import absolute_import

import time, os, sys

if '-api2' in sys.argv  and 'api2' not in __file__:
	import qshot as _qshot
	_qshot.RAISE_HELL('This was meant to be api2')

_tm_total = time.time()
__prnt__ = os.getenv('PRINT_IMPORT_API_TIMING')=='1'
if __prnt__:
	def _print_time(x, _tm):
		print(
			'    api imports: {time:<5} ({total:<5}): {module}'
			.format(
				time = str(round(time.time()-_tm,3)).rjust(5),
				total = round(time.time()-_tm_total,3),
				module = x
			)
		)
		return time.time()
	_tm = time.time()

import _qshot_bootstrap
_qshot_bootstrap.CustomImports.sqalchemy()
if __prnt__: _tm = _print_time('import sqlalchemy', _tm)

if os.getenv('QSHOT_SQLITE'):
	# When creating an SqLite session, the model must be imported BEFORE the
	# session, or tables won't be created correctly
	# 2023-04: Not sure if this is still true, at least it isnt in qshot 4
	import qshot.sql.model_sqlite as m
	import qshot.sql.model_sqlite as model
import qshot.sql.events as events
if __prnt__: _tm = _print_time('sql.events', _tm)

if __prnt__: import qshot.sql.base as _base
if __prnt__: _tm = _print_time('sql.base', _tm)

import qshot.sql.model as m
import qshot.sql.model as model
from qshot.sql.helpers import print_query, format_query
if __prnt__: _tm = _print_time('sql.model', _tm)


# ......................................................................................
import qshot as _qshot
if _qshot._API2 and 'api2' not in __file__:
	_qshot.RAISE_HELL('FUCK this mess')
if not _qshot._API2 and 'api2' in __file__:
	_qshot.RAISE_HELL('FUCK this mess')

from ._base import *
if __prnt__: _tm = _print_time('api._base', _tm)

from . import db
from .db import *
if __prnt__: _tm = _print_time('db', _tm)

from .query import *
from . import query
if __prnt__: _tm = _print_time('query', _tm)

from . import query_condition
if __prnt__: _tm = _print_time('query_condition', _tm)
import qshot.config.tasks as config_tasks
if __prnt__: _tm = _print_time('qshot.config.tasks', _tm)


from .find import *
from .find import _gui_find, _gui_find_one, _fnd

if __prnt__: _tm = _print_time('find', _tm)

from .entitylist_base import Entity, EntityList
from . import entitylist
from .entitylist import *
if __prnt__: _tm = _print_time('entitylist', _tm)

from .cache import *
import qshot
from .custom_columns import *
from . import custom_columns

if __prnt__: _tm = _print_time('cache', _tm)

from . import requests
#from requests import *
if __prnt__: _tm = _print_time('requests', _tm)

from .update import set_column_value, batch_update, _set_record_value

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

from . import _base
from . import asset
from . import cache
from . import computer
from . import config
from . import config2
from .create import create
from . import custom_columns
from . import db
from . import duplicate
from . import entity_relations
from . import entitylist
from . import entitylist_base
#from . import find
from . import gallery
from . import mail
from . import mail_templates
from . import movie
from . import note
from . import project
from . import publish
from . import query
from . import query_condition
from . import query_custom
from . import query_debug
#from . import query_debug_validate_conditions
from . import query_helpers
from . import requests
#from . import rest
from . import retire
##from . import scratch
from . import sequence
from . import shot
from . import slate
from . import sm_setup
from . import software
from . import take
from . import task
from . import taskgroup
from . import taskwork
from . import taskwork_approval
from . import update
from . import user
from . import validators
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
	_print_time('Rest of the stuff', _tm)
if __prnt__ or '-print_imports' in sys.argv:
	print(('Imported api in %s seconds' % round(time.time()-_tm_total, 3)))

os = sys = time = x = AND = OR = NOT = DELETES = api_cache = _tm = __prnt__ = 0
del(os, sys, time, x, AND, OR, NOT, DELETES, api_cache, _tm, query_condition, __prnt__)
