# -*- coding: utf-8-*-
"""
SQLAlchemy Base Classes and Mixins for QShot
============================================

This module provides foundational classes and mixins for building SQLAlchemy ORM models in the QShot system, which is similar to Shotgun/Shotgrid and Ftrack. It includes base classes with common methods and properties, exception classes, and mixins for linking models to projects, sequences, shots, and thumbnails.

Classes
-------

- :class:`RequiredFieldMissing` - Exception raised when a required field is missing.
- :class:`Base` - Base class for all ORM models, providing common methods and properties.
- :class:`EntityBase` - Inherits from :class:`Base`; includes standard columns like `code`, `created_by`, `retired`, etc.
- :class:`ProjectLink_mixin` - Mixin for entities linked to projects, adding `project_id` and `project` attributes.
- :class:`SequenceLink_mixin` - Mixin for entities linked to sequences, adding `sequence_id` and `sequence` attributes.
- :class:`ShotLink_mixin` - Mixin for entities linked to shots, adding `shot_id` and `shot` attributes.
- :class:`Thumbnail_mixin` - Mixin for entities with thumbnails, handling JSON fields for thumbnails.

Functions
---------

- :func:`get_engine` - Initialize and return a SQLAlchemy engine.
- :func:`init` - Initialize the SQLAlchemy session and engine.
- :func:`setup_session` - Set up the global SQLAlchemy session.
- :func:`setup_sqlite_session` - Set up a SQLite session for testing purposes.

Usage
-----

The module defines base classes and mixins that are used to build SQLAlchemy models for the QShot system. Here are some sample classes that use these base classes:

.. code-block:: python

    class User(DeclarativeBase):
        __tablename__ = 'User'
        # ... fields and relationships ...

    class Project(EntityBase, DeclarativeBase, Thumbnail_mixin):
        __tablename__ = 'Project'
        # ... fields and relationships ...

    class Task(EntityBase, DeclarativeBase, ProjectLink_mixin, Thumbnail_mixin):
        __tablename__ = 'Task'
        # ... fields and relationships ...

    class Asset(DeclarativeBase):
        __tablename__ = 'Asset'
        # ... fields and relationships ...

    class Sequence(DeclarativeBase):
        __tablename__ = 'Sequence'
        # ... fields and relationships ...

    class Shot(DeclarativeBase):
        __tablename__ = 'Shot'
        # ... fields and relationships ...

Dependencies
------------

- `SQLAlchemy <https://www.sqlalchemy.org/>`_
- `qshot` library (specific to the QShot system)

"""

from __future__ import print_function, absolute_import
import six
from qshot.qsix import basestring, unicode, long

__all__ = ['RequiredFieldMissing', 'Base', 'EntityBase', 'ProjectLink_mixin',
           'SequenceLink_mixin', 'ShotLink_mixin', 'Thumbnail_mixin']

import os, time, sys
import warnings
import datetime as dt

from . import _sqlalchemy_imports as sq # This needs to be imported BEFORE any SqlAlchemy stuff because Maya
from sqlalchemy.orm.collections import InstrumentedList

import qshot
from qshot import Path # type: ignore
from qshot.core.exceptions import ArgumentError
import qshot.config
import qshot.lib.helpers as h
from qshot import loggers

from .helpers import _capitalize as cap
from . import helpers as sqh
from . import config

if qshot.TYPE_CHECKING:
	import sqlalchemy.orm.decl_api
	import datetime
	from .model import User, Project, Shot
	from typing import Dict, Union, Any
	import sqlalchemy.orm.query
	from sqlalchemy.orm.properties import ColumnProperty
	from sqlalchemy.orm.relationships import RelationshipProperty


DeclarativeBase = sq.declarative_base() # type: sqlalchemy.orm.decl_api.Base # type: ignore

_RAISE_ON_UNKNOWN_COLUMNS = qshot.DEV2022

class RequiredFieldMissing(Exception):
	"""
    Exception raised when attempting to commit a record with required values not set
    (usually `project` and `code`).

    Attributes:
        message (str): Explanation of the error.
	"""
	pass

### ------------------------------------------------------------------------------


