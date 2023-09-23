from __future__ import division, absolute_import
from qshot.qsix import basestring, unicode, long, map2, range2


__all__ = ['Activity', 'Asset', 'Assetfile', 'Audiofile', 'Candidate', 'Computer',
           'Config', 'Media', 'Movie', 'Note', 'Project', 'ProjectFile', 'PublishEvent',
           'Reply', 'Retired', 'Scene', 'Sequence', 'Shot', 'Shotgroup', 'Take', 'Task',
           'Thumbnail', 'User', 'Version', 'CustomColumn', 'ColumnSchema', 'ProcessedEvent',
           'TABLES', 'TASKABLE_ENTITIES']


# -----------------------------------------------------------------------------
import os, time, sys
import datetime as dt
import warnings

from . import _sqlalchemy_imports as sq # This needs to be imported BEFORE any SqlAlchemy stuff because Maya
import sqlalchemy
from sqlalchemy import DECIMAL, Date, TIMESTAMP
from ._sqlalchemy_imports import not_, and_, or_, deferred as _DEFERRED
from ._sqlalchemy_imports import not_ as NOT, and_ as AND, or_ as OR

import qshot
from qshot.gui.tooltips import COLUMNS as _HELP
import qshot.gui.tooltips as tooltips
from qshot.lib.helpers import str_safe as _str_safe
import qshot.lib.qpath as _qpath

from qshot.entities.version.model import Version

from . import config
from .users_projects import Project, User
from .users_projects import (
        Project, User, Department, Role, Position, Client, Computer, ProjectCost,
        Software, SoftwareAssignment, Service, UserService, ProjectService
    ) # type: ignore

from .helpers import _capitalize as cap
from .base import DeclarativeBase, Base, EntityBase
from . import base as _b
from . import events as _events
from . import helpers as sqh
from . import validators
from .config import LAZYLOAD as _LAZYLOAD
from .schema import SCHEMA

if qshot.TYPE_CHECKING:
    import qshot.thumbnail
    import sqlalchemy.orm
    import sqlalchemy.exc
_noevents = {'no_events': True}

def _make_column(key, type, conf, **kwargs):
	"""
	Experiment with creating columns using various default configs.
	Makes the actual column declarations cleaner, and is more efficient to maintain
	"""
	conf.setdefault('created', [])
	if key in conf['created']:
		from qshot.core.exceptions import UniqueNameError
		raise UniqueNameError("A column named '%s' has already been declared" % key)
	else:
		conf['created'].append(key)

	if key in conf.get('docstrings'):
		# SqlAlchemy Column doc properties are "Used by the ORM or similar to document
		# attributes on the Python side. This attribute does not render SQL comments;
		# use the Column.comment parameter for this purpose."
		# Just auto set the comment to be the same as the doc string
		kwargs['doc'] = conf['docstrings'][key]
		if not sqlalchemy.__version__.startswith('0'):
			kwargs['comment'] = conf['docstrings'][key]

	if key in conf.get('default_str'):
		kwargs['default'] = ''
		kwargs['server_default'] = ''

	col = sq.Column(key, type, **kwargs)
	col._creation_args = kwargs # type: ignore
	return col


