__all__ = [
	'TaskGroupDefault', 'QClockRow', 'TaskGroupDefault', 'ActivityPanelProject', 'ActivityPanelTaskGroup',
	'TaskGroupDefaultCategory', 'ActivityPanelTask', 'DayPlaceHolder', 'SqlQueryString', 'TaskWorkEntry'
]
import datetime as dt
import qshot.thumbnail
import qshot
from qshot.qsix import unicode
from qshot import sdict
from qshot.config.tasks.step import STEPS3
from .config import TASK_TYPES
from qshot.sql.base import _encode_str
from .config import columnkeys as _

if qshot.TYPE_CHECKING:
	from qshot._typing import *

class QClockData(sdict):
	pass
	##def _debug_info(self):
	##	data = self.__dict__.copy()
	##	[data.pop(k, None) for k in ('_thumbnail', 'thumbnail', '_data')]
	##	return {'# %s DATA' % self.__class__.__name__ : data}

class TaskWorkEntry(QClockData):
	def __init__(self, data):
		# type: (dict) -> None # or actually sqlalchemy.engine.row.Row
		self._db_row = data.copy()

		# Using butt ugly column names here, to make it easier to locate usages
		self.tw_asset = {}
		self.tw_project = {}
		self.tw_sequence = {}
		self.tw_task = {}
		self.tw_taskgroup = {}
		self.tw_user = {}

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
					pass

		self.tw_thumbnail = data['_thumbnail'] # type: str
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
		self.projectname           = data['project.code'] # type: str
		self.tw_project_code       = data['project.code'] # type: str
		self.tw_project_name       = data['project.name'] # type: str
		self.tw_task_id            = data['task.id'] # type: int
		self.tw_status             = data['status'] # type: str
		self.tw_task_status        = data['task.status'] # type: str
		self.tw_task_retired       = data['task.retired'] # type: bool

		self[_.task_linktype]     = data.pop('data_type') # type: str
		self.tw_data_type          = self[_.task_linktype]

		#self.tw_day_name           = data.pop('day_name') # type: str
		self.tw_week               = data.pop('week') # type: int
		self.tw_fetched            = data.pop('fetched')
		self.tw_asset_type         = data['asset.type']

		self[_.tw_comment_required] = data['comment_required']
		self[_.tw_comment_missing]  = data['comment_missing']
		self[_.tw_comment_missing_auto] = data[_.tw_comment_missing_auto]

		if qshot._MAC or qshot._FAKE_MAC:
			self.tw_number = -1
		else:
			self.tw_number             = data['taskgroup.number']

		self._name = (
			u'{tw_project_code} - {tw_taskgroup_category}'
			u' / {tw_taskgroup_label} / {task}'
			u' ({tw_user[shortname]}, {tw_date}, {tw_hours} hrs)'
			.format(task = self.tw_task['code'] or 'NO TASK',
					**self.__dict__))

	def copy(self):
		return self.__class__(self._db_row)

	def __repr__(self):
		return _encode_str(u"<%s '%s' at %s>" % (
		    self.__class__.__name__,
		    self._name.encode(errors='xmlcharrefreplace'),
		    hex(id(self)),
		))

	def getattr(self):
		raise ArithmeticError('No way, Jose!')

