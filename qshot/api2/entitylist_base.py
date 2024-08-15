from __future__ import absolute_import as _absolute_import
from qshot.qsix import basestring, UserList, long, unicode
__all__ = ['Entity','EntityList']

import os, sys, time
import warnings

if '-api2' in sys.argv and 'api2' not in __file__:
	from qshot.api import WrongApi
	raise WrongApi('Wrong api')

import qshot as _qshot
#from qshot import API_MOVE_RELATIONS as MOVE_RELATIONS

from qshot import constants as c
from qshot.sql.config import TABLES_JOIN as _TABLES_JOIN
import qshot.sql.model as m
import qshot.sql.helpers as _sqh
from qshot.sql.schema import SCHEMA as _SCHEMA
import qshot.config.tasks as config_tasks
from qshot.core.exceptions import QueryError
from . import db as _db
from . import cache as _api_cache
from ._base import _REFACTOR, Operators as op
from . import entity_relations

_AUTO_EXECUTE = True
_DISABLE_MAGIC_METHODS = False
_WINGDB_ACTIVE = os.getenv('WINGDB_ACTIVE') # avoid grief with Wing debugger when calling len on EntityList
RELX = _qshot.RELX


class Entity(entity_relations.EntityRelations):
	_call_counter = 0
	def __init__(self, data=None):
		self.__class__._call_counter += 1
		self.DATA = data or {}
		self.DICT = self.__dict__

		self._schema = _SCHEMA[self.entity_type]

		# self.NAME is just a helper property
		if self.entity_type=='SchemaColumnDefault':
			# SchemaColumnDefault has no `code` column. Shouldnt all?
			name_template = '{column_name} ({projectname}/{id})'
		elif 'projectname' in data.keys():
			name_template = u'{code} ({projectname}/{id})'
		else:
			name_template = u'{code}/{id}'
		self.__dict__['NAME'] = name_template.format(**data)

		self.__dict__['_HASH'] = _qshot._entity_hash(data)

		# Compatibility hack so we don't have to check if something is
		# an Entity or SqlAlchemy record all the time:
		self.__dict__['__tablename__'] = self.entity_type

	def __setitem__(self, key, value):
		if _qshot.debug.MM_PRINT: print('Entity.__setitem__', key)
		setattr(self, key, value)

	def __getitem__(self, key):
		##if _qshot.debug.MM_PRINT:
		##	print('%s.__getitem__(%s)' % (self.__repr__(), key))
		if key in self.DATA:
			return self.DATA[key]
		elif key in self.__dict__:
			return self.__dict__[key]
		else:
			return getattr(self, key)

	if not _DISABLE_MAGIC_METHODS:
		def __repr__(self, columns=None):
			# fixme: Use _encode_str() helper
			# fixme: This is pretty much the same code as on qshot.sql.model.
			#        Extract to function and use in both places
			data = self.DATA
			table = m.TABLES[self.entity_type]

			classname = self.__class__.__name__
			if classname=='Entity':
				# Some unknown type with no actual entity class defined. Not very likely
				classname = 'Entity (%s)' % self.entity_type

			try:
				if getattr(table, 'Meta') and getattr(table.Meta, 'rep2r_str'):
					text = table.Meta.repr_str.format(
						classname=classname, **data
					)
					if sys.version_info.major==3:
						return text
					else:
						return text.encode(errors='replace')
			except:
				pass

			try:
				columns = columns or getattr(m.TABLES[self.entity_type], '__repr_columns__', None)

				if not columns:
					if hasattr(self, 'code') and hasattr(self, 'projectname'):
						columns = [['projectname', 'code']]
					elif hasattr(self, 'code'):
						columns = [['code']]
				if 'id' not in columns:
					columns.append('id')

				if columns and isinstance(columns[0], (list, tuple)):
					# Combine several columns into one string
					# For example on Task: [['projectname', 'code', 'usernames', 'status']]
					# becomes Task('myMovie/task_name/username/status', id=123)

					# We do this in order to get a more readable repr where it's easier
					# to tell exactly which record we're dealing with - for example by
					# including projectname on shots, assets,  etc.
					# Only the id argument actually gets used if using the repr string
					# to re-initialize a record
					v = '/'.join([data[subcolumn] for subcolumn in columns[0]])

					# Define the repr string
					text = (
				        "{cls}('{combined_columns}'"
				        .format(
				            cls = self.__class__.__name__,
				            combined_columns = '/'.join([
				                data[subcolumn] for subcolumn in columns[0]
				            ])
				        )
				    )
					if len(columns) > 1:
						# subsequent columns are shown as foo='bar' etc
						column_entries = []
						for col in columns[1:]:
							assert isinstance(col, basestring)
							v = data[col]
							if isinstance(v, basestring):
								v = "'%s'" % v
							column_entries.append('%s=%s' % (col, v))

						# Convert column_entries list to string, handle py2 issues
						try:
							column_str = str(', %s)' % (', '.join(column_entries)))
						except:
							column_str = ', %s)' % (', '.join(column_entries)).encode(errors='replace')

						text += column_str

					# Close and cleanup repr string
					if not text.endswith(')'):
						text += ')'
					if text.endswith(", )"):
						text = text[:-4] + ')'
					return text

				else:
					return (
						"{cls}(code='{code}', id={id}"
						.format(cls=self.__class__.__name__, code=code, id =self.id)
					)

			except:
				# Something went wrong. Possibly, record hasnt been fully created
				# and committed yet, so some properties haven't been set
				return "{cls}(id={id})".format(
			        cls = self.__class__.__name__,
			        id = data.get('id')
			    )
		__str__ = lambda slf: slf.__repr__()

		def __contains__(self, key):
			##if _qshot.debug.MM_PRINT: print('Entity.__contains__')
			##if self._magic_method_debug:
			##	print('Entity.__contains__ %s' % (key in self.DATA))
			return key in self.DATA # breakpoint 2018-09-19

		def __iter__(self):
			if _qshot.debug.MM_PRINT: print('Entity.__iter__')
			for k in sorted(self.DATA.keys()):
				yield (k, self.DATA[k])

		def __eq__(self, other):
			"""
			Entity instances are considered to be equal if they are of same type and
			have the same id. They don't need to be the *same* instance, and so may hold
			different data, depending on what has been fetched from database.
			"""
			# Entity.index() requires this
			##_qshot.RAISE_HELL('Entity.__eq__')
			if not isinstance(other, self.__class__):
				return False
			return self.entity_type == other.entity_type\
			       and self.DATA['id'] == other.DATA['id']


	def update(self, data):
		"""
		Similar to dict.update(). Be careful when using this - it does no
		validation or anything."""
		if _qshot.__version__.startswith('4'):
			self.DATA.update(data)
		else:
			self.__dict__.update(data)
	_update_data = lambda slf, data: slf.update(data)

	def keys(self):
		"""Dict-like method (Python 2 style). Returns list of keys"""
		return sorted(self.DATA.keys())

	def items(self):
		"""Dict-like method (Python 2 style). Yields pairs of keys and values"""
		for k,v in self:
			yield (k, v)

	def copy(self):
		data = self.DATA.copy()
		entity = self.__class__(data)
		return entity

	def extract(self, depth=0, pop=None): # pragma: no cover
		_qshot.RAISE_HELL('Entity.extract')
		def do_extract(data, depth, pop=None):
			if hasattr(data, '__dict__'):
				data = data.__dict__.copy()

			pop = pop or []
			pop2 = pop + ['NAME', 'DICT', '_UPDATES', '_KoLuMnS', '_meta', '_ID',
			              '_UnKn0Wn_bOogErs', '__tablename__', '_overrides']
			for k in pop2:
				data.pop(k, None)

			for k, v in data.items():
				if isinstance(v, (Entity, EntityList)):
					if depth > 0:
						del(data[k])
					else:
						if k.startswith('_'):
							data[k[1:]] = v.extract(depth+1, pop=pop)
							del(data[k])
						else:
							data[k] = v.extract(depth+1, pop=pop)
				elif hasattr(v, '__dict__') or isinstance(v, dict):
					data[k] = do_extract(v, depth+1, pop=pop)
			return data

		# totally failed attempt:
		"""

			if hasattr(data, '__dict__'):
				data2 = data.__dict__#.copy()
			else:
				data2 = data.copy()

			pop = (pop or []) + [
			    '_UPDATES', '_HASH', 'DATA', '_schema',
			    # probably long gone:
			    'NAME', 'DICT', '_UPDATES', '_KoLuMnS', '_meta', '_ID',
			    '_UnKn0Wn_bOogErs', '__tablename__', '_overrides'
			]
##			for k in pop:
##				data2.pop(k, None)
			data2 = {}
			for k, v in data.items():
				if k in pop:
					continue
				if isinstance(v, (Entity, EntityList)):
					if depth > 0:
						continue
					else:
						#if k.startswith('_'):
						#	data2[k[1:]] = v.extract(depth+1, pop=pop)
						#	del data2[k]
						#else:
						data2[k] = v.extract(depth+1, pop=pop)
				elif hasattr(v, '__dict__') or isinstance(v, dict):
					try:
						data2[k] = do_extract(v, depth+1, pop=pop)
					except:
						data2[k] = v # whatevva
				else:
					data2[k] = v
			return data2
		"""
		data = do_extract(self, depth, pop)
		return data


	def get(self, key, default=_qshot.NULL):
		# todo: move most of this up to __getattr__
		# fixme: Should default be None, since that is how dict.get works?
		##if key == 'tasks' and 'tasks' not in self.__dict__:# and hasattr(self, 'tasks') and callable(self.tasks):
		##	key = '_tasks'
		##_qshot.RAISE_HELL('Entity.get')
		if key=='ID':
			from qshot.sql.base import _set_id
			# hmmm... isnt this set somewhere else already?
			self.__dict__['ID'] = _set_id(self.entity_type, self.__dict__)
			return self.ID

		if key in self.DATA:
			return self.DATA[key]
		elif hasattr(self, key):
			return getattr(self, key)
		elif default != _qshot.NULL:
			return default
		elif key=='note_count':
			warnings.warn('Missing note_count')
			return None
		else:
			raise KeyError(key)

	_UPDATES = {}
	def setattr(self, column, value, commit=False, compare=None, float_precision=5):
		"""
		Sets given ``column`` to ``value``. Changes are not saved to the
		database until ``commit()`` is called.

		If ``compare``, the passed value is checked against the current value (on
		the entity instance - not in the database) and the change is ignored if the
		value is the same.

		When comparing values, float numbers are rounded to the number of decimals
		specified by ``float_precision``.
		"""
		# TODO: TimeZone date compare
		entity_key = (self.entity_type, self.DATA['id'])
		if compare:
			if float_precision and isinstance(value, float) and isinstance(self.DATA[column], float):
				if round(value, float_precision) == round(self.DATA[column],float_precision):
					return False
			if compare and value==self.DATA[column]:
				return False
		self._UPDATES.setdefault(entity_key, {'entity_type': self.entity_type,
		                                      'id': self.DATA['id'],})

		# if isinstance(value, EntityList) and len(value)==0: ...
		# - Value is an empty entitylist, so maybe we should just set set attr to empty list
		#   But I guess there's a chanse user wants to add entities to the entitylist before
		#   committing, so let's just keep things as they are, and eal with it when committing

		self._UPDATES[entity_key][column] = value
		self.DATA[column] = value
		if compare:
			return True

	def add_tag(self, tag):
		_qshot.RAISE_HELL('Entity.add_tag')
		tags = self.tagstr.split(c.TAG_SEPARATOR)
		if tag not in tags:
			tags.append(tag)
			self.setattr('tagstr', c.TAG_SEPARATOR.join(tags))
		return tags

	@classmethod
	def commit(self, events=None,
	           callback = None,
	           **secret_debug_arguments):
		"""
		Commits changes to *all* entities of all types, that have been modified with ``setattr``
		"""
		if not self._UPDATES:
			warnings.warn('No changes to save')
			return {}
		result = _db.batch_update(list(self._UPDATES.values()),
		                          events = events,
		                          callback = callback,
		                          **secret_debug_arguments)
		self._UPDATES.clear()
		return result

	@property
	def thumbnail(self):
		#_qshot.RAISE_HELL('Entity.thumbnail')
		if '_thumbnail_decoded' not in self.__dict__:
			if '_thumbnail' not in self.DATA:
				return {}
			if self._thumbnail:
				import qshot.thumbnail
				self._thumbnail_decoded = \
				    qshot.thumbnail.extract_thumbnail(self._thumbnail) # thumb-json-2021
			else:
				self._thumbnail_decoded = {}
		return self._thumbnail_decoded

	def thumbnail_path(self, size=None):
		_qshot.RAISE_HELL('Entity.thumbnail_path')
		thm = self.thumbnail
		if thm:
			return thm['thumbnail_path']
		else:
			from qshot import icons2
			return str(icons2.gui.transparent)
		return ''