class Base(object):
	"""
    The base class for all ORM models, providing common methods and properties.

    Attributes:
        __tablename__ (str): The name of the database table.
        _log (Logger): Logger instance for logging messages.
        _session (Session): SQLAlchemy session instance.
        EXCEPTION_CALLBACK (callable): Callback function for exceptions.
        _force_project (bool): Flag for backward compatibility.

	When a Base subclass is inited, it is created but not added to session until
	user chooses to do so::

	   >>> project = Project('foo')
	   project
	   Project(code='foo', id=None)
	   >>> project.add_tp_session(commit=TRue)
	   >>> project
	   Project(code='foo', id=123)


	If passed an id upon initialization, the corresponding record is fetched from
	the database instead of a new one being created: ::

	   >>> Project(id=123)
	   Project(code='foo', id=123)

	"""
	__tablename__ = ''

	_log = loggers.getLogger('qshot.api.sql.model')
	_session = None
	EXCEPTION_CALLBACK = None
	_force_project = None # maya backwards compatibility hack
	#                     # pretty sure we no longer need this

	def __new__(cls, *args, **kwargs):
		"""
        Overrides object creation to fetch existing records if an `id` is provided.
		"""
		if kwargs.get('id'):
			if kwargs['id'] == -666:
				# Invalid id value. used by unittests
				return object.__new__(cls)
			return cls.find_one(cls.id==kwargs['id'])
		else:
			return object.__new__(cls)

	def __init__(self, add_to_session=False, **kwargs):
		"""
        Initializes the instance with provided keyword arguments.

        Args:
            add_to_session (bool): Whether to add the instance to the session.
            **kwargs: Column values for initialization.

        Raises:
            ArgumentError: If `code` is not set.
		"""
		self._log.nag('')

		if kwargs.get('id'):
			# Fetcjing existig record, so othing more to do here
			return

		columns = self.columns()
		self.DATA = self.__dict__

		# Set code first, to avoid problems with `RequiredFieldMissing`
		# being raised by `before_insert` event
		if 'code' in kwargs:
			if self.code:
				qshot.RAISE_HELL('code already set')
			self.code = kwargs['code']
		else:
			raise qshot.exc.ArgumentError('Code not set')

		# auto set auditing columns
		# maybe move this to insert event?
		if 'created_at' in columns and not self.created_at:
			self.created_at = dt.datetime.now()

		if 'retired' in columns and self.retired is None:
			# Why? Are we missing default column value in some places maybe?
			self.retired = 0

		if ('created_by_str' in columns
			and not self.created_by_str
			and not os.getenv('DONT_SET_USER')):
			self.created_by_str = qshot.LoggedInUser.name

		for k, v in kwargs.items():
			if k not in columns:
				qshot.RAISE_HELL("'%s' is not a column on %s table" % (k, self.__tablename__))
			if v is None:
				continue
			# sq.Column config for each entry passed as named argument
			# Note that sq.backref attrs are not included
			column = columns.get(k)
			if column is not None and column.info.get('join'):
				self._set_joined_attr(k, v)
			else:
				setattr(self, k, v)
		if add_to_session:
			self.add_to_session()

	def _set_joined_attr(self, key, value):
		"""
        Sets joined attributes, handling relationships.

        Args:
            key (str): Attribute name.
            value: Attribute value.
		"""
		qshot.RAISE_HELL('okay this is used')
		columns = self.columns().get(key)
		if isinstance(value, (list, tuple)):
			if not value:
				setattr(self, key, None)
				return
			join_str = columns[key].info['join']
			join_list = []
			for i, linked_entity in enumerate(value):
				if not isinstance(linked_entity, basestring):
					join_list.append(unicode(linked_entity))
				else:
					join_list.append(linked_entity)

				setattr(self, key, join_str.join(join_list))
		else:
			setattr(self, key, value)

	def __getitem__(self, key):
		return getattr(self, key)

	def __setitem__(self, key, value):
		column = self.columns().get(key)
		if column is not None and column.info.get('join'):
			self._set_joined_attr(key, value)
		else:
			setattr(self, key, value)

	def get(self, key, default=None):
		"""
        Dict-like way of safely getting column values without firing any requests.

        Args:
            key (str): Attribute name.
            default: Default value if attribute is not found.

        Returns:
            Any: Attribute value or default.
		"""
		'''Safely get relatives *without* firing any requests'''
		return self.__dict__.get(key, default)

	@sq.orm.reconstructor
	def init_on_load(self):
		"""
        Reconstructs the instance after it has been loaded from the database.
		"""
		self.DATA = self.__dict__

	@property
	def entity_type(self):
		"""Returns the entity type, which is the `self.__tablename__` value."""
		return self.__tablename__


	def serialize(self, simplify_relations=True, extract_thumbnails=True):
		"""
        **Very bad code:** Serializes the object to a dictionary containing no SQLAlchemy classes.
        This should be safe for pickling and deepcopy. Use this rather than the older and crappier extract() method. It's still crappy thoughh.

        Args:
            simplify_relations (bool): Whether to simplify related objects to hashes.
            extract_thumbnails (bool): Whether to extract thumbnails.

        Returns:
            dict: Serialized data.
		"""
		import qshot # type: ignore
		args = {k: v for k, v in locals().copy().items() if k!='self'}
		columns = self.columns()
		# ERROR: Version.render_passes > str
		#        slate > shot > slates

		data = {'entity_type': self.__tablename__}

		for k, value in self.__dict__.items():
			if k not in columns:
				continue
			if k=='notes' and self.notes:
				 # why this? Possibly to avoid infinite recursion on something
				data['notes'] = [n.extract() for n in self.notes]

			if isinstance(value, InstrumentedList):
				if simplify_relations:
					data[k] = _make_hashdict(value)
				else:
					data[k] = [linked_record.extract(**args) for linked_record in value]
			elif isinstance(value, DeclarativeBase):
				if simplify_relations:
					data[k] = _make_hashdict(value)
				else:
					data[k] = value.extract(**args)
			elif isinstance(value, long) and not qshot._PY3:
				data[k] = int(value)
			else:
				data[k] = value

		if '_thumbnail' in data and extract_thumbnails:
			import qshot.thumbnail
			data['thumbnail'] = qshot.thumbnail.extract_thumbnail(data, sql=True)
			data.pop('_thumbnail')

		if '_note_count' in data:
			# fixme: Other json columns
			if data['_note_count']:
				data['note_count'] = sqh.json_decode(data['_note_count'], force_json=True)
			else:
				data['note_count'] = {}
			del data['_note_count']

		#if custom_columns:
		#	import qshot.api.db as db
		#	db.inject_custom_columns([self])
		return data

	def extract(self, extract_thumbnails=True, simplified=False, custom_columns=False):
		# type: (...) -> dict
		"""
        **Very bad code:** Extracts all data to a dictionary containing no SQLAlchemy classes.

        Args:
            extract_thumbnails (bool): Whether to extract thumbnails.
            simplified (bool): Whether to simplify related objects to hashes.
            custom_columns (bool): Whether to include custom columns.

        Returns:
            dict: Extracted data.
		"""
		# ERROR: Version.render_passes > str
		#        slate > shot > slates
		import qshot # type: ignore
		qshot._entity_hash(self)
		data = {'id': self.id, 'entity_type': self.__tablename__.capitalize()}

		keys = sorted(self.__dict__.keys())
		for k in keys:
			if k=='notes' and self.notes:
				data['notes'] = [n.extract() for n in self.notes]
			if isinstance(self.__dict__[k], InstrumentedList):
				#prinxt 'A', k
				data[k] = []
				for linked_entity in self.__dict__[k]:
					linked_extracted = linked_entity.extract(extract_thumbnails=extract_thumbnails)
					data[k].append(linked_extracted)

			elif k not in ('DATA', '_sa_instance_state', '_cached_data'):
				if isinstance(self.__dict__[k], (int, long)):
					data[k] = int(self.__dict__[k])
				else:
					data[k] = self.__dict__[k]
		del(keys, k)

		if '_thumbnail' in data and extract_thumbnails:
			import qshot.thumbnail
			data['thumbnail'] = qshot.thumbnail.extract_thumbnail(data, sql=True)

		if '_note_count' in data:
			if data['_note_count']:
				data['note_count'] = sqh.json_decode(data['_note_count'],
													 force_json=True)
			else:
				data['note_count'] = {}
			del data['_note_count']

		if 'project' in data \
		   and self.__tablename__ not in ('Candidate', 'Project', 'Renderjob', 'TaskWork', 'Skattefunn'):
			data['project'] = self.project.extract(extract_thumbnails=extract_thumbnails)

		if simplified:
			# Return entity hashes, not whole entity
			for k, v in data.items():
				if isinstance(data[k], dict) and k not in ('_HASH', 'thumbnail'):
					data[k] = data[k]['_HASH']
				elif isinstance(data[k], list):
					data[k] = [x['_HASH'] for x in data[k]]

		if custom_columns:
			import qshot.api.db as db
			db.inject_custom_columns([self])
		return data

	def __session(self): pass

	def _get_session(cls):
		"""
        Retrieves the SQLAlchemy session, initializing it if necessary.

        Returns:
            Session: SQLAlchemy session instance.
		"""
		if not cls._session:
			from . import session
			cls._session = session.SESSION
			msg = 'init session (%s)' % str(cls._session).split(' ')[-1][:-1]
			cls._log.nag(msg, classname=cls.__name__)

		if config.PRINT_SESSION_ID:
			print('session get', unicode(cls._session).split(' ')[-1][:-1])
		return cls._session

	_get_session = classmethod(_get_session)

	class _Session(property):
		def __get__(self, cls, owner):
			return self.fget.__get__(None, owner)()

	session = _Session(_get_session, None) # type: sqlalchemy.orm.session.Session
	"""Property representing the SQLAlchemy session. Imnitializes it if necessary."""

	@classmethod
	def _auto_replace_session(cls):
		"""
        Automatically replaces the session if it is inactive or too old.
		"""
		if qshot.REST_NO_SQLA:
			return
		if cls._session and not cls._session.is_active:
			pass #cls._replace_sessions(caller='query', print_=True)
		elif not config.AUTO_REPLACE_SESSION:
			return

		# OH MY GOD I HOPE THIS WORKS!!!!! 2020-01-22
		if cls._session:
			if not cls._session.is_active:
				sqh.recycle_session('Base._auto_replace_session 2', print_=True)

			# How long has the session been open?
			session_age = (dt.datetime.now() - cls._session._OPENED).seconds
			if session_age > config.MAX_ALLOWED_SESSION_AGE:
				# Database connection has been open longer than what is allowed.
				# Replace with a new one
				print('_auto_replace_session() - session age: %i sec', session_age)
				sqh.recycle_session('Base._auto_replace_session 1', print_=True)

	@classmethod
	def commit(cls,
	           auto_reconnect = True,
	           quiet = False,
	           catch_errors = config.CATCH_SQL_COMMIT_ERRORS,
	           events = None,
	           is_precommit = False):
		"""
        Commits the current transaction to the database with error handling.

        Args:
            auto_reconnect (bool): Whether to automatically reconnect on failure.
            quiet (bool): Suppress exception callbacks.
            catch_errors (bool): Whether to catch and handle commit errors.
            events (bool): Enable or disable events during commit.
            is_precommit (bool): Indicates if this is a pre-commit operation.

        Raises:
            Exception: Reraises exceptions if not caught.
		"""
		if qshot.REST_NO_SQLA:
			qshot.RAISE_HELL('rest')
		cls._auto_replace_session()

		if is_precommit:
			cls._log.nag('[tw save] commit %s' %  cls.__name__)
		else:
			cls._log.nag('[tw save] commit %s' %  cls.__name__)

		if events is not None:
			# Todo: Make sure no events are saved, delete those that have been created?
			from . import events as _events_module
			current_event_state = _events_module.NO_EVENTS2
			events.NO_EVENTS2 = not events

		if hasattr(cls.session, 'DONT_EVEN_THINK_ABOUT_IT'):
			# Cheap hack to make absolutely sure that nothing is committed by
			# accident during debug
			return

		if not catch_errors:
			# Commit right away and deal with errors yourself, instead of trying
			# to keep things alive
			cls.session.commit()
		else:
			try:
				cls.session.commit()
			except Exception as err:
				# Oh darn. Attempt to replace the session so that we can continue
				# running.
				print('session commit error: %s' % repr(err))
				if not quiet \
				   and config.USE_SESSION_ERROR_CALLBACK \
				   and config.EXCEPTION_CALLBACK:
					# Do stuff such as displaying a message box in the gui
					# informing the user that the database got sick
					config.EXCEPTION_CALLBACK('commit', err)

				if auto_reconnect:
					sqh.disaster_recovery(caller='commit')

		if events is not None:
			_events_module.NO_EVENTS2 = current_event_state

	def add_to_session(self, commit=False):
		"""
        Adds the instance to the session.

        Args:
            commit (bool): Whether to commit the session after adding.

        Returns:
            Base: The instance itself.
		"""
		"""Equivalent to doing ``self.session.add(self)``"""
		self.session.add(self)
		if commit:
			self.commit()
		return self

	##@classmethod
	##def _replace_sessions(cls, exception=None, print_=True,
	##                      caller='Base._replace_sessions'):
	##	cls._log.info('')
	##	assert not isinstance(exception, basestring), TypeError
	##	assert isinstance(caller, basestring), TypeError
	##	assert isinstance(print_, bool), TypeError
	##	return sqh.replace_sessions(caller, print_=print_, exception=exception)

	##@classmethod
	##def test_connection(cls):
	##	"""
	##	Hacky way to test for broken SQL connections before executing a query.
	##	We need to ensure that the connection hasn't timed out - which isn't
	##	covered by ``session.is_active()``. This is necessary because Qvisten's
	##	VPN connection is terribly unstable, but may be removed in the future.
	##	"""
	##	try:
	##		cls.session.execute("SHOW PROCESSLIST")
	##	except Exception as err:
	##		# Create a new session. No point committing, since it's - you know - new
	##		sqh.replace_sessions(caller='query>test_connection', exception=err)

	def __query(self): pass

	@classmethod
	def query(cls, *args, **kwargs):
		# type: (...) -> sqlalchemy.orm.query.Query
		"""
        Creates a query object for the class with optional filters and options.

        Args:
            *args: Additional arguments for the query.
            **kwargs: Query options like `defer`, `undefer`, `joinedload`, etc.

        Returns:
            Query: SQLAlchemy query object.

        Raises:
            TypeError: If filter arguments are passed incorrectly.
		"""
		"""
        Args:
            scoped (bool): Use a scoped session.
            defer (list/str): Columns to defer loading.
            undefer (list/str): Columns to undefer loading.
            include_retired (bool): Include retired records.
            joinedload (list/str): Relationships to join eagerly.
            lazyload (list/str): Relationships to load lazily.
            order_by (list/str): Columns to order by.
		"""
		cls._auto_replace_session()

		# assert that user isn't passing filters to query - eg Table.query(Table.id==1)
		if any([isinstance(a, sq.BinaryExpression) for a in args]):
			raise TypeError("Can't pass filter arguments to query.")
		if 'retired' in kwargs and 'include_retired' not in kwargs:
			qshot.RAISE_HELL('include_retired')
			kwargs['include_retired'] = kwargs['retired']

		##elif (qshot.sql.CHECK_CONNECTION_BEFORE_QUERY
		##    and not qshot.database_config().sqlite
		##    and not kwargs.get('scoped')):
		##	cls.test_connection()

		precommit = kwargs.get('precommit', qshot.constants.precommit)
		if precommit and not kwargs.get('scoped'):
			# Use session.commit() before fetching data where you must be certain
			# that you have the latest version of each record.
			# This is currently the default, but should be changed to optional.
			tm = time.time()
			cls._log.nag('Query - precommit', classname=cls.__name__)
			cls.commit(is_precommit=True)

			if time.time()-tm > 1:
				print('SESSION COMMIT TAKING TOO LONG', round(time.time()-tm, 4))
				cls._log.warn('SESSION COMMIT TAKING TOO LONG', round(time.time()-tm, 4))
		else:
			cls._log.nag('Query - no precommit', classname=cls.__name__)

		# convert string args to list
		for k in ('defer', 'undefer', 'joinedload', 'lazyload', 'order_by'):
			if k in kwargs.copy():
				v = kwargs[k]
				if v == -1:
					raise qshot.exc.ArgumentError(k)
				elif 'InstrumentedAttribute' in str(type(v)):
					kwargs[k] = [v]
				elif v == qshot._NO_VALUE:
					raise Exception('v == qshot._NO_VALUE')
				elif v is None or v=='':
					kwargs.pop(k)
				elif not isinstance(kwargs.get(k), (list,tuple)):
					kwargs[k] = [v]

		# create the query
		if args: # passing columns or whatever
			query = cls.session.query(*args) # type: sqlalchemy.orm.query.Query
		else:
			query = cls.session.query(cls) # type: sqlalchemy.orm.query.Query

		if not kwargs.get('include_retired') and hasattr(cls, 'retired'):
			query = query.filter(cls.retired == False)

		if kwargs.get('order_by'):
			order_by = kwargs['order_by']
			if not isinstance(order_by, (list, tuple)):
				order_by = [order_by]
			query = query.order_by(*order_by)

		for wrong, right in (('joined_load','joinedload'), ('lazy_load','lazyload')):
			# can never remember how to write joinedload, lazyload, so just allow both
			if wrong in kwargs:
				if right in kwargs:
					raise ArgumentError("Both versions of argument in use: '%s' and '%s'" % (wrong, right))
				else:
					kwargs[right] = kwargs.pop(wrong)

		for what, function in (('defer', sq.orm.defer),
							   ('undefer', sq.orm.undefer)):
			if kwargs.get(what):
				for value in kwargs[what]:
					query = query.options(function(value))

		for what, function in (('joinedload', sq.orm.joinedload),
							   ('lazyload', sq.orm.lazyload)):
			if kwargs.get(what):
				load_options = kwargs[what]
				if isinstance(load_options, basestring):
					load_options = [load_options]
				for name in load_options:
					# hm, do we have to add one at a time?
					query = query.options(function(name))
		return query

	@classmethod
	def _query_default_order_by(cls, query):
		"""
        Applies a default ordering to the query based on the `code` column.

        Args:
            query (Query): SQLAlchemy query object.

        Returns:
            Query: Ordered query.
		"""
		if hasattr(cls, 'code'):
			return query.order_by(cls.code)
		return query

	@classmethod
	def find(cls, *filters, **query_args):
		"""
        Finds records matching the given filters.

        Args:
            *filters: SQLAlchemy filter expressions.
            **query_args: Additional query arguments like `limit`, `include_retired`.

        Returns:
            list: List of matching records.
		"""
		tm = time.time()
		limit = query_args.pop('limit', None)
		if 'include_retired' in query_args:
			include_retired = query_args.pop('include_retired')
		else:
			include_retired = False
			for expression in filters:
				if expression.left.name=='retired' and expression.right.value in (True, 1):
					include_retired = True
					break

		query = cls.query(
		    include_retired=include_retired,
		    **query_args
		).filter(*filters) # type: sq.orm.query.Query # type: ignore
		query = cls._query_default_order_by(query)

		if limit:
			query = query.limit(limit)
		result = query.all()

		msg = 'SQL Query: Found {count} {table}{s} in {seconds:.2f} seconds'.format(
			count = len(result), table = cls.__tablename__,
		    s = ('', 's')[len(result) > 1], seconds = time.time() - tm
		)
		log = loggers.chooseLevel(cls._log, time.time()-tm, treshold=2)
		log(msg)

		return result

	@classmethod
	def find_by(cls, **kwargs):
		"""
        Finds records matching the given keyword arguments.

        Args:
            **kwargs: Column-value pairs to filter by.

        Returns:
            list: List of matching records.
		"""
		tm = time.time()

		query = cls.query(**kwargs).filter_by(**kwargs)
		query = cls._query_default_order_by(query)
		result = query.all()

		msg = 'SQL Query: Found {count} {table}{s} in {seconds:.2f} seconds'.format(
			count = len(result), table = cls.__tablename__,
		    s = ('', 's')[len(result) > 1], seconds = time.time() - tm
		)
		log = loggers.chooseLevel(cls._log, tm, treshold=2)
		log(msg)
		return result

	@classmethod
	def find_one(cls, *filters, **kwargs):
		"""
        Finds a single record matching the given filters.

        Args:
            *filters: SQLAlchemy filter expressions.
            **kwargs: Additional query arguments.

        Returns:
            Base: The matching record.

        Raises:
            FindOneError: If zero or multiple records are found.
		"""
		try:
			return cls.query(include_retired=True, **kwargs).filter(*filters).one()
		except sq.orm.exc.MultipleResultsFound:
			raise qshot.exc.FindOneError(
				'Found more than one %s matching filters' % cls.__tablename__.lower()
			)
		except Exception as err:
			if str(err)== 'No row was found for one()':
				raise qshot.exc.FindOneError(
					'Could not find any %s matching filters' % cls.__tablename__.lower()
				)
			else:
				six.reraise(*sys.exc_info())


	def __misc(self): pass

	@classmethod
	def columns(class_, relationships=True, columns=True):
		"""
        Returns a dictionary of column names and ColumnProperty instances.

        Args:
            relationships (bool): Include relationship properties.
            columns (bool): Include column properties.

        Returns:
            dict: Dictionary mapping column names to properties.
		"""
		# Can probably find the same using private properties:
		# self.__table__.columns._data / _collection
		# _data.keys() / [k for k, col in columns._collection]
		from sqlalchemy.orm import class_mapper

		result = {}
		for prop in class_mapper(class_).iterate_properties:
			if prop.strategy_wildcard_key == 'relationship':
				if relationships:
					result[prop.key] = prop
			elif prop.strategy_wildcard_key == 'column':
				if columns:
					result[prop.key] = prop
			else:
				raise TypeError(prop.strategy_wildcard_key)
		return result

	@classmethod
	def _instrumented_attributes(class_):
		"""
        Returns a dictionary of instrumented attributes.

        Returns:
            dict: Dictionary mapping attribute names to instrumented attributes.
		"""
		svette = {}
		for k in dir(class_):
			attr = getattr(class_, k)
			if 'InstrumentedAttribute' in str(type(attr)):
				svette[k] = attr
		return svette

	@classmethod
	def _get_column_info(cls, column=None, detailed=False, print_=False):
		"""
        Returns metadata about columns in the table.

        Args:
            column (str): Specific column to get info for.
            detailed (bool): Include detailed information.
            print_ (bool): Print the output instead of returning.

        Returns:
            dict: Column metadata.

		   >>> m.Asset._get_column_info('code')
		   {'name': 'code', 'type': 'String'}
		   ...
		   >>> m.Asset._get_column_info('shots')
		   {'name': 'shots',
		   'primaryjoin': ['Asset.id', 'x_Shot_Asset.Asset_id'],
		   'type': 'many_to_many'}
		   ...
		   >>> m.Asset._get_column_info('shots', detailed=True)
		   {'collection': 'list',
		   'default': None,
		   'many_to_many': True,
		   'name': 'shots',
		   'nullable': False,
		   'primaryjoin': ['Asset.id', 'x_Shot_Asset.Asset_id'],
		   'type': 'RelationshipProperty',
		   'uselist': True}
		"""
		from .util import introspect
		if column:
			data = introspect.get_column_metadata(cls, column, detailed)
		else:
			data = introspect.get_table_metadata(cls, detailed)

		if print_:
			import pprint
			print(pprint.pformat(data))
		else:
			return data

	@classmethod
	def get_column_info_all(cls):
		qshot.RAISE_HELL('[hello there')
		data = {}
		for col in cls.columns():
			data[col] = cls.get_column_info(col)
		return data

	def _validate_int(self, key, set_zero_to_none=False):
		if not value:
			if set_zero_to_none:
				return None
			return 0
		if isinstance(value, basestring):
			value = int(value)
		return value

	def _validate_float(self, value, set_zero_to_none=False):
		if not value:
			if set_zero_to_none:
				return None
			return 0
		if isinstance(value, basestring):
			return float(value.replace(',','.'))
		return value

	def _validate_int(self, value, set_zero_to_none=False):
		"""
        Validates and converts a value to an integer.

        Args:
            value: The value to validate.
            set_zero_to_none (bool): Convert zero to None.

        Returns:
            int or None: Validated integer or None.

        Raises:
            ValueError: If conversion fails.
		"""
		if not value:
			if set_zero_to_none:
				return None
			return 0
		if value=='None': # bug, fix later (happened in Project Details form)
			warnings.warn("int is 'None'")
			if set_zero_to_none:
				return None
			return 0
		if isinstance(value, basestring):
			value = int(value)
		return value

	def _validate_float(self, value, set_zero_to_none=False):
		"""
        Validates and converts a value to a float.

        Args:
            value: The value to validate.
            set_zero_to_none (bool): Convert zero to None.

        Returns:
            float or None: Validated float or None.

        Raises:
            ValueError: If conversion fails.
		"""
		if not value:
			if set_zero_to_none:
				return None
			return 0
		if value=='None': # possible bug, though not seen yet
			warnings.warn("float is 'None'")
			if set_zero_to_none:
				return None
		if isinstance(value, basestring):
			return float(value.replace(',','.'))
		return value


