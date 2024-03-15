from __future__ import division, absolute_import
from qshot.qsix import basestring, range2

import os
import datetime as dt

from . import _sqlalchemy_imports as sq # This needs to be imported BEFORE any SqlAlchemy stuff because Maya
import sqlalchemy
from sqlalchemy import DECIMAL

import qshot
from qshot.gui.tooltips import COLUMNS as _HELP
from .base import DeclarativeBase, EntityBase
from . import base as _b
from . import events as _events
from . import helpers as sqh

if qshot.TYPE_CHECKING:
	from datetime import datetime, date
	from typing import Any, Optional
	import sqlalchemy.orm
	import sqlalchemy.exc
	import qshot.thumbnail
	from . model import *

_noevents = {'no_events': True}
from .users_projects import User


def _make_column(key, coltype, conf, no_events=False, **kwargs):
	"""
	Create column on a table using various default configs.
	Makes the actual column declarations cleaner, and is more efficient to maintain.
	"""
	# Check if a column with the same name has already been created
	conf.setdefault('created', [])
	if key in conf['created']:
		from qshot.core.exceptions import UniqueNameError
		raise UniqueNameError("A column named '%s' has already been declared" % key)
	else:
		conf['created'].append(key)

	if key in conf.get('docstrings'):
		# Check if there is a docstring for the column in the config and assign it
		kwargs['doc'] = conf['docstrings'][key]
		# Check if SQLAlchemy version is not starting with 0 and set SQL comment as well
		if not sqlalchemy.__version__.startswith('0'):
			kwargs['comment'] = conf['docstrings'][key]

	default_all = conf.get('default_all')
	if 'default' in kwargs:
		if 'server_default' not in kwargs:
			# If `default` value is provided but not `server_default`, set the
			# set `server_default` to be the same as `default`
			kwargs['server_default'] = kwargs['default']

		# Set default values based on config and type if needed
		elif ((default_all or kwargs.get('default_str'))
		      and isinstance(coltype, (sq.String, sq.VARCHAR, sq.Unicode))):
			if isinstance(coltype, sq.Unicode):
				kwargs['default'] = kwargs['server_default'] = u''
			else:
				kwargs['default'] = kwargs['server_default'] = ''
		elif ((default_all or kwargs.get('default_int')) and isinstance(coltype, sq.Integer)):
			kwargs['default'] = kwargs['server_default'] = 0
		elif ((default_all or kwargs.get('default_float')) and isinstance(coltype, sq.Float)):
			kwargs['default'] = kwargs['server_default'] = 0.0
		elif ((default_all or kwargs.get('default_bool')) and isinstance(coltype, sq.Boolean)):
			kwargs['default'] = kwargs['server_default'] = False
		# If column type is neither Date nor DateTime and no default has been set, raise an error
		elif not isinstance(coltype, (sq.Date, sq.DateTime)):
			qshot.RAISE_HELL('foo')

	if no_events:
		kwargs.setdefault('info', {})
		kwargs['info']['no_events'] = True

	# Create and return the actual SQLAlchemy column with the given configuration
	col = sq.Column(key, coltype, **kwargs)
	# Store the creation arguments on the column itself (useful for introspection later) Deprecate?
	col._creation_args = kwargs # type: ignore
	return col