class _List_BaseClass(object):

	#def __repr__(self):
	#	return self.repr(_MAX_REPR_LIST_LENGTH)
	def __lt__(self, other): return self.data <  self.__cast(other)
	def __le__(self, other): return self.data <= self.__cast(other)
	def __eq__(self, other): return self.data == self.__cast(other)
	def __ne__(self, other): return self.data != self.__cast(other)
	def __gt__(self, other): return self.data >  self.__cast(other)
	def __ge__(self, other): return self.data >= self.__cast(other)

	def __cast(self, other):
		if isinstance(other, (_List_BaseClass, UserList)):
			return other.data
		else:
			return other

	def __cmp__(self, other):
		#_qshot.RAISE_HELL('Use __eq__, not __cmp__ for FUCKS sake!')
		return cmp(self.data, self.__cast(other))

	__hash__ = None # Mutable sequence, so not hashable
	def __contains__(self, item):
		return item in self.data
	def __getitem__(self, i): return self.data[i]

	def _type_check(self, other):
		if isinstance(other, (list,set,tuple)):
			for x in other:
				self._type_check(x)
		else:
			if self.entity_type != other['entity_type']:
				raise TypeError(('Cannot add entities of type %s to an EntityList '
				                 'of type %s') % (other.entity_type, self.entity_type))

	def append(self, item):
		self._type_check(item)
		self.data.append(item)

	def insert(self, i, item):
		self._type_check(item)
		self.data.insert(i, item)

	def sort(self, *args, **kwds):
		self.data.sort(*args, **kwds)

	def extend(self, other):
		# todo: use self._type_check; match with append
		if isinstance(other, UserList):
			other = other.data
		if any([not isinstance(x, Entity) for x in other]):
			raise TypeError('Can only add instances of Entity to EntityList')
		if any([x.entity_type != self.entity_type for x in other]):
			raise TypeError('Cannot add entities of type %s to an EntityList of type %s')
		self.data.extend(other)

