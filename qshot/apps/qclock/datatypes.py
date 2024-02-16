import datetime as dt
import qshot.thumbnail
from qshot.qsix import unicode
from qshot import sdict, TYPE_CHECKING
from qshot.config.tasks.step import STEPS3
from .config import TASK_TYPES
from .config import columnkeys as _
from qshot.sql.base import _encode_str


if TYPE_CHECKING:
	import datetime as dt
	import qshot.icons2 as qicons
	import sqlalchemy.engine.row

class _refactorPissCrap(qshot.sdict):
	def __repr__(self):
		return '<stupid refactor_crap>'

_DEPRECATE_POOPERS = True
class TaskWorkEntry(sdict): # tw
	def __init__(self, data):
		# type: (sqlalchemy.engine.row.Row) -> None
		self._db_row = data.copy()
		self._refactored_keys = [
			_.tw_asset    ,  # REFACTOR PARTY - not used
			_.tw_project  ,  # REFACTOR PARTY - used
			_.tw_sequence ,  # REFACTOR PARTY - not used
			_.tw_task     ,  # REFACTOR PARTY - used
			_.tw_taskgroup,  # REFACTOR PARTY - used
			_.tw_user     ,  # REFACTOR PARTY - not used
			_.tw_date     ,  # REFACTOR PARTY - used
			_.tw_hours    ,  # REFACTOR PARTY - not used
			_.tw_comment  ,  # REFACTOR PARTY - used
			_.tw_status   ,  # REFACTOR PARTY - used a little
			_.task_linktype, # REFACTOR PARTY
			_.tw_id,
			_.tw_week,
			_.tw_thumbnail,
			_.tw_code,
			_.tw_name,
			_.tw_step,
			_.tw_tasktype_whatev
		]

		# Using butt ugly column names here, to make it easier to locate usages
		self.tw_asset     = {}
		self.tw_project   = {}
		self.tw_sequence  = {}
		self.tw_task      = {}
		self.tw_taskgroup = {}
		self.tw_user      = {}

		for k, v in data.items():
			if '.' in k:
				if k in (
				    'task.category_number',
				    'taskgroup.category_number',
				    'taskgroup_id=Task.taskgroup_id'
				):
					continue
				try:
					k1, k2 = k.split('.')
					self['tw_' + k1][k2] = v
					self['tw_' + k1]['entity_type'] = k1.capitalize()
				except:
					self

		self.tw_thumbnail          = data['_thumbnail'] # type: str
		if not _DEPRECATE_POOPERS:
			self.tw_taskgroup_category = data['taskgroup.category'] or '' # type: str
			self.tw_taskgroup_label    = data['taskgroup.label'] or '' # type: str
			self.tw_created_by_str     = data.pop('created_by_str') # type: str
		self.tw_id                 = data.pop('id') # type: int
		self.tw_code               = data.pop('code') # type: int
		self.tw_name               = data.pop('name') or '' # type: str

		if qshot.database_config().sqlite and isinstance(data['date'], str):
			self.tw_date = dt.datetime.strptime(data['date'], '%Y-%m-%d')
		else:
			self.tw_date           = data.pop('date') # type: dt.datetime

		self.tw_step               = data.pop('step') or '' # type: str
		self.tw_hours              = data.pop('hours') or 0.0 # type.float
		self.tw_comment            = data.pop('comment') or '' # type: str

		if not _DEPRECATE_POOPERS:
			self.projectname           = data['project.code'] # type: str # DEPRECATE
			self.tw_project_code       = data['project.code'] # type: str # DEPRECATE
			self.tw_project_name       = data['project.name'] # type: str # DEPRECATE
			self.tw_task_id            = data['task.id'] # type: int # DEPRECATE
			self.tw_task_retired       = data['task.retired'] # type: bool # DEPRECATE
			self.tw_asset_type         = data['asset.type']
		self.tw_status             = data['task.status'] # type: str

		#self[_.task_linktype]     = data.pop('data_type') # type: str
		#self.tw_data_type          = self[_.task_linktype]
		self[_.tw_tasktype_whatev] = data.pop('data_type')

		#self.tw_day_name           = data.pop('day_name') # type: str
		self.tw_week               = data.pop('week') # type: int
		self._feTCHed            = data.pop('feTCHed')

		if not _DEPRECATE_POOPERS:
			if qshot._MAC or qshot._FAKE_MAC:
				self.tw_number = -1
			else:
				self.tw_number             = data['taskgroup.number']

		self._tw_pretty_name = (
			u'{tw_project[code]} - {tw_taskgroup[category]}'
			u' / {tw_taskgroup[label]} / {task_or_no_task}'
			u' ({tw_user[shortname]}, {tw_date}, {tw_hours} hrs)' .format(
				task_or_no_task = self[_.tw_task]['code'] or 'NO TASK', **self.__dict__
			))
		for k in self.__dict__.keys():
			if k.startswith('tw_') and k not in self._refactored_keys:
				print(k)


	def copy(self):
		return self.__class__(self._db_row)

	def __repr__(self):
		return _encode_str(u"<%s '%s' at %s>" % (
		    self.__class__.__name__,
		    self._tw_pretty_name.encode(errors='xmlcharrefreplace'),
		    hex(id(self)),
		))

	def getattr(self):
		raise ArithmeticError('No way, Jose!')