class EntityBase(Base):
	_auto_set_code = True
	_force_project = False

	# The default columns - code, created_by, retired, etc shouldnt really be on
	# this class - as we have some tables, such as Renderjob, that don't need
	# them. Unfortunately, some things are buggy when table class only inherits
	# from DeclarativeBase
	id = sq.Column(sq.Integer, primary_key=True, info={'no_events': True})

	code = sq.Column(
		sq.String(256),
		doc = (
			"String(256) - The entity's name. This is required on all entity types,"
			" and usually must be unique on a per project basis."
			)
		) # type: str

	created_by_str = sq.Column(sq.String(64), nullable=True, info={'no_events': True}) # type: str
	updated_by_str = sq.Column(sq.String(64), nullable=True, info={'no_events': True}) # type: str
	created_at     = sq.Column(sq.DateTime,   nullable=True, info={'no_events': True}) # type: datetime.datetime
	updated_at     = sq.Column(sq.DateTime,   nullable=True, info={'no_events': True}) # type: datetime.datetime
	retired	= sq.Column(sq.Boolean, default=False, server_default='0') # type: bool

	@sq.declared_attr
	def created_by_id(cls):
		return cls._one_to_many__remote_id('created_by', cap('User')) # type: int

	@sq.declared_attr
	def created_by(cls):
		return sq.relationship(cap('User'),
							   primaryjoin = '%s.created_by_id==%s.id' % (cap(cls.__tablename__), cap('User')),
							   post_update = True,
							   uselist=False)

	@sq.declared_attr
	def updated_by_id(cls):
		return cls._one_to_many__remote_id('updated_by', cap('User')) # type: int

	@sq.declared_attr
	def updated_by(cls):
		return sq.relationship(cap('User'),
			primaryjoin = '%s.updated_by_id==%s.id' % (cap(cls.__tablename__), cap('User')),
							   post_update = True, uselist=False)

	@classmethod
	def _one_to_many__remote_id(cls, code, other_side):
		name =  '%s.%s_id' % (cap(cls.__tablename__), code)
		return sq.Column(code+'_id', sq.Integer,
						 sq.ForeignKey(other_side+'.id', use_alter=True,
									   name=name))

	# TODO: EntityBase.__init__ not touched
	def __init__(self, code='', project=None, add_to_session=None, **kwargs):
		if project:
			kwargs['project'] = project
		super(EntityBase, self).__init__(code=code, add_to_session=add_to_session, **kwargs)

	@sq.orm.reconstructor
	def init_on_load(self):
		super(EntityBase, self).init_on_load()
		self.ID = _set_id(self.__tablename__, self.__dict__)

	def __repr__(self, columns=None):
		# fixme: Use _encode_str() helper
		try:
			# Try to convert self.code to string, handle py2 issues
			try:
				code = str(self.code)
			except:
				code = self.code.encode(errors='replace') # py2 pain

			columns = columns or getattr(self, '__repr_columns__', None)
			if not columns and hasattr(self, 'code') and hasattr(self, 'projectname'):
				columns = [['projectname', 'code']]

			if columns and isinstance(columns[0], (list, tuple)):
				# Combine several columns into one string
				# For example on Task: [['projectname', 'code', 'usernames', 'status']]
				# becomes Task('myMovie/task_name/username/status', id=123)

				# We do this in order to get a more readable repr where it's easier
				# to tell exactly which record we're dealing with - for example by
				# including projectname on shots, assets,  etc.
				# Only the id argument actually gets used if using the repr string
				# to re-initialize a record
				v = '/'.join([self[subcolumn] for subcolumn in columns[0]])

				# Define the repr string
				text = (
					"{cls}('{combined_columns}', id={id}"
					.format(
						cls = self.__class__.__name__,
						combined_columns = '/'.join([
							self[subcolumn] for subcolumn in columns[0]
						]),
						id  = self.id
					)
				)
				columns = columns[1:]
			else:
				# Default repr string - eg Task(code='task_name', id=123)
				text = (
					"{cls}(code='{code}', id={id}"
					.format(cls=self.__class__.__name__, code=code, id =self.id)
				)

			if columns:
				column_entries = []
				for col in columns:
					assert isinstance(col, basestring)
					v = self[col]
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
		except:
			# Something went wrong. Possibly, record hasnt been fully created
			# and committed yet, so some properties haven't been set
			return "{cls}(id={id})".format(
				cls = self.__class__.__name__,
				id = getattr(self, 'id', None)
			)
	__str__ = lambda slf: slf.__repr__()