# ****************************************************************************#
#                                   -                                         #
# ****************************************************************************#

if _qshot.debug.API_ITER_FIX:
	class _EntityListBase(entity_relations.EntityListRelations):
		pass
else:
	class _EntityListBase(_List_BaseClass, entity_relations.EntityListRelations):
		pass

class EntityList(_EntityListBase):
	entity_type = None
	_repr_columns = ['id', 'code', 'projectname', 'updated_at']

	def __init__(self,
	             queryset = None,
	             initial_args = None,
	             columns = None,
	             load_id = None,
	             _timing = None,
	             auto_execute = _AUTO_EXECUTE,
	             map_entity = None,
	             empty = False):
		if empty:
			# FixMe: We need to set self._queryset, _config, _timing etc here
			# This has never broken before, but with autofetch_custom_columns
			# enabled, it does fail
			self._empty = True
			for k in ['_connection', '_config', 'entity_type', '_queryset',
			          '_records', '_timing', '_raw',
			          '_fetched_children']:
				self.__dict__[k] = None
			return
		self._empty = False
		self.__class__._call_counter +=1

		self._queryset = queryset
		if queryset is not None: # bug: using 'if queryset' calls __len__
			assert self._queryset.__class__.__name__ == 'QuerySet'
			self.entity_type = self._queryset._entity_type
		else:
			self.entity_type = self.__class__.__name__.replace('List','')
			if self.entity_type == 'Entity':
				self.entity_type = None

		if map_entity is None:
			if _REFACTOR.die_on_map_entity:
				_qshot.RAISE_HELL('map_entity is None')
			map_entity = True
		self._config = {
		    'initial_args': initial_args,
		    'auto_execute': auto_execute,
		    'load_id': load_id,
		    'map_entity': map_entity
		}
		self._timing = _timing or {}

		self._raw = None
		self._connection = None
		self._fetched_children = {}

		# Tried to auto-fetch custom columns, but ran into a few issues that
		# will need to be resolved in the next release
		if (self.entity_type in m._HAS_CUSTOM_COLUMNS
		    and _qshot.debug.autofetch_custom_columns):
			assert c.CUSTOM_COLUMNS # ide helper
			self.fetch_custom_columns()

		self.DICT = self.__dict__

	def _cleanup_(func):
		_qshot.RAISE_HELL('EntityList._cleanup')
		def wrapper(selfie, *args, **kw):
			if getattr(selfie, '_expired', False):
				raise Exception('Expired')
			res = func(selfie, *args, **kw)
			selfie._data = None
			selfie._raw = None
			#selfie._count = None
			return res
		return wrapper

	def __repr__(self, max_length=400):
		if self._raw is None:
			return "<%s at %s>" % (self.__class__.__name__, hex(id(self)))
		txt = []
		for x in self:
			try:
				txt.append(x.code)
			except:
				txt.append(str(type(x)))
			if len(', '.join(txt)) > max_length:
				txt.append('... (trunctated)')
				break

		txt = ', '.join(txt).replace(', ...', ' ...')
		return '%s:  %s>' % (self._repr_object()[:-1],  txt)

	def _repr_object(self, html=False):
		text = ('{RELX}{name} ({count} items) at {address}{suffix}'\
		        .format(RELX = '&lt;'if html else '<',
		                suffix = '&gt;'if html else '>',
		                name = self.__class__.__name__,
		                address = hex(id(self)).upper().replace('X', 'x'),
		                count = len(self)))
		return text

	def __getitem__(self, key):
		if _qshot.debug.MM_PRINT: print('EntityList.__getitem__', key)
		if isinstance(key, int):
			if _qshot.debug.API_GETITEM_FIX or _qshot.debug.API_ITER_FIX:
				if self._raw is None:
					self.execute()
					if not self._raw:
						raise Exception('Nothing found')
			else:
				raw = self._iter_or_len_or_fuck(True)
				if not raw:
					raise Exception('Nothing found')
				return self._raw[key]
		elif _qshot.debug.API_GETITEM_FIX or _qshot.debug.API_ITER_FIX:
			_qshot.RAISE_HELL('__getitem__ called with %s' % key)

		if _qshot.debug.API_GETITEM_FIX or _qshot.debug.API_ITER_FIX:
			return self._raw[key]
		else:
			return getattr(self, key)

	def __slice__(self, key):
		if _qshot.debug.MM_PRINT: print('EntityList.__slice__', key)
		if isinstance(key, int):
			return self._iter_or_len_or_fuck(True)[key]
		else:
			raise AttributeError(key)

	def __nonzero__(self):
		if self._raw is None:
			if self._empty:
				return 0
			else:
				if _WINGDB_ACTIVE:
					print('Calling __nonezero__ while Wing is active')
				self.execute()
		return len(self._raw)

	def __len__(self, _unittest_hack=False):
		if self._raw is None:
			if self._empty:
				return 0
			if _unittest_hack:
				# Execute query, even if this is running in WingIDE
				self.execute()
			elif _WINGDB_ACTIVE:
				if os.getenv('RUNNING_UNITTEST'):
					print('__len__ called - execute query')
					self.execute()
				else:
					# WingDB may call len in order to display length of list in
					# This is very bad for EntityList, as it will fire off execute()
					# prematurely while debugging in Wing
					# FixMe: Test how this works with PyCharm, Visual Studio/Code etc
					print('wing called __len__')
					return 0
			else:
				# Assuming that we're calling len explicitely here.
				# Execute query and do the rest of the magic
				print('__len__ called - execute query')
				self.execute()
		return len(self._raw)

	def _listcount(self):
		# Using this instead of len(entitylist) a few places in the gui code.
		# Stupid workaround for various WingIde problems (see above)
		return self.__len__(_unittest_hack=True)

	def __iter__(self):
		if _qshot.debug.MM_PRINT: print('__iter__')
		if _qshot.debug.API_ITER_FIX:
			if self._raw is None:
				self.execute()
		else:
			# executes lazy queries automatically when called
			self._iter_or_len_or_fuck(True)
		return iter(self._raw)

	iteritems = __iter__

	def _html(self, header='', footer='',
	          columns=None, append_columns=None, insert_columns=None):
		"""Pretty print html of EntityList children in Jupyter"""
		import qshot.lib.ipython_helpers as ipy
		return ipy.entitylist_html(self, header, footer, columns,
								   append_columns, insert_columns)

	def extract(self, depth=0, pop=None):
		return [x.extract(depth=depth, pop=pop) for x in self]

	if not _qshot.debug.API_ITER_FIX:
		def _iter_or_len_or_fuck(self, force=False):
			if self._raw is None:
				if not force and not self._config['auto_execute']:
					raise QueryError('Query has not been executed (api.LAZY_EXECUTE)')
				if getattr(self, '_expired', None):
					raise QueryError('Query has expired')
				self.execute()
			return self._raw

	def print_query(self, pretty=True, separator=''):
		if self._queryset is None:
			qshot.RAISE_HELL('Query has expired')
			return
		self._queryset.print_query(pretty, separator)

	def format_query(self, *args, **kwargs):
		return self._queryset.format_query(*args, **kwargs)

	def __execute(): pass

	def execute(self, session=None, connection=None,
	            raw_result=False, return_cursor=False, map_entity=None,
	            querystring = '', **xx):
		"""
		Compile a ``QuerySet`` to a standard Sql SELECT statement and execute it.
		This is significantly faster than using SqlAlchemy.

		By default, a new connection is opened and closed for each query.
		You can save a small amount of time (usually less than a tenth of a second)
		by passing a previosly used connection. If ``connection`` isn't None, it
		will not be closed, and you have to close it yourself (CHECK THIS)

		This method uses MySQLdb unless an SqlALchemy ``session`` instance is passed.
		Presumably that is faster, but we might need to test that a bit more.

		The result is mapped to the relevant ``Entity`` class and added to self,
		unless ``raw_result`` is True, in which case we return a list of dicts,
		with no further magic processing - or if ``return_cursor`` is True, in
		which case the original database cursor is returned untouched.
		"""
		self._errorcheck()
		if 'expire' in xx:
			_qshot.RAISE_HELL('expire')

		tm = time.time()
		if not querystring:
			querystring = _sqh.format_query(self._queryset.query, pretty=False)
		tm = time.time()-tm

		connection = _db.ConnectionWrapper(connection = connection,
		                                   session = session,
		                                   _timing=self._timing)
		result = connection.execute(querystring, return_cursor=return_cursor,
		                            query_name = xx.get('query_name', self._queryset._query_name))
		self._timing['execute']['format_query'] = tm

		if raw_result or return_cursor:
			return result

		self._querystring, self._connection = querystring, connection
		self._dicts_to_entities(result)

		return self

	def execute_raw(self, query_name='', session=None, connection=None, return_result_only=True):
		"""
		Execute query without any funky magic - just return dicts,
		not entity instances, and don't add any custom data to result."""
		query = self._queryset.query

		querystring = _sqh.format_query(query, pretty=False)

		connection = _db.ConnectionWrapper(connection = connection,
										   session = session,
										   _timing=self._timing)

		result = connection._execute_query(querystring,
										   query_name = query_name or self._queryset._query_name)

		if _qshot._SQLA_PARAMETRIC:

			# One big scary experiment

			from sqlalchemy.dialects import mysql
			from qshot.sql.helpers import _sq_exe

			# compile the SQLAlchemy query.statement into an SQL string
			statement = query.statement.compile() # (dialect=mysql.dialect())

			# the parameters used in the compiled SQL statement, if any
			params = statement.params

			# hack burger
			querystr = str(statement).replace('"', '')

			if params:
				for key in params:
					# Replace the placeholder [POSTCOMPILE_key] in the SQL statement with
					# the actual parameter name preceeded by a colon, which is the syntax
					# for parameterized queries in SQLAlchemy.
					postcompile_str = '([POSTCOMPILE_%s])' % key
					querystr = querystr.replace(postcompile_str, ':'+key)

			if 'JOIN Asset ON Assetfile.asset_id = Asset.id' in querystr:
				# This query is known to not work with parametric queries
				pass
			else:
				try:
					result2 = _sq_exe(querystr, params=params)
					if result:
						key = 'id' if 'id' in result[0] else list(result[0].keys())[0]
						assert sorted([x[key] for x in result]) \
							   == sorted([x[key] for x in result2])
					print("Parametric happiness")
				except:
					print('Parametric FAIL', str(querystr))


		if return_result_only:
			return result
		return querystring, connection, result

	def _add_more_data(self, row):
		data = {}
		return data

	def _dicts_to_entities(self, data, map_entity=None, debug_doobidoobie='dict'):
		"""
		If `map_entity` is True, create an Entity object for each database row.
		Otherwise, the rows will remain as dicts.

		Casting to Entity is the default behaviour, except in Qshot gui. Creating
		entity instances for thousands of rows takes a liottle bit of time, so
		it may help to disable it when things need to be really fast.
		"""
		##		if self.entity_type not in ('Project', 'Candidate', 'CustomColumn')\
		map_entity = map_entity or self._config['map_entity']
		project_cache = {
		    None: (None, '')
		}
		for row in data:
			extra_data = self._add_more_data(row)
			if debug_doobidoobie=='dict':
				row.update(extra_data)
				assert isinstance(row, dict)
			else:
				row.__dict__.update(extra_data)
				assert not isinstance(row, dict)
			row['entity_type'] = self.entity_type
		tm = time.time()

		if debug_doobidoobie in ('set_relationship_attr', 'merge_parents_children'):
			# Let's take this slow
			assert all([isinstance(x, Entity) for x in data])
			self._raw_db_data = None
			self._raw = data
			self._queryset = 'nothing-'+debug_doobidoobie
		else:
			self._raw_db_data = data # we don't really need this any longer
			data_copies = [x.copy() for x in data]
			entities = []
			if self.__entity_class__ and map_entity is True:
				for i, x in enumerate(data_copies):
					if not isinstance(x, self.__entity_class__):
						entity = self.__entity_class__(x)
						entities.append(entity)
			else:
				entities = data_copies
			self._raw = entities[:]
			self._entities = self._raw
			self._inject_project(self._raw, project_cache)

		self._timing['init entities'] = round(time.time()-tm, 3)
		return self
		 # 3.5filters> Removed a  lot of crap here

	def _inject_project(self, rows, project_cache):
		tm = time.time()
		for row in self._raw:
			# Avoid using column setters/getters while doing this
			rowdata = row.DATA if isinstance(row, Entity) else row
			tables_with_project = [table.__tablename__.lower()
			                       for table in m._PROJECTABLE]
			if self.entity_type.lower() in tables_with_project\
			   and self.entity_type != 'CustomColumn':
				project_id = rowdata.get('project_id')
				if project_id is None:
					rowdata['project'] = None
				else:
					if project_id not in project_cache:
						if project_id:
							project_cache[project_id] = \
								_api_cache.ProjectCache.get(project_id)
					rowdata['project'] = project_cache[project_id]
					if rowdata['project'] and 'projectname' not in rowdata:
						rowdata['projectname'] = rowdata['project']['code']
		self._timing['projectcache'] = time.time()-tm

	def fetch_custom_columns(self, all_entities=False):
		if self._listcount() and self.entity_type in m._HAS_CUSTOM_COLUMNS:
			from . import custom_columns
			custom_columns.fetch_custom_columns(self, all_entities=all_entities)

	def sort_by(self, keys=None, data=None, in_place=True): # raw only
		# Currently only used by LinkedTasksTab.loadPanel , and unchanged since 2015
		data = data or self._raw
		if not data:
			return
		if isinstance(keys, basestring):
			what = [keys]
		entity_type = [e['entity_type'] for e in data][0]

		data_sorted = []
		for x in data:
			entry_sortkey = []
			for key in keys:
				if entity_type=='Version' and key=='link':
					link_name_hack = x['code'][:13]
					entry_sortkey.append(link_name_hack)
				elif entity_type=='Task' and key=='link':
					if x['link_type'] == 'Shot':
						entry_sortkey.append(x['code'][:13])
					elif x['link_type'] == 'Sequence':
						entry_sortkey.append(x['code'][:6])
					elif x['link_type'] == 'Asset':
						entry_sortkey.append(x['code'].lower())
				elif not x[key]:
					entry_sortkey.append('999999999')
				else:
					if key == 'step':
						if x['entity_type']=='Task':
							link_type = x['link_type']
						elif x['entity_type']=='Version':
							link_type = self._get_version_linktype(x)

							if x['projectname'] and 'solan' in x['projectname']:
								if x['step'] == 'animatic':
									entry_sortkey = ['z99999'+x['code']]
								else:
									# hack hack hack
									steps = {'animatic':19, 'shoot':3,'resize':5,
									         'denoise':7,'cleanup':8, 'comp':9,
									         '':666, None:666}
									entry_sortkey.append('%09d' % steps[x['step']])
								continue
						else:
							raise QueryError('link')

						step = config_tasks.STEPS3[link_type].get(x['step'])

						if step:
							entry_sortkey.append('%09d' % step.weight)
						else:
							entry_sortkey.append('999999999')
					else:
						if isinstance(x[key], (int,long)):
							entry_sortkey.append('%09d' % x[key])
						elif isinstance(x[key], float):
							raise TypeError('float')
						else:
							entry_sortkey.append(unicode(x[key]))

			data_sorted.append([unicode(entry_sortkey), x])

		data_sorted = sorted(data_sorted, key=lambda x: x[0])

		result = []
		for key, entry in data_sorted:
			result.append(entry)
			sortColumn = 'defaultSortColumn' if _qshot._QGRID_SORTING else 'SORT_FIELD'
			entry['SORT_FIELD'] = key

		if in_place:
			self._raw = result
		self._magic_sort = keys
		return result

	def _get_version_linktype(self, x):
		if x['take_id']:
			link_type = 'Take'
		elif x['shot_id']:
			link_type = 'Shot'
		else:
			raise FilterError('link_type')
		return link_type

	def _errorcheck(self):
		if not self._queryset:
			if self._empty:
				return
			else:
				_qshot.RAISE_HELL('Not supposed to happen')
		"""
		joinedload = self._queryset.args.get('joinedload')
		if joinedload==_qshot._NO_VALUE:
			raise Exception("self._queryset.args['joinedload'] = _qshot._NO_VALUE")
		if joinedload:
			raise QueryError('Queries that have joinedload can only be executed through SqlALchemy')
		"""
	# diff anchor - silly helper methods
	@property
	def codes(self):
		return [ent.DATA['code'] for ent in self]

	@property
	def ids(self):
		return [int(ent.DATA['id']) for ent in self]