class TaskGroupDefault(EntityBase, DeclarativeBase, _b.Thumbnail_mixin):
	__tablename__ = 'TaskGroupDefault'
	__repr_columns__ = ['category', 'label', 'number']

	class Meta:
		verbose_name = 'NFI account'

	_column_config = {
		'docstrings': {
		   'category':       'NFI category',
		   'category_label': 'Readable NFI category',
           'code':           'NFI code',
		   'label':          'Readable NFI code',
		   'number':         'NFI number',
		   'fm':             'Qore database id',
		   'version':        'NFI accounts version',
	       'qshot_type':     'Required on TaskGroups where related TaskWorks are connected to Qshot tasks',
	       'asset_type':     'Required on TaskGroups where related TaskWorks are connected to Qshot asset tasks',
	       'step':           'Required on TaskGroups where related TaskWorks are connected to Qshot tasks',
		},
		#'default_str': ['category_label', 'label', 'description'],
		'default_all': True,

	}
	_column = lambda k, t, cnf=_column_config, **kwargs: _make_column(k, t, cnf, **kwargs)

	code                = _column('code',            sq.String(128))  # type: str # type: ignore
	label               = _column('label',           sq.String(128))  # type: str # type: ignore
	category            = _column('category',        sq.String(128))  # type: str # type: ignore
	category_number     = _column('category_number', sq.Integer)      # type: int # type: ignore
	category_label      = _column('category_label',  sq.String(128))  # type: str # type: ignore
	number              = _column('number',          sq.Integer)      # type: int # type: ignore
	version             = _column('version',         sq.Integer)      # type: int # type: ignore
	fm                  = _column('fm',              sq.Integer)      # type: int # type: ignore
	description         = _column('description',     sq.String(1024)) # type: str # type: ignore
	qshot_type          = _column('qshot_type',      sq.String(32))   # type: str # type: ignore
	asset_type          = _column('asset_type',      sq.String(64))   # type: str # type: ignore
	step                = _column('step',            sq.String(16))   # type: str # type: ignore
	hidden              = _column('hidden',          sq.Boolean)      # type: bool # type: ignore
	taskgroup_count     = _column('taskgroup_count', sq.Integer)      # type: int # type: ignore

	taskgroups = [] # list[TaskGroup] # type hinting/auto completion helper hack:

class TaskGroup(EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
	"""
	Equivalent to Tidsbanken ProjektLinje
	"""
	__tablename__ = 'TaskGroup'
	class Meta:
		verbose_name = 'activity'
		verbose_name_plural = 'activities'

	_column_config = {
		'docstrings': {
			'fm':                'Filemaker/Qore id',
			'tb':                'Tidsbanken id',
			'category':          'Overrides of TaskGroupDefault.category',
			'category_override': 'DEPRECATE? True if TaskGroupDefault.category has been overriden',
			'code':              'Overrides of TaskGroupDefault.code.',
			'label':             'Overrides of TaskGroupDefault.label',
			'label_override':    'DEPRECATE? True if TaskGroupDefault.label has been overriden',
			'_nfi_number':       'DEPRECATED! Cached TaskGroupDefault/NFI value. Do not use in production',
			#'_fm_number':        'DEPRECATED! NFI number from Qore qa_hours. Debug only',
			'_nfi_category':     'DEPRECATED! Cached TaskGroupDefault/NFI value. Do not use in production',
			'_nfi_name':         'DEPRECATED! Cached TaskGroupDefault/NFI value. Do not use in production',
			'start_date':        None,
			'end_date':          None,
			'ended':             None,
			'sync_status':       'Tidsbanken sync status: ignore, synced, new, updated, error',
			'sync_date':         'Date of last sync with Tidsbanken',
			'qshot_type':        'Entity type. Required on TaskGroups where related TaskWorks are connected to Qshot tasks',
			'asset_type':        'Required on TaskGroups where related TaskWorks are connected to asset tasks',
			'step':              'Required on TaskGroups where related TaskWorks are connected to Qshot tasks',
			'taskwork_count':    'Number of TaskWorks using this TaskGroup',
			'taskwork_total':    'Number of TaskWorks using this TaskGroup',
			'created_by_str':    'Cached username',
			'updated_by_str':    'Cached username',
			'created_at':        None,
			'updated_at':        None,
			'order':             'DEPRECATED! Maybe use for ordering in gui?',
			'billable':          'Some Qore thing. Not sure...',
			'errors':            'Various Qore sync errors',
			'comment':           'Various Qore sync errors',
			'label_override':    None,
			'ended':             None,
			'custom1':           None,
			'custom2':           None,
			'custom3':           None
		},
		'default_all': True
	}
	_column = lambda k, t, cnf=_column_config, **kwargs: _make_column(k, t, cnf, **kwargs)


	fm               = _column('fm',               sq.Integer)         # type: int   # type: ignore
	tb               = _column('tb',               sq.Integer)         # type: int   # type: ignore
	category         = _column('category',         sq.String(128))     # type: str   # type: ignore
	code             = _column('code',             sq.String(128))     # type: str   # type: ignore
	code2            = _column('code2',            sq.String(666))     # type: str   # type: ignore
	label            = _column('label',            sq.String(128))     # type: str   # type: ignore
	_nfi_number      = _column('_nfi_number',      sq.Integer)         # type: int   # type: ignore
	#_fm_number      = _column('_fm_number',       sq.Integer)         # type: int   # type: ignore
	_nfi_category    = _column('_nfi_category',    sq.String(128))     # type: str   # type: ignore
	_nfi_name        = _column('_nfi_name',        sq.String(128))     # type: str   # type: ignore

	# FIXME: date, not datetime:
	start_date       = _column('start_date',       sq.DateTime)        # type: dt.datetime  # type: ignore
	end_date         = _column('end_date',         sq.DateTime)        # type: dt.datetime  # type: ignore

	ended            = _column('ended',            sq.Boolean)         # type: bool  # type: ignore
	sync_status      = _column('sync_status',      sq.String(128))     # type: str   # type: ignore
	sync_date        = _column('sync_date',        sq.DateTime)        # type: dt.datetime  # type: ignore
	qshot_type       = _column('qshot_type',       sq.String(32))      # type: str   # type: ignore
	asset_type       = _column('asset_type',       sq.String(64))      # type: str   # type: ignore
	step             = _column('step',             sq.String(16))      # type: str   # type: ignore
	taskwork_count   = _column('taskwork_count',   sq.Integer)         # type: int   # type: ignore
	taskwork_total   = _column('taskwork_total',   sq.Float)           # type: float # type: ignore
	created_by_str   = _column('created_by_str',   sq.String(64))      # type: str   # type: ignore
	updated_by_str   = _column('updated_by_str',   sq.String(64))      # type: str   # type: ignore
	created_at       = _column('created_at',       sq.DateTime)        # type: dt.datetime  # type: ignore
	updated_at       = _column('updated_at',       sq.DateTime)        # type: dt.datetime  # type: ignore
	order            = _column('order',            sq.Integer)         # type: int   # type: ignore
	billable         = _column('billable',         sq.Integer)         # type: int   # type: ignore

	errors           = _column('errors',           sq.String(2222))    # type: str   # type: ignore
	comment          = _column('comment',          sq.String(2222))    # type: str   # type: ignore
	#category_override=_column('category_override',sq.Boolean)         # type: bool  # type: ignore
	#label_override = _column('label_override',    sq.Boolean)         # type: bool  # type: ignore
	#custom1        = _column('custom1',           sq.Text)            # type: str   # type: ignore
	#custom2        = _column('custom2',           sq.Text)            # type: str   # type: ignore
	#custom3        = _column('custom3',           sq.Text)            # type: str   # type: ignore

	# auto completion hacks -
	# these will be set after class has been declared:
	taskwork          = []                                             # type: list[TaskWork]
	taskgroupdefault  = None                                           # type: TaskGroupDefault | None

	def __repr__(self, columns=None):
		if self.id:
			text = (
				u"TaskGroup('{projectname}/{code}', number={_nfi_number}, id={id})"
				.format(**self.__dict__)
			)
			return _b._encode_str(text)
		else:
			return super(TaskGroup, self).__repr__()
	__str__ = __repr__

sqh.setup_one_to_many(TaskGroupDefault, TaskGroup) # creates taskgroupdefault, taskgroupdefaults_id attrs


class _DUMMY:
	pass
_dummy = _DUMMY()

class Task(_b.EntityBase, DeclarativeBase,
           _b.ProjectLink_mixin,
           _b.Thumbnail_mixin):
	__tablename__ = 'Task'
	__repr_columns__ = [['projectname', 'code', 'usernames', 'status']]

	_column_config = {
	    'docstrings': {
	        'bid_days'    : _HELP.Task.bid_days,
	        'days_adjust' : _HELP.Task.days_adjust,
	        'worked'      : _HELP.Task.worked,
	        'remaining'   : _HELP.Task.remaining
	    },
	    'default_all': True,
		}
	_column = lambda k, t, cnf=_column_config, **kwargs: _make_column(k, t, cnf, **kwargs)


	code              = _column('code',              sq.Unicode(2048))              # type: str
	step              = _column('step',              sq.String(32))                 # type: str
	status            = _column('status',            sq.String(10), default='wtg')  # type: str
	status_changed    = _column('status_changed',    sq.DateTime)                   # type: datetime
	status_changed_by = _column('status_changed_by', sq.String(62), no_events=True) # type: str
	usernames         = _column('usernames',         sq.Unicode(128))               # type: str
	start_date        = _column('start_date',        sq.DateTime)                   # type: datetime
	due_date          = _column('due_date',          sq.DateTime)                   # type: datetime
	bid_days          = _column('bid_days',          sq.Float)                      # type: float
	days_adjust       = _column('days_adjust',       sq.Float)                      # type: float
	worked            = _column('worked',            sq.Float)                      # type: float
	remaining         = _column('remaining',         sq.Float)                      # type: float
	priority          = _column('priority',          sq.Integer)                    # type: int
	link_type         = _column('link_type',         sq.String(32))                 # type: str
	asset_type        = _column('asset_type',        sq.String(32))                 # type: str
	custom_task       = _column('custom_task',       sq.Boolean)                    # type: bool
	master_task       = _column('master_task',       sq.Boolean)                    # type: bool
	comment           = _column('comment',           sq.Unicode(2048))              # type: str
	_note_count       = _column('_note_count',       sq.String(256), no_events=True)# type: str
	tb                = _column('tb',                sq.Integer, no_events=True)    # type: int

	#if _dbconf.db_name.startswith('qshot5'):
	#	_metadata   =_column('_metadata', sq.Text, info={'no_events': True})
	_metadata   = _column('_metadata', sq.VARCHAR(9000), info={'no_events': True})

	# Auto completion hacks - these will be set after class has been declared:
	asset_id = None # type: int
	shot_id = sequence_id = slate_id = taskgroup_id = taskwork_id = asset_id
	asset     = _dummy # type: Asset
	sequence  = _dummy # type: Sequence
	shot      = _dummy # type: Shot
	slate     = _dummy # type: Shot
	notes     = _dummy # type: list[Note]
	taskgroup = _dummy # type: TaskGroup
	taskwork  = _dummy # type: TaskWork
	users     = _dummy # type: list[User]


	def __init__(
	    self,
	    code              = None,  # type str
	    step              = None,  # type: Optional[str]
	    status            = 'wtg', # type: str
	    status_changed    = None,  # type: Optional[datetime]
	    status_changed_by = None,  # type: Optional[str]
	    usernames         = None,  # type: Optional[str]
	    start_date        = None,  # type: Optional[datetime]
	    due_date          = None,  # type: Optional[datetime]
	    bid_days          = None,  # type: Optional[float]
	    days_adjust       = None,  # type: Optional[float]
	    worked            = None,  # type: Optional[float]
	    remaining         = None,  # type: Optional[float]
	    priority          = None,  # type: Optional[int]
	    link_type         = None,  # type: Optional[str]
	    asset_type        = None,  # type: Optional[str]
	    custom_task       = None,  # type: Optional[bool]
	    master_task       = None,  # type: Optional[bool]
	    comment           = None,  # type: Optional[str]
	    _note_count       = None,  # type: Optional[str]
	    tb                = None,  # type: Optional[int]
	    project           = None,  # type: Optional[Project]
	    asset             = None,  # type: Optional[Asset]
	    sequence          = None,  # type: Optional[Sequence]
	    shot              = None,  # type: Optional[Shot]
	    slate             = None,  # type: Optional[Shot]
	    notes             = None,  # type: Optional[list[Note]]
	    taskgroup         = None,  # type: Optional[TaskGroup]
	    taskwork          = None,  # type: Optional[TaskWork]
	    users             = None,  # type: Optional[list[User]]
	    _metadata         = None,  # type: Optional[list[str]]
	    **kwargs
	    ):
		if not users:
			# Looks like default value isnt being set
			usernames = ''
			self._usernames_debug = 'before_insert 0'

		if not link_type:
			# Let's just assume this is a project activity task - so that we avoid
			# errors in QCLock. Need to clean this up later
			link_type = 'Qore'

		kwargs.update({
		    k: v for k, v in locals().items() if k not in ('self', 'kwargs', '__class__')
		})
		super(Task, self).__init__(**kwargs)


	@sq.orm.validates('bid_days', 'days_adjust', 'worked')
	def _set_days(self, key, value):
		# 2017
		value = self._validate_float(value) # print '%s+%s-%s' % (bid_days, days_adjust, worked)
		bid_days    = value if key=='bid_days'    else (self.bid_days or 0)
		days_adjust = value if key=='days_adjust' else (self.days_adjust or 0)
		worked      = value if key=='worked'      else (self.worked or 0)
		self.remaining = (bid_days + days_adjust) - worked # type: ignore
		self._log.nag("Set Task(%s).remaining: %s + %s - %s = %s  (validating %s)"
	              % (self, bid_days, days_adjust, worked, self.remaining, key))
		return value

	@sq.orm.validates('step')
	def _validate_step(self, key, value):
		# 2016
		if value:
			if not isinstance(value, basestring):
				if isinstance(value, dict):
					value = value['code']
				elif hasattr(value, 'code'):
					value = value.code # type: ignore
				else:
					raise TypeError('step - expected string')
			value = value.lower()
		return value

	def _set_usernames(self, caller):# test 938328 - not in use
		# 2016
		# Validators on list-like attributes are called once per item in list,
		# so can't use that for auto-setting username
		# Called by events.before_insert(), before_update()
		if self.link_type=='Sequence' or self.step=='shoot':
			# We don't necessarily have User relations on Sequence tasks!
			return

		_usernames_debug = caller + ' NONE'
		if self.users==[] and self.usernames != '':
			self.usernames = ''
			_usernames_debug = caller+' 2'
		elif self.users:
			self.usernames = ','.join(sorted(set([x.shortname for x in self.users])))
			_usernames_debug = caller+' 3'
		if self.usernames is None:
			# todo: need this on all not_null columns
			self.usernames = ''
			_usernames_debug = caller+' 1'

		if hasattr(self, '_usernames_debug'):
			self._usernames_debug = _usernames_debug

	@sq.orm.validates('users')
	def _validate_users(self, key, value):
		return value

	@property
	def name(self):
		"""
		Construct a name for the task following the pattern {entity.code}_{step}.
		Will support subtask names in the future.
		"""
		return self.entity.code + '_' + self.step

	@property
	def entity(self):
		# 2015
		from .model import TASKABLE_ENTITIES
		if self.link_type == 'stupid_tasknote_hack':
			return None
		for k in [x.__tablename__ for x in TASKABLE_ENTITIES]:
			if getattr(self, k.lower()+'_id'):
				return getattr(self, k.lower())

	@sq.orm.validates('status')
	def _validate_status(self, key, value):
		# 2016
		if (value or self.status)\
		   and value != self.status:
			self.status_changed = dt.datetime.now()
			if not os.getenv('DONT_SET_USER'):
				if _events._FUCKING_USERNAME_HACKSHIT:
					self.status_changed_by = _events._FUCKING_USERNAME_HACKSHIT
				else:
					self.status_changed_by = qshot.LoggedInUser.name
		return value

	@sq.orm.validates('asset', 'asset_id')
	def _validate_asset(self, key, value):
		if value:
			if key=='asset':
				self.asset_type = value.type
		else:
			self.asset_type = ''
		self.link_type = 'Asset' if value else ''
		return value

	@sq.orm.validates('sequence', 'sequence_id', 'shot', 'shot_id')
	def _validate_seqshot(self, key, value):
		if value is None:
			if self.link_type.lower()==key.replace('_id', ''):
				self.link_type = ''
			return None

		if key.startswith('shot') and (self.asset_id or self.sequence_id):
			from qshot.core.exceptions import SchemaError
			raise SchemaError('This task is already connected to an asset or a sequence')

		self.asset_type = ''
		if value:
			self.link_type = 'Shot' if key.startswith('shot') else 'Sequence'
		else:
			self.link_type = ''
		return value


	@sq.orm.validates('_metadata') # task._metadata
	def _validate_metadata(self, key, value):
		text = sqh.json_encode(value)
		return text

	def set_metadata(self, data):
		self._metadata = data # version._metadata
	_task_set_metadata = set_metadata

	def get_metadata(self):
		if self._metadata: # version._metadata
			data = sqh.json_decode(self._metadata) # version._metadata
			#data.pop('JSON', None)
			if data=={'JSON': True}:
				return {}
			return data
		return {}
	_task_get_metadata = get_metadata

	@sq.orm.validates('_note_count')
	def _validate_note_count(self, key, value):
		text = sqh.json_encode(value, force_json=True)
		return text

	@property
	def note_count(self):
		try:
			return sqh.json_decode(self._note_count)
		except:
			return {}

sqh.setup_one_to_many(TaskGroup, Task)


class TaskWork(_b.EntityBase, DeclarativeBase,
			   _b.ProjectLink_mixin,
			   _b.Thumbnail_mixin):
	__tablename__ = 'TaskWork'

	class Meta:
		verbose_name = 'time log'

	_column_config = {
	    'docstrings': {

	    },
	    'default_all': True,
		}
	_column = lambda k, t, cnf=_column_config, **kwargs: _make_column(k, t, cnf, **kwargs)

	#id              = _column('id',              sq.Integer,
	#                          primary_key=True, no_events=True) # type: int
	#code            = _column('code',            sq.String(256),  no_events=True)   # type: str
	name            = _column('name',            sq.String(256),  no_events=True)   # type: str
	taskgroup_name  = _column('taskgroup_name',  sq.String(255),  no_events=True)   # type: str
	date            = _column('date',            sq.Date,         no_events=True)   # type: date
	link_type       = _column('link_type',       sq.String(16),   no_events=True)   # type: str
	asset_type      = _column('asset_type',      sq.String(64),   no_events=True)   # type: str
	username        = _column('username',        sq.String(256),  no_events=True)   # type: str
	step            = _column('step',            sq.String(32),   no_events=True)   # type: str
	hours           = _column('hours',           sq.Float)                          # type: float
	comment         = _column('comment',         sq.Unicode(1024))                  # type: str
	fm              = _column('fm',              sq.Integer,     no_events=True)    # type: int
	status          = _column('status',          sq.String(32),  no_events=True)   # DEPRECATE 2023.10.12
	groupname       = _column('groupname',       sq.String(128), no_events=True)    # Deprecate?
	_metadata       = _column('_metadata',       sq.Text)                           # type: str
	debug           = _column('debug',           sq.Text)                           # type: str
	debug_status    = _column('debug_status',    sq.String(32))                     # type: str

	# auto completion hacks - these will be created by setup_one_to_many()
	# after this class has been declared:
	taskgroup    = None # type: TaskGroup | None
	task         = None # type: Task | None
	user         = None # type: User | None
	taskgroup_id = task_id = user_id = 0

	def __repr__(self, columns=None):
		if self.id:
			text = u"TaskWork('{name}', hours={hours}, id={id})".format(**self.__dict__)
			return _b._encode_str(text)
		else:
			return super(TaskWork, self).__repr__()

	@sq.orm.validates('link_type') # task._metadata
	def _validate_link_type(self, key, value):
		return (value or '').capitalize()

	def _add_sync_records(self, column, value):
		tb = TidsBiffen(
		    code = (
				u'{pname}/{code}/{uname}/{date}/hours'.format(
				pname = self.projectname or  '<unknown project>',
				uname = self.username or  '<unknown user>',
				**self.__dict__
			)),
		    column = 'hours',
		    value = value,
		    taskwork = self,
		    user_id = self.user_id,
		    add_to_session=True
		)
		return tb

	def _validate_taskwork(self, **kwargs):
		if hasattr(self, '_validation_passed'):
			return
		from qshot.api.taskwork import validate_taskwork, TaskWorkError
		validated, messages = validate_taskwork(self, **kwargs)
		if not validated:
			raise TaskWorkError(messages)


	@sq.orm.validates('hours')
	def _validate_hours(self, key, value):
		self._validate_taskwork(hours=value)
		if value != self.hours:
			self._add_sync_records('hours', value)
		if self.status=='apr':
			# Changing hours that have been approved is not allowed, and should
			# have been caught somewhere upstairs in the gui. Just return the
			# original value here, so that no changes are made
			return self.hours
		return value

	@sq.orm.validates('status')
	def _validate_hours(self, key, value):
		from qshot.config import Permissions
		if (
			self.status in ('chk', 'apr')
			and qshot.LoggedInUser.data['login'] not in Permissions.approve_hours
		):
			return self.status
		if value != self.hours:
			self._add_sync_records('hours', value)
		if self.status=='apr':
			# Changing hours that have been approved is not allowed, and should
			# have been caught somewhere upstairs in the gui. Just return the
			# original value here, so that no changes are made
			return self.hours
		return value

	@sq.orm.validates('comment')
	def _validate_comment(self, key, value):
		self._validate_taskwork(comment=value)
		if value != self.comment:
			self._add_sync_records('comment', value)
		return value

	@sq.orm.validates('project')
	def _validate_project(self, key, value):
		if value is None:
			return None # probably in the middle of retiring this record
		self._validate_taskwork(project=value)
		return value

	@sq.orm.validates('taskgroup')
	def _validate_taskgroup(self, key, taskgroup):
		if taskgroup is None:
			return None # probably in the middle of retiring this record

		self._validate_taskwork(taskgroup=taskgroup)

		if taskgroup:
			name = '%s / %s' % (taskgroup.category, taskgroup.label)

		self.taskgroup_name = name
		if ((not taskgroup and self.taskgroup_id)
			or (taskgroup and self.taskgroup_id != taskgroup.id)):
			# add tiffbiff here
			pass
		return taskgroup

sqh.setup_one_to_many(TaskGroup, TaskWork, backref='taskwork') # sets taskgroup, taskgroup_id
sqh.setup_one_to_many(Task, TaskWork, backref='taskwork')      # sets task, task_id
sqh.setup_one_to_many(User, TaskWork, backref='taskwork')      # sets user, user_id


# unused tidsbaken table/page
"""
class TidsBanken(_b.Base, DeclarativeBase):
	__tablename__ = 'TidsBanken'

	id                 = sq.Column(sq.Integer, primary_key=True, autoincrement=True)
	code               = sq.Column(sq.String(512))
	date               = sq.Column(sq.Date)
	prosjekt_id        = sq.Column(sq.Integer)
	prosjekt_navn      = sq.Column(sq.String(512))
	prosjektlinje_id   = sq.Column(sq.Integer)
	prosjektlinje_navn = sq.Column(sq.String(512))
	aktivitet_id       = sq.Column(sq.Integer)
	aktivitet_navn     = sq.Column(sq.String(512))
	ansatt_id          = sq.Column(sq.Integer)
	ansatt_navn        = sq.Column(sq.String(512))
	timer              = sq.Column(sq.Float)
	tillegg            = sq.Column(sq.Float)
	updated_at         = sq.Column(sq.DateTime)
	key                = sq.Column(sq.String(512))
	complete_key       = sq.Column(sq.Boolean)
	_qs_user           = sq.Column(sq.String(512))
	_qs_project        = sq.Column(sq.String(512))
	_qs_taskgroup      = sq.Column(sq.String(512))
	_qs_taskwork       = sq.Column(sq.String(512))

	def __repr__(self):
		try:
			code = str(self.code)
		except:
			code = self.code.encode(errors='replace') # py2 pain
		return (
			"{cls}(code='{code}', id={id})"
			.format(cls=self.__class__.__name__, code=code, id =self.id)
		)

sqh.setup_one_to_many(TaskWork, TidsBanken, backref='tidsbanken')
sqh.setup_one_to_many(TaskGroup, TidsBanken, backref='tidsbanken')
sqh.setup_one_to_many(Task, TidsBanken, backref='tidsbanken')
sqh.setup_one_to_many(User, TidsBanken, backref='tidsbanken')
"""

class TidsBiffen(_b.Base, DeclarativeBase):
	__tablename__ = 'TidsBiffen'

	class Meta:
		verbose_name = 'Tidsbiff'
		verbose_name = 'Tidsbiffer'

	def __init__(self, *args, **kwargs):
		super(TidsBiffen, self).__init__(*args, **kwargs)

	id = sq.Column(sq.Integer, primary_key=True, info={'no_events': True})

	code        = sq.Column(sq.String(512),         info={'no_events': True})
	#taskwork_id = sq.Column(sq.Integer,      info={'no_events': True})
	user_id     = sq.Column(sq.Integer,      info={'no_events': True})
	column      = sq.Column(sq.String(16),   info={'no_events': True})
	value       = sq.Column(sq.String(1234), info={'no_events': True})
	sync_status = sq.Column(sq.String(16),   default='', server_default='', info={'no_events': True})
	sync_date   = sq.Column(sq.DateTime,     info={'no_events': True})

	created_by_str = sq.Column(sq.String(64), nullable=True, info={'no_events': True})
	updated_by_str = sq.Column(sq.String(64), nullable=True, info={'no_events': True})
	created_at     = sq.Column(sq.DateTime,   nullable=  True, info={'no_events': True})
	updated_at     = sq.Column(sq.DateTime,   nullable=True, info={'no_events': True})
sqh.setup_one_to_many(TaskWork, TidsBiffen, backref='taskwork') # sets taskgroup, taskgroup_id



class Work(_b.EntityBase, DeclarativeBase):
	"""
	This table holds a cached version of normalized data from Filemaker's
	qa_hours table. It is not actually used for anything in production - it is
	simply a placeholder to make it possible to build queries that can be used
	on filemaker.qa_hours. We'll use the standard Qshot api to construct the
	query, then we extract the clauses from the query string and pad it on to a
	DIFFERENT query that we'll run with the FileMaker database. This is so hacky
	that words fail me, but actually it works like a charm. Good luck
	refactoring it though...
	"""
	__tablename__ = 'Work'
	id           = sq.Column(sq.Integer, primary_key=True, info=_noevents)
	fm           = sq.Column(sq.Integer, info=_noevents)
	code         = sq.Column(sq.String(256), info=_noevents)
	sheet_year   = sq.Column(sq.Integer, info=_noevents)
	sheet_month  = sq.Column(sq.Integer, info=_noevents)
	day          = sq.Column(sq.Integer, info=_noevents)
	date         = sq.Column(sq.Date, info=_noevents)
	hours        = sq.Column(sq.Float)
	comment      = sq.Column(sq.Unicode(1024))
	status       = sq.Column(sq.String(32))
	user_id      = sq.Column(sq.Integer, info=_noevents)
	fm_activity_id  = sq.Column(sq.Integer, info=_noevents)
	fm_employee_id  = sq.Column(sq.Integer, info=_noevents)
	fm_project_id   = sq.Column(sq.Integer, info=_noevents)
	qs_meta      = sq.Column(sq.String(1000), info=_noevents)

	# Cached values for gui display. If activities etc are renamed in FileMaker,
	# this will go out of sync. But doesn't really matter
	fm_project_name   = sq.Column(sq.String(256), info=_noevents)
	fm_activity_label = sq.Column(sq.String(256), info=_noevents)
	fm_activity_ended = sq.Column(sq.Boolean, info=_noevents)
	fm_category_label = sq.Column(sq.String(256), info=_noevents)
	fm_project_name   = sq.Column(sq.String(1111), info=_noevents)
	fm_username       = sq.Column(sq.String(256), info=_noevents)

for i in range2(1, 32):
	# Ugly hack to be able to query against Sam's shitty schema in FileMaker
	column = sq.Column('sheet_day %i' % i, DECIMAL(11, 2))
	setattr(Work, 'sheet_day_%i'%i, column)



"""
import inspect
from sqlalchemy.orm.attributes import InstrumentedAttribute

def validate_columns_and_init(cls):
    # Get all InstrumentedAttributes from the class
    columns = [
	    attr for attr, value in cls.__dict__.items()
	    if isinstance(value, (InstrumentedAttribute, _DUMMY))
	]

    # Get arguments from the __init__ method
    init_args = inspect.getargspec(cls.__init__).args
    init_args.remove('self')  # Removing self from the arguments

    # Check if there are any __init__ args that don't have a matching InstrumentedAttribute
    for arg in init_args:
        if arg not in columns:
            print(f"Warning: Argument '{arg}' in __init__ doesn't have a matching column attribute.")

    # Check if there are any InstrumentedAttribute attributes that aren't in the __init__ args
    for column in columns:
        if column not in init_args:
            print(f"Warning: Column '{column}' doesn't have a matching argument in __init__.")

# Test with your class
validate_columns_and_init(Task)
"""