def _set_id(entity_type, data):
	ID = {'type': entity_type, 'id': data['id']}
	if 'code' in data:
		ID['code'] = data['code']
	if 'projectname' in data:
		ID['projectname'] = data['projectname']
	elif 'name' in data:
		ID['name'] = data['name']
	return ID


class ProjectLink_mixin(object):
	'''
	All SqlAlchemy entity classes that are linked to projects inherit this class.

	Adds a ``project_key`` ``sq.ForeignKey`` column to the entity in question, and a
	``project`` property that allows us to access the related project.

	A corresponding ``sq.backref`` field is created on the Project class. For
	example, ``Shot`` will have an attribute named ``project``, and the Project
	class will get a corresponding ``shots`` attribute.

	Note that neither the ``project`` attribute or the ``sq.backref`` ``shots``
	(or similar) exist in the database. They are created magically by SqlAlchemy.

	Additionally, each entity type will have a ``projectname`` attribute, which
	is set automatically when an entity is linked to a project. This is mainly
	to help with doing raw SQL queries without having to do joins. Note that if
	the project itself is renamed, the ``projectname`` values must be updated manually.
	'''
	__tablename__ = '' # stupid PyLance, shut up
	_force_project = True

	projectname = sq.Column(sq.Unicode(64), default=u'') # type: str

	# todo: maybe we should use have corresponding column on project - ie Project.shots <> Shot.project
	# lazy though
	@sq.declared_attr
	def project_id(cls):
		fk = sq.ForeignKey(cap('Project.id'),
                     	   use_alter=True,
						   name='fk_' + cls.__tablename__ + '_project_id')
		return sq.Column('project_id', sq.Integer, fk) # type: int | sqlalchemy.orm.attributes.InstrumentedAttribute

	@sq.declared_attr
	def project(cls):
		tablename = cap(cls.__tablename__)
		return sq.relationship(cap('Project'),
							   primaryjoin = tablename + '.project_id=='+cap('Project.id'),
							   post_update = True, # for project itself
							   uselist = False,
							   #extension = events.ChildrenAttributeExtension(),
							   backref = h.str_plural(tablename.lower())) # type: Project | sqlalchemy.orm.attributes.InstrumentedAttribute

	@sq.orm.validates('project')
	def _validate_project(self, key, project):
		'''sq.validates the given project value'''
		if project in (None, ''):
			if hasattr(self, 'projectname'):
				self.projectname = None
			return None
		if not isinstance(project, EntityBase)\
		   or project.__tablename__ != cap('Project'):
			raise TypeError('project must be an instance of the Project class')
		if hasattr(self, 'projectname'):
			self.projectname = project.code
		#events.set(self, project.id, self.project_id, 'project_id')
		return project