class QClockRow(QClockData): # qr
	def __init__(self, data):
		self._thumbnail = data['tw_thumbnail'] # type: str
		self.qr_taskgroup_category = data['tw_taskgroup_category'] # type: str
		self.qr_taskgroup_label    = data['tw_taskgroup_label'] # type: str
		self.qr_project_name       = data['tw_project_name'] # type: str
		self.qr_data_type          = data['tw_data_type'] # type: str
		self.qr_name               = data['tw_name'] # type: str
		self.code                  = data['tw_code'] # type: str # can't be qr_code because QGrid is stupid
		self.qr_code                  = data['tw_code'] # type: str # Jo is stoopid
		#self.qr_icon                = data['icon']
		self.id                    = data['tw_id'] # type: int
		self._QUERY                = data['_QUERY'] # type: str
		self.qr_week               = data['tw_week'] # type: int
		self.qr_task               = data['tw_task'] # type: dict
		self.qr_step               = data['tw_step'] # type: str
		self.shittBallZ            = data['tw_step'] # type: str
		self.qr_workstatus         = data['tw_status'] # type: str
		self.qr_taskstatus         = data['tw_task_status']
		self.qr_fetched            = data['tw_fetched'] # type: dt.datetime
		self.qr_projectname        = data['projectname'] # type: dict

		self.qr_user                = data['tw_user'] # type: dict
		self.qr_asset               = data['tw_asset'] # type: dict
		self.qr_project             = data['tw_project'] # type: dt.datetime
		self.qr_sequence            = data['tw_sequence'] # type: dt.datetime
		self.qr_taskgroup           = data['tw_taskgroup'] # type: dict
		self.qr_asset_type          = data['tw_asset_type'] # type: dict
		self.qr_number              = data['tw_number'] # type: dict
		self.qr_days = {} # type: dict[str, TaskWorkEntry]

		self.qr_task_status                 = data['tw_task']['status']
		if not qshot.REST:
			# FixMe: SQL query needs to be updated in stable branch
			self.qr_task_usernames              = data['tw_task']['usernames']
			self.qr_task_project                = data['tw_task']['project']
			self.qr_task_project_id             = data['tw_task']['project_id']
			self.qr_taskgroup_project           = data['tw_taskgroup']['project']
			self.qr_taskgroup_project_id        = data['tw_taskgroup']['project_id']

		self.qr_task_code                   = data['tw_task']['code']
		self.qr_task_retired                = data['tw_task']['retired']
		try:
			self.qr_task_thumbnail          = data['tw_task']['thumbnail']
		except:
			self.qr_task_thumbnail         = {}
		self.qr_task_step                   = data['tw_task']['step']
		self.qr_task_id                     = data['tw_task']['id']
		self.qr_task_link_type              = data['tw_task']['link_type']

		self.qr_taskgroup_category           = data['tw_taskgroup']['category']
		try:
			self.qr_taskgroup_category_number    = data['tw_taskgroup']['category_number']
		except :
			self.qr_taskgroup_category_number = -666
		self.qr_taskgroup_ended              = data['tw_taskgroup']['ended']
		self.qr_taskgroup_id                 = data['tw_taskgroup']['id']
		self.qr_taskgroup_label2             = data['tw_taskgroup']['label']
		self.qr_taskgroup_number             = data['tw_taskgroup']['number']

	def __repr__(self):
		return _encode_str(u"<QClockRow '%s'>" % self.qr_name)

class ActivityPanelProject(QClockData):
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

	def __repr__(self):
		return _encode_str(u"<ActivityPanelProject %s/%s at %s>" % (
		    self.pp_code, self.pp_id, hex(id(self)),
		))


class ActivityPanelTaskGroup(QClockData):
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
		if not key.startswith('tgrp_') and key!='_debug_info':
			# this is so fucking stupid
			qshot.RAISE_HELL(key)
			key = 'tgrp_' + key
		return self.__dict__[key]
	__getitem__ = __getattr__

	def __repr__(self):
		return  _encode_str(
		    u'<ActivityPanelTaskGroup {project_code}: {category} / {label} ({number})'
		    .format(**self._data)
		)

class TaskGroupDefaultCategory(QClockData):
	pass

class TaskGroupDefault(QClockData):
	pass


class ActivityPanelTask(QClockData):
	"""Dict-like class that holds data for task entitity fetched from
	database. All keys are prefixed with `tt_` for debug purposes. This will
	eventually be removed`"""
	def __init__(self, data):
		self.tt_link_type = data['link_type'] # type: str
		self.tt_link_name = data['link_name']
		self.tt_status    = data['status'] # type: str
		self.tt_id        = data['id'] # type: int
		self.tt_code      = data['code'] # type: str
		self.tt_project_id= data.get('project_id', -1) # type: int
		self.tt_project_code= data.get('projectname', 'foo') # type: str

	def __repr__(self):
		return _encode_str(u"<ActivityPanelTask %s/%s at %s>" % (
		    self.tt_code, self.tt_id, hex(id(self)),
		))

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


class DayPlaceHolder(QClockData):
	pass