class TaskGroupDefault(EntityBase, DeclarativeBase):
	__tablename__ = 'TaskGroupDefault'
	_column_config = {
		'docstrings': {
		   'category':       'NFI category',
		   'category_label': 'Readable NFI category',
		   'code':           'NFI code',
		   'label':          'Readable NFI code',
		   'number':         'NFI number',
		   'fm':             'Qore database id',
		   'version':        'NFI accounts version',
		},
		'default_str': ['category_label', 'label', 'description'],

	}
	_column = lambda key, type, cnf=_column_config, **kwargs: \
		_make_column(key, type, cnf, **kwargs)

	code                = _column('code',           sq.String(128)) # type: str # type: ignore
	label               = _column('label',          sq.String(128)) # type: str # type: ignore
	category            = _column('category',       sq.String(128)) # type: str # type: ignore
	category_number     = _column('category_number',sq.Integer)     # type: int # type: ignore
	category_label      = _column('category_label', sq.String(128)) # type: str # type: ignore
	number              = _column('number',         sq.Integer)     # type: int # type: ignore
	version             = _column('version',        sq.Integer)     # type: int # type: ignore
	#disabled           = _column('disabled',        sq.Boolean)     # type: bool # type: ignore
	fm                  = _column('fm',             sq.Integer)     # type: int # type: ignore
	qvisten_custom      = _column('qvisten_custom', sq.Integer,
	                              doc='NOT an NFI Activity')        # type: int # type: ignore
	description         = _column('description',    sq.String(1024)) # type: str # type: ignore
	qshot_type          = sq.Column(sq.String(32),  doc='Required on TaskGroups where related TaskWorks are connected to Qshot tasks')       # type: str # type: ignore
	asset_type          = sq.Column(sq.String(64),  doc='Required on TaskGroups where related TaskWorks are connected to Qshot asset tasks') # type: str # type: ignore
	step                = sq.Column(sq.String(16),  doc='Required on TaskGroups where related TaskWorks are connected to Qshot tasks')       # type: str # type: ignore
	important           = sq.Column(sq.Boolean)       # type: bool # type: ignore
	taskgroup_count     = sq.Column(sq.Integer)       # type: int # type: ignore

	taskgroups = [] # list[TaskGroup] # type hinting/auto completion helper hack:

	def __repr__(self, columns=None):
		return u"%s(code='%s', category=%s, id=%s, fm=%s)"\
				   % (self.__class__.__name__,
		              self.code, self.category, self.id, self.fm)

	__str__ = __repr__

del TaskGroupDefault._column_config
del TaskGroupDefault._column


class _Col(sq.Column):
	def __init__(self, coltype, doc='', default=None, **kwargs):
		# Trying a different way than on TaskGroupDefault
		if not sqlalchemy.__version__.startswith('0'):
			kwargs['comment'] = doc

		if isinstance(coltype, (sq.String, sq.VARCHAR, sq.Unicode)):
			if not default:
				kwargs['default'] = ''
			if not kwargs.get('server_default'):
				kwargs['server_default'] = kwargs['default']
		else:
			if default is not None and kwargs.get('server_default') is None:
				if default is True:
					kwargs['server_default'] = '1'
				elif default is False:
					kwargs['server_default'] = '0'
				else:
					kwargs['server_default'] = str(default)

		#if isinstance(coltype, (sq.Integer, sq.Float)):
		#	kwargs['default'] = ''
		#	kwargs['server_default'] = ''
		super(_Col, self).__init__(coltype, doc=doc, **kwargs)