class SequenceLink_mixin(object):
	'''
	All SqlAlchemy entity classes that are linked to sequences (Shot, Version, Take) inherit this class.

	Adds a ``sequence_key`` sq.ForeignKey column to the entity in question, and a
	``sequence`` property that allows us to access the related sequence.

	A corresponding sq.backref field is created on the Sequence class. For example,
	Shot will have an attribute named ``sequence``, and the Sequence class
	will get a corresponding ``shots`` attribute.

	Note that neither the ``sequence`` attribute or the ``sq.backref`` ``shots``
	(or similar) exist in the database. They are created magically by SqlAlchemy.

	Additionally, each entity type will have a ``seqname`` attribute, which
	is set automatically when an entity is linked to a sequence. This is mainly
	to help with doing raw SQL queries without having to do joins. Note that if
	the sequence itself is renamed, the ``seqname`` values must be updated manually.
	'''
	__tablename__ = '' # stupid PyLance, shut up
	_force_sequence = True

	seqname = sq.Column(sq.Unicode(64), nullable=True) # type: str

	@sq.declared_attr
	def sequence_id(cls):
		return sq.Column('sequence_id', sq.Integer,
						 sq.ForeignKey(cap('Sequence.id'), use_alter=True,
									   name='fk_'+cls.__tablename__+'_sequence_id')) # type: int

	@sq.declared_attr
	def sequence(cls):
		tablename = cap(cls.__tablename__)
		return sq.relationship(cap('Sequence'),
							   primaryjoin = tablename + '.sequence_id=='+cap('Sequence.id'),
							   post_update = True, # for sequence itself
							   uselist = False,
							   #extension = events.ChildrenAttributeExtension(),
							   backref = h.str_plural(tablename.lower())) # type: Sequence | sqlalchemy.orm.attributes.InstrumentedAttribute


	@sq.orm.validates('sequence')
	def _validate_sequence(self, key, sequence):
		self._log.debug('')
		if sequence in (None, ''):
			return None
		if not isinstance(sequence, EntityBase) or sequence.__tablename__ != cap('Sequence'):
			raise TypeError('sequence must be an instance of the Sequence class')

		self.seqname = sequence.code
		return sequence