class QClockRow(sdict): # qr
	def __init__(self, data):
		task = data[_.tw_task]
		taskgroup = data[_.tw_taskgroup]

		self._thumbnail            = data[_.tw_thumbnail] # type: str
		self.qr_taskgroup_category = data[_.tw_taskgroup]['category'] # == data['tw_taskgroup_category'] # type: str
		self.qr_taskgroup_label    = data[_.tw_taskgroup]['label']    # == data['tw_taskgroup_label']   # type: str
		self.qr_project_name       = data[_.tw_project]['name']       # == data['tw_project_name'] # type: str
		self.qr_data_type          = data[_.tw_tasktype_whatev] # type: str
		self.qr_name               = data[_.tw_name] # type: str
		self.code                  = data[_.tw_code] # type: str # can't be qr_code because QGrid is stupid
		self.qr_code               = data[_.tw_code] # type: str # Jo is stoopid
		self.id                    = data[_.tw_id] # type: int
		self._QUERY                = data['_QUERY'] # type: str
		self.qr_week               = data[_.tw_week] # type: int
		self.qr_task               = task # type: dict
		self.qr_step               = data[_.tw_step] # type: str
		self.shittBallZ            = data[_.tw_step] # type: str
		self.qr_status             = data[_.tw_status] # type: str
		self.qr_fetched            = data._feTCHed # type: dt.datetime
		self.qr_projectname        = data[_.tw_project]['name'] #projectname'] # type: dict

		self.qr_user                = data[_.tw_user] # type: dict
		self.qr_asset               = data[_.tw_asset] # type: dict
		self.qr_project             = data[_.tw_project] # type: dt.datetime
		self.qr_sequence            = data[_.tw_sequence] # type: dt.datetime
		self.qr_taskgroup           = taskgroup # type: dict
		self.qr_asset_type          = data[_.tw_asset]['type'] # type: dict
		if qshot._MAC or qshot._FAKE_MAC:
			self.qr_number = -1
		else:
			self.qr_number           = data[_.tw_taskgroup]['number'] # type: dict
		self.qr_days = {} # type: dict[str, TaskWorkEntry]

		self.qr_task_status                 = task['status']
		if not qshot.REST:
			# FixMe: SQL query needs to be updated in stable branch
			self.qr_task_usernames          = task['usernames']
			self.qr_task_project            = task['project']
			self.qr_task_project_id         = task['project_id']
			self.qr_taskgroup_project       = taskgroup['project']
			self.qr_taskgroup_project_id    = taskgroup['project_id']

		self.qr_task_code                   = task['code']
		self.qr_task_retired                = task['retired']
		try:
			self.qr_task_thumbnail          = task['thumbnail']
		except:
			self.qr_task_thumbnail          = {}
		self.qr_task_step                   = task['step']
		self.qr_task_id                     = task['id']
		self.qr_task_link_type              = task['link_type']

		self.qr_taskgroup_category          = taskgroup['category']

		try:
			self.qr_taskgroup_category_number    = taskgroup['category_number']
		except :
			self.qr_taskgroup_category_number = -666

		self.qr_taskgroup_ended              = taskgroup['ended']
		self.qr_taskgroup_id                 = taskgroup['id']
		self.qr_taskgroup_label2             = taskgroup['label']
		self.qr_taskgroup_number             = taskgroup['number']

	def __repr__(self):
		return _encode_str(u"<QClockRow '%s'>" % self.qr_name)

class TaskGroupDefault(sdict):
	def __init__(self, data):
		self.__dict__ = data

class ActivityPanelProject(sdict):
	"""Dict-like class that holds data for project entities fetched from
	database. All keys are prefixed with `pp_` for debug purposes. The prefix will
	eventually be removed`"""
	def __init__(self, data):
		self.pisseskunk = data

		self.pp_id           = data['id']     # type: int
		self.pp_code         = data['code']   # type: str
		self.pp_name         = data['name']   # type: str
		self.pp_status       = data['status'] # type: str
		self.pp_icon         = data['icon']   # type: qicons.Icon
		self.pp_is_qshot     = data[_.project_is_qshot]  # type: bool
		self.pp_project_type = data['project_type'] # type: str

		# This does nothing - it's only to help us locate usages of certain columns here
		self.__dict__.update({
		    _.project_is_qshot: self.pp_is_qshot
		})

	def __getattr__(self, key):
		if key=='pisseskunk':
			return self.pisseskunk
		elif key.startswith('pp_'):
			return self.__dict__[key]
		return self.pisseskunk[key]

	__getitem__ = __getattr__