class TaskGroup(EntityBase,
				DeclarativeBase,
				_b.ProjectLink_mixin):
	"""
	Equivalent to Tidsbanken ProjektLinje
	"""
	__tablename__ = 'TaskGroup'

	fm              = _Col(sq.Integer,
	                       'Filemaker/Qore id')                                # type: int # type: ignore
	tb              = _Col(sq.Integer,
	                       'Tidsbanken id')                                    # type: int # type: ignore

	category        = _Col(sq.String(128),
	                       'Overrides of TaskGroupDefault.category')           # type: str # type: ignore
	code            = _Col(sq.String(128),
	                       'Overrides of TaskGroupDefault.code.')              # type: str # type: ignore
	label           = _Col(sq.String(128),
	                       'Overrides of TaskGroupDefault.label')              # type: str # type: ignore
	_nfi_number     = _Col(sq.Integer,
	                       'Cached TaskGroupDefault/NFI value.'
	                       'Do not use in production')                         # type: int # type: ignore
	_fm_number     = _Col(sq.Integer,
	                      'NFI number from Qore qa_hours. Debug only')         # type: int # type: ignore

	_nfi_category   = _Col(sq.String(128),
	                       'Cached TaskGroupDefault/NFI value.'
	                       'Do not use in production')                         # type: str # type: ignore
	_nfi_name       = _Col(sq.String(128),
	                       'Cached TaskGroupDefault/NFI value.'
	                       'Do not use in production')                         # type: str # type: ignore

	start_date      = _Col(sq.DateTime)                                        # type: dt.datetime # type: ignore
	end_date        = _Col(sq.DateTime)                                        # type: dt.datetime # type: ignore
	ended           = _Col(sq.Boolean,
	                       default=False, server_default='0')                  # type: bool # type: ignore

	sync_status     = _Col(sq.String(128),
	                       "Tidsbanken sync status: ignore, synced,"
	                       " new, updated, error")                             # type: str # type: ignore
	sync_date       = _Col(sq.DateTime,
	                       "Date of last sync with Tidsbanken")                # type: dt.datetime # type: ignore

	qshot_type      = _Col(sq.String(32),
	                       'Entity type. Required on TaskGroups'
	                       ' where related TaskWorks are connected'
	                       ' to Qshot tasks')                                  # type: str # type: ignore
	asset_type      = _Col(sq.String(64),
	                       'Required on TaskGroups where related '
	                       ' TaskWorks are connected to asset tasks')          # type: str # type: ignore
	step            = _Col(sq.String(16),
	                       'Required on TaskGroups where related'
	                       ' TaskWorks are connected to Qshot tasks')          # type: str # type: ignore
	taskwork_count  = _Col(sq.Integer,
	                       default = 0,
	                       doc = 'Number of TaskWorks using this TaskGroup')   # type: int # type: ignore
	taskwork_total  = _Col(sq.Float,
	                       default = 0,
	                       doc = 'Number of TaskWorks using this TaskGroup')   # type: float # type: ignore

	created_by_str  = _Col(sq.String(64),
	                       'Cached username')                                  # type: str # type: ignore
	updated_by_str  = _Col(sq.String(64),
	                       'Cached username')                                  # type: str # type: ignore
	created_at      = _Col(sq.DateTime)                                        # type: dt.datetime # type: ignore
	updated_at      = _Col(sq.DateTime)                                        # type: dt.datetime # type: ignore

	order           = _Col(sq.Integer,
	                       'Maybe use for ordering in gui?',
	                       default=0, server_default='0')                      # type: int # type: ignore
	billable        = _Col(sq.Integer,
	                       default=0, server_default='0',
	                       doc='Some Qore thing. Not sure...')                 # type: int # type: ignore
	errors          = _Col(sq.String(2222),
	                       'Various Qore sync errors')                         # type: str # type: ignore
	comment        = _Col(sq.String(2222),
	                      'Various Qore sync errors')                          # type: str # type: ignore

	category_override = _Col(sq.Boolean,
	                         default=False, server_default='0')                # type: bool # type: ignore
	label_override    = _Col(sq.Boolean,
	                         default=False, server_default='0')                # type: bool # type: ignore
	ended           = _Col(sq.Boolean,
	                       default=False, server_default='0')                  # type: bool # type: ignore
	custom1        = _Col(sq.Text,
	                      info={'no_events': True})                            # type: str # type: ignore
	custom2        = _Col(sq.Text,
	                      info={'no_events': True})                            # type: str # type: ignore
	custom3        = _Col(sq.Text,
	                      info={'no_events': True})                            # type: str # type: ignore


	# auto completion hacks -
	# these will be set after class has been declared:
	taskwork               = []                                                # type: list[TaskWork]
	taskgroupdefault      = None                                               # type: TaskGroupDefault | None

	def __repr__(self, columns=None):
		return (
		    "{cls}(code='{code}', id={id}, tb={tb})"
		    .format(
		        cls=self.__class__.__name__,
		        code=(self.code or '').encode(errors='replace'),
		        id=self.id,
		        tb=self.tb,
		    )
		)
	__str__ = __repr__


	@sq.orm.validates('category')
	def _validate_category(self, key, value):
		if not self.id:
			# record not created yet
			return value
		if value in (None, '') or value == self.taskgroupdefault.category:
			self.category_override = False
			self.custom1 = 'reset_category' if self.category != '' else ''
		else:
			self.category_override = True
			self.custom1 = 'override_category'
		return value

	@sq.orm.validates('label')
	def _validate_label(self, key, value):
		if not self.id:
			# record not created yet
			return value
		if value in (None, '') or value == self.taskgroupdefault.label:
			self.label_override = False
			self.custom2 = 'reset_label' if self.label != '' else ''
		else:
			self.label_override = True
			self.custom2 = 'override_label'
		return value