class ShotLink_mixin(object):
	"""Mixin for entitities that have a *single* shot parent, such as versions"""
	__tablename__ = '' # stupid PyLance, shut up

	shotname = sq.Column(sq.Unicode(64), nullable=True)

	@sq.declared_attr
	def shot_id(cls):
		return sq.Column('shot_id', sq.Integer,
						 sq.ForeignKey(cap('Shot.id'), use_alter=True,
									   name='fk_'+cls.__tablename__+'_shot_id')) # type: int

	@sq.declared_attr
	def shot(cls):
		tablename = cap(cls.__tablename__)
		return sq.relationship(cap('Shot'),
							   primaryjoin = tablename + '.shot_id=='+cap('Shot.id'),
							   post_update = True, # for shot itself
							   uselist = False,
							   #extension = events.ChildrenAttributeExtension(),
							   backref = h.str_plural(tablename.lower())
							   ) # type: Shot | sqlalchemy.orm.attributes.InstrumentedAttribute


	@sq.orm.validates('shot')
	def _validate_shot(self, key, shot):
		'''Validates the given shot value'''
		self._log.debug('')
		if shot in (None, ''):
			self.shotname = None
			return None
		if not isinstance(shot, EntityBase) or shot.__tablename__ != cap('Shot'):
			raise TypeError('shot must be an instance of the Shot class')
		self.shotname = shot.code
		return shot