class ActivityPanelTaskGroup(sdict):
	"""Dict-like class that holds data for taskgroup entitity fetched from database.

	All keys are prefixed with `tgrp_` for debug purposes. This prefix will eventually be removed
	"""
	def __init__(self, data):
		self._data = data
		self.tgrp_version     = data['version'] # type: str
		self.tgrp_category    = data['category'] # type hinting gets confused if this is set to str!
		self.tgrp_code        = (
			data['tdef_code'] if data['tg_code'] in (None, '', '-') else data['tg_code']
		)  # type: str # temp hack
		self.tgrp_label       = data['label'] # type hinting gets confused if this is set to str!
		self.tgrp_number      = data['number']
		self.tgrp_id          = data['id']
		self.tgrp_project_id  = data['project_id']

		if not qshot.REST:
			# FUCK, I forgot
			pass
		# what the heck was I thinking when I wrote the above?
		# Must have been some other code there that since got removed...

		self.tgrp_project_tb  = data.get('project_tb', None)
		self.tgrp_project_code= data['project_code']
		self.tgrp_qshot_type  = data['qshot_type'] # type: str
		self.tgrp_asset_type  = data['asset_type'] # type: str
		self.tgrp_step        = data['step'] # type: str
		self.tgrp_ended       = data['ended'] # type: bool
		self.tgrp_icon        = data['icon'] # type: bool

		if qshot._MAC or qshot._FAKE_MAC:
			self.tgrp_category_number = -1
		else:
			self.tgrp_category_number = data['category_number'] # type: int

		assert _.is_qshot # find usages helper
		self.tgrp_is_qshot  = self.tgrp_qshot_type in TASK_TYPES['qshot']
		self.tgrp_is_active = not self.tgrp_ended # fixme: also use starting_date?
		self.tgrp_is_added  = False # ac['id'] in existing_activities_on_qa_hours

		if self.tgrp_is_qshot:
			if self.tgrp_qshot_type.lower()=='sequence':
				self.tgrp_listwidget_group = 'sequence'
			else:
				self.tgrp_listwidget_group = 'asset'
			step = STEPS3._all.get(self.tgrp_step) # type: ignore
			if step:
				self._sortkey = (
					self.tgrp_qshot_type or '',
					self.tgrp_asset_type or '',
					step.weight or 666,
					step.code or ''
				)
			else:
				self._sortkey = ('zzz', self.tgrp_step or '')
		else:
			self._sortkey = ('zzz', self.tgrp_label or '')
			self.tgrp_listwidget_group = 'qore'

##		self.tgrp_icon = _get_activity_type_icon(data) # type: qicons.Icon

	def __getattr__(self, key):
		if not key.startswith('tgrp_'):
			print(key)
			key = 'tgrp_' + key
		return self.__dict__[key]

	__getitem__ = __getattr__

	def __repr__(self):
		return  _encode_str(
		    u'<ActivityPanelTaskGroup {project_code}: {category} / {label} ({number})'
		    .format(**self._data)
		)

class TaskGroupDefaultCategory(sdict):
	pass

class TaskGroupDefault(sdict):
	pass


class ActivityPanelTask(sdict):
	"""Dict-like class that holds data for task entitity fetched from
	database. All keys are prefixed with `tt_` for debug purposes. This will
	eventually be removed`"""
	def __init__(self, data):
		seq, asset = data.get('sequence'), data.get('asset')
		self.tt_link_type = data['link_type'] # type: str
		self.tt_link_name = data['link_name']
		#self.tt_sequence  = EntityData(seq) if seq else None # type: EntityData | None
		self.tt_status    = data['status'] # type: str
		self.tt_id        = data['id'] # type: int
		self.tt_code      = data['code'] # type: str

class SqlQueryString(unicode):
	def __repr__(self):
		brarrfggghjh = self.replace('\n', ' ')\
			               .replace('\t', ' ')\
						   .replace('  ', ' ')\
						   .replace('TaskWork.', '')\
						   .replace('`', '')\
						   .split("WHERE ")[-1]\
						   .split('GROUP BY')[0]
		return _encode_str(u'< ... %s>' % brarrfggghjh)


class DayPlaceHolder(sdict):
	def __init__(self, **data):
		super(DayPlaceHolder, self).__init__(**data)