sqh.setup_one_to_many(TaskGroupDefault, TaskGroup) # creates taskgroupdefault, taskgroupdefaults_id attrs

"""
DELETE FROM eventlog WHERE attribute_name='bid_days' AND `user` IN ('jo', 'qshot', 'Unknown User') AND entity_name LIKE 'q%' LIMIT 100000;
"""
class Task(_b.EntityBase, DeclarativeBase,
           _b.ProjectLink_mixin,
           _b.Thumbnail_mixin):
	__tablename__ =  cap('Task')

	def __init__(self, *args, **kwargs):
		super(Task, self).__init__(*args, **kwargs)
		if 'users' not in kwargs:
			# Looks like default value isnt being set
			self.usernames = ''
			self._usernames_debug = 'before_insert 0'

		if not self.link_type:
			# Let's just assume this is a project activity task - so that we avoid
			# errors in QCLock. Need to clean this up later
			self.link_type = 'Qore'

	code        = sq.Column(sq.Unicode(2048))
	step        = sq.Column(sq.String(32), default='')
	status      = sq.Column(sq.String(10), default='wtg') # need to count empty, so not null
	status_changed = sq.Column(sq.DateTime, nullable=True, info={'no_events': True})
	status_changed_by = sq.Column(sq.String(62), info={'no_events': True})

	# fixme: is this really unicode
	usernames   = sq.Column(sq.Unicode(128), default=u'')
	start_date  = sq.Column(sq.DateTime, nullable=True)
	due_date    = sq.Column(sq.DateTime, nullable=True)

	bid_days    = sq.Column(sq.Float, nullable=True, doc=_HELP.Task.bid_days)
	days_adjust = sq.Column(sq.Float, nullable=True, doc=_HELP.Task.days_adjust)
	worked      = sq.Column(sq.Float, nullable=True, doc=_HELP.Task.worked)
	remaining   = sq.Column(sq.Float, nullable=True, doc=_HELP.Task.remaining)