class Thumbnail_mixin(object):
	"""Mixin for entitities that have thumbnails, dealing with various Json issues"""
	_thumbnail     = sq.Column(sq.VARCHAR(2048), info={'no_events': True})
	_thumbnail2    = sq.Column(sq.VARCHAR(2048), info={'no_events': True})

	@sq.orm.validates('_thumbnail')
	def _validate_thumbnail(self, key, value):
		if hasattr(self, '_DONT_VALIDATE_THUMBNAIL1'):
			return value
		self._DONT_VALIDATE_THUMBNAIL1 = True

		self._log.nag('') # type: ignore
		if value in ('', {}, 'None', None):
			self._thumbnail2 = None
			return None

		data = sqh.json_decode(value)
		data.pop('thumbnail', None)
		data.pop('filmstrip', None)

		text = sqh.json_encode(data)

		if not hasattr(self, '_DONT_VALIDATE_THUMBNAIL2'):
			self._thumbnail2 = text

		del self._DONT_VALIDATE_THUMBNAIL1 # type: ignore
		return text

	@sq.orm.validates('_thumbnail2')
	def _validate_thumbnail2(self, key, value):
		if hasattr(self, '_DONT_VALIDATE_THUMBNAIL2'):
			return value
		self._DONT_VALIDATE_THUMBNAIL2 = True
		if not hasattr(self, '_DONT_VALIDATE_THUMBNAIL1'):
			self._thumbnail = value
		del self._DONT_VALIDATE_THUMBNAIL2
		return value

	@property
	def thumbnail(self):
		import qshot.thumbnail
		return qshot.thumbnail.extract_thumbnail(self, sql=True)

	def set_thumbnail(self, data):
		self._thumbnail = data
		return self._thumbnail

def _encode_str(text, quote=False):
	if text is None:
		return None
	if sys.version_info.major==3:
		return "'%s'" % text if quote else text
	else:
		try:
			text2 = text.encode(errors='replace')
			return "'%s'" % text2 if quote else text2
		except:
			return '<FOO>'

def _make_hashdict(record):
	if record.__tablename__ == 'Project':
		return qshot._entity_hash(record, extra_columns=['path_root'])
	else:
		return qshot._entity_hash(record)