##	bid2        = sq.Column(sq.Float, default=0) # Sylvia's old hack from Sabeltann
##	bid_adjust2  = sq.Column(sq.Float, default=0)
##	worked2      = sq.Column(sq.Float, default=0)
##	remaining2   = sq.Column(sq.Float, default=0)

	priority    = sq.Column(sq.Integer, default=0)
	link_type   = sq.Column(sq.String(32), default='')
	asset_type  = sq.Column(sq.String(32), default='')
	custom_task = sq.Column(sq.Boolean, default=0)
	master_task = sq.Column(sq.Boolean)
	comment     = sq.Column(sq.Unicode(2048))
	taskgroup_id= None
	#int1        = sq.Column(sq.Integer) # Ms Unique Id

	#duration    = _DEFERRED(sq.Column(sq.Float, nullable=True))
	#duration_str= _DEFERRED(sq.Column(sq.String(32)))
	_note_count = sq.Column(sq.String(256), nullable=True, info={'no_events': True})
	if _dbconf.db_name.startswith('qshot5'):
		_metadata   = sq.Column(sq.Text, info={'no_events': True})
	else:
		_metadata   = sq.Column(sq.VARCHAR(9000), info={'no_events': True})

	tb = sq.Column(sq.Integer, info={'no_events': True})


	@sq.orm.validates('bid_days', 'days_adjust', 'worked')
	def _set_days(self, key, value):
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
		if value:
			if not isinstance(value, basestring):
				if isinstance(value, dict):
					value = value['code']
				elif hasattr(value, 'code'):
					value = value.code
				else:
					raise TypeError('step - expected string')
			value = value.lower()
		return value

	def _set_usernames(self, caller):# test 938328 - not in use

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
		if self.link_type == 'stupid_tasknote_hack':
			return None
		for k in [x.__tablename__ for x in TASKABLE_ENTITIES]:
			if getattr(self, k.lower()+'_id'):
				return getattr(self, k.lower())

	@sq.orm.validates('status')
	def _validate_status(self, key, value):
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
		if key.startswith('shot') and (self.asset or self.sequence):
			from qshot.core.exceptions import SchemaError
			raise SchemaError('This task is already connected to an asset or a sequence')
		elif key.startswith('sequence') and (self.asset or self.shot):
			from qshot.core.exceptions import SchemaError
			raise SchemaError('This task is already connected to an asset or a shot')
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

	id = sq.Column(sq.Integer, primary_key=True, info={'no_events': True})
	code      = sq.Column(sq.String(256), info={'no_events': True})
	name      = sq.Column(sq.String(256), info={'no_events': True})
	taskgroup_name = sq.Column(sq.String(255), info={'no_events': True})
	date      = sq.Column(sq.Date, info={'no_events': True})
	link_type = sq.Column(sq.String(16), info={'no_events': True})
	asset_type = sq.Column(sq.String(64), info={'no_events': True})
	username  = sq.Column(sq.String(256), info={'no_events': True})
	step      = sq.Column(sq.String(32), info={'no_events': True})
	hours     = sq.Column(sq.Float) # type: float # type: ignore
	comment   = sq.Column(sq.Unicode(1024))
	fm        = sq.Column(sq.Integer, info={'no_events': True})
	status    = sq.Column(sq.String(32), info={'no_events': True})
	groupname = sq.Column(sq.String(128), info={'no_events': True})
	taskgroup_name = sq.Column(sq.String(256), info={'no_events': True})
	_metadata = sq.Column(sq.Text) # TaskWork._metadata
	## DELETE FROM eventlog where  entity_type='TaskWork'  and attribute_name IN ('_metadata', 'projectname', 'project_id', 'STATUS', 'taskgroup_id', 'task_id', 'user_id', '_metadata')

	# auto completion hacks - these will be created by setup_one_to_many()
	# after this class has been declared:
	taskgroup    = None # type: TaskGroup | None
	task         = None # type: Task | None
	user         = None # type: User | None
	taskgroup_id = task_id = user_id = 0

	def __repr__(self, columns=None):
			return (
			    '<{cls} {name} ({id}) at {address}>'
			    .format(
			        cls = self.__class__.__name__,
			        name = (self.name or self.code or '').encode(errors='replace'),
			        id = self.id,
			        address = hex(id(self))
			    )
			)

	@sq.orm.validates('link_type') # task._metadata
	def _validate_link_type(self, key, value):
		return (value or '').capitalize()

	def _add_sync_records(self, column, value):
		tb = TidsBiffen(
		    code = (u'{pname}/{code}/{uname}/{date}/hours'
		            .format(pname = self.projectname or  '<unknown project>',
		                    uname = self.username or  '<unknown user>',
		                    **self.__dict__)),
		    column = 'hours',
		    value = value,
		    taskwork = self,
		    user_id = self.user_id,
		    add_to_session=True
		)
		return tb

	@sq.orm.validates('hours')
	def _validate_hours(self, key, value):
		if value != self.hours:
			self._add_sync_records('hours', value)
		return value

	@sq.orm.validates('comment')
	def _validate_comment(self, key, value):
		if value != self.comment:
			self._add_sync_records('comment', value)
		return value

	@sq.orm.validates('taskgroup')
	def _validate_taskgroup(self, key, taskgroup):
		if taskgroup:
			name = '%s / %s' % (taskgroup.category, taskgroup.label)
		else:
			name = ''
		self.taskgroup_name = name
		if ((not taskgroup and self.taskgroup_id)
		    or (taskgroup and self.taskgroup_id != taskgroup.id)):
			# add tiffbiff here
			pass
		return taskgroup

	# FixMe: Add tiffbiff for user,

sqh.setup_one_to_many(TaskGroup, TaskWork, backref='taskwork') # sets taskgroup, taskgroup_id
sqh.setup_one_to_many(Task, TaskWork, backref='taskwork')      # sets task, task_id
sqh.setup_one_to_many(User, TaskWork, backref='taskwork')      # sets user, user_id


class TidsBiffen(_b.Base, DeclarativeBase):
	__tablename__ = 'TidsBiffen'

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