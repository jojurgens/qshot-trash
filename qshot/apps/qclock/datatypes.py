import datetime as dt
from qshot.qsix import unicode, basestring

import qshot.thumbnail
from qshot import sdict, TYPE_CHECKING
from qshot.config.tasks.step import STEPS3
from .config import TASK_TYPES
from .config import columnkeys as _
from qshot.sql.base import _encode_str

if TYPE_CHECKING:
	import datetime as dt
	import qshot.icons2 as qicons
	import sqlalchemy.engine.row

# We're in the middle of a major refactor here, so please ignore butt ugly
# code and hope that Jo doesn't disappear in the river before he's done

class TaskWorkEntry(sdict):
	def __init__(self, data):
		# type: (dict) -> None # or actually sqlalchemy.engine.row.Row
		IDE_NAV_HELPERS = [
			_.tw_asset    ,
			_.tw_project  ,
			_.tw_sequence ,
			_.tw_task     ,
			_.tw_taskgroup,
			_.tw_user     ,
			_.tw_date     ,
			_.tw_hours    ,
			_.tw_comment  ,
			_.tw_status   ,
			_.tw_id,
			_.tw_week,
			_.tw_thumbnail,
			_.tw_code,
			_.tw_name,
			_.tw_step,
			_.tw_worktype,
			_.tw_entity_type,
			'_tw_pretty_name'
		] # type: ignore

		self._db_row = data.copy()
		if qshot._MEGA_TW_REFACTOR:
			# Generate a code based on project, task, task group information
			# FixMe: This should be set in db
			code_elements = [
				data['project.name'] or data['project.code'] or 'UNKNOWN_PROJECT'
			]
			if data['task.code'] == data['taskgroup.category'] + ' - ' + data['taskgroup.label']:
				code_elements.append(data['task.code'])
			else:
				code_elements.extend([
					data['taskgroup.category'] + ' - ' + data['taskgroup.label']
				])
			# ..............................................................................

			# Decide worktype based on what kind of activity/task this is
			# FixMe: This should be set in db
			if not data['task.link_type']:
				qshot.RAISE_HELL('')
			if not data['task.link_type'] or data['task.link_type'].lower()=='qore':
				#assert _.tw_worktype # nav helper
				if not data['taskgroup.category']:
					qshot.RAISE_HELL(_.tw_worktype)
					data[_.tw_worktype] = 'ERROR NO CATEGORY 15744'
				elif (data['taskgroup.category'].lower() in ('administrasjon', 'administrasjon', 'it')):
					data[_.tw_worktype] = 'Studio Activities'
				else:
					data[_.tw_worktype] = 'Project Activities'
			else:
				data[_.tw_worktype] = '%s Tasks' %  data['task.link_type'].capitalize()
			# ..............................................................................
			date = data.pop('date')
			if isinstance(date, basestring):
				try:
					date = dt.datetime.strptime(date, '%Y-%m-%d').date()
				except:
					qshot.report_exception()
					date = dt.date(1975, 1, 3)
			# ..............................................................................

			self.code     = '/'.join(code_elements)
			self.date     = date
		else:

			if qshot.database_config().sqlite and isinstance(data['date'], str):
				self.date = dt.datetime.strptime(data['date'], '%Y-%m-%d')
			else:
				self.date = data.pop('date') # type: dt.datetime

		self.day_name = self.date.strftime('%a')
		self.week     = self.date.isocalendar()[1]
		self.month    = self.date.month
		self.year     = self.date.year

		self.entity_type = 'TaskWork'
		self.worktype = data.pop(_.tw_worktype)

		self.asset     = AsssetEntry()
		self.project   = ProjectEntry()
		self.sequence  = SequenceEntry()
		self.taskgroup = TaskGroupEntry()
		self.user      = UserEntry()
		self.task      = TaskEntry()
		self.task.taskgroup = TaskGroupEntry()

		#self.status             = data['task.status'] # type: str
		for k, v in data.copy().items():
			if '.' in k:
				if k.startswith('task_taskgroup'):
					self.task.taskgroup[k.split('.')[-1]] = v
					data.pop(k)
				if k in (
				    #'task.category_number',
				    #'taskgroup.category_number',
				    'taskgroup_id=Task.taskgroup_id'
				):
					continue
				try:
					k1, k2 = str(k).split('.')
					self[k1][k2] = v
					self[k1]['entity_type'] = k1.capitalize()
					data.pop(k)
				except:
					self

		self._thumbnail         = data.pop('_thumbnail') # type: str
		self.id                 = data.pop('id') # type: int
		self.code               = data.pop('code') # type: int
		self.name               = data.pop('name') or '' # type: str

		self.step               = data.pop('step') or '' # type: str
		self.hours              = data.pop('hours') or 0.0 # type.float
		self.comment            = data.pop('comment') or '' # type: str

		if not qshot._MEGA_TW_REFACTOR:
			self.week = data.pop('week') # type: int

		self.status          = data.pop('status')

		# Since these are merged afterwards by task id, we will discard a lot of
		# days-specific data from each TaskWorkEntry
		for k in [
			'created_at', 'created_by_str', 'updated_at', 'updated_by_str',
			'_metadata', 'debug', 'entity_name', 'match_nfi_category', 'match_number',
			'match_project_id', 'match_taskgroup_id', 'match_taskgroupdefault_id',
			'stupidError', 'sync_errors', 'sync_status', 'taskgroup_id',
			'tw_cached_tg_name', 'tw_project', 'username'
		]:
			data.pop(k, None)
		if data:
			self._unused_data = data

		self._tw_pretty_name = (
			u'{project[code]} - {taskgroup[category]}'
			u' / {taskgroup[label]} / {task_or_no_task}'
			u' ({user[shortname]}, {date}, {hours} hrs)' .format(
				task_or_no_task = self[_.tw_task]['code'] or 'NO TASK', **self.__dict__
			))

	def copy(self):
		return self.__class__(self._db_row)

	def __repr__(self):
		return _encode_str(u"<%s '%s' at %s>" % (
		    self.__class__.__name__, self.code, hex(id(self)),
		))

	def getattr(self):
		raise ArithmeticError('No way, Jose!')


class _LinkedEntity(qshot.sdict):
	def __repr__(self):
		return _encode_str(
			u'<%s %s/%s at %s>' % (
				self.__class__.__name__, self.code, self.id, hex(id(self))
			)
		)
class ProjectEntry(_LinkedEntity):
	pass
class AsssetEntry(_LinkedEntity):
	pass
class SequenceEntry(_LinkedEntity):
	pass
class TaskEntry(_LinkedEntity):
	pass
class TaskGroupEntry(_LinkedEntity):
	pass

class UserEntry(_LinkedEntity):
	def __repr__(self):
		return _encode_str(
			u'<%s %s/%s at %s>' % (
				self.__class__.__name__, self.shortname, self.id, hex(id(self))
			)
		)

class DayPlaceHolder(sdict):
	def __repr__(self):
		return  _encode_str(
			u'<%s %s/%s %s at %s>' % (
				self.__class__.__name__, self.project.code, self.taskgroup.code,
				self.date.strftime('%Y-%m-%d'), hex(id(self))
			)
		)


class QClockRow(sdict): # qr
	def __init__(self, data):
		# type: (TaskWorkEntry) -> None
		IDE_NAV_HELPERS = [
			_.qr_worktype   ,
			_.qr_name       ,
			_.qr_code       ,
			_.qr_week       ,
			_.qr_task       ,
			_.qr_task_status,
			_.qr_step       ,
			_.qr_status     ,
			_.qr_user       ,
			_.qr_asset      ,
			_.qr_project    ,
			_.qr_sequence   ,
			_.qr_taskgroup  ,
			_.qr_days
		] # type: ignore
		_orig_data = data
		self._db_row = data._db_row.copy()
		data = {
			k: v for k, v in data.__dict__.items() if k not in (
				'_db_row', '_tw_pretty_name', '_unused_data'
		)}

		self.days = {} # type: dict[str, TaskWorkEntry | DayPlaceHolder]
		if _.tw_thumbnail in data:
			self._thumbnail   = data.pop(_.tw_thumbnail)
		else:
			self._thumbnail   = data.pop('_thumbnail') # type: str

		self.worktype  = data.pop(_.tw_worktype) # type: str
		self.code      = data.pop(_.tw_code)       # type: str
		self.name      = data.pop(_.tw_name)       # type: str
		self.step      = data.pop(_.tw_step)       # type: str
		self.status    = data['status']            # type: str
		self.task_status=data[_.tw_task]['status']
		self.task      = data.pop(_.tw_task)       # type: TaskEntry
		self.user      = data.pop(_.tw_user)       # type: UserEntry
		self.project   = data.pop(_.tw_project)    # type: ProjectEntry
		self.sequence  = data.pop(_.tw_sequence)   # type: SequenceEntry
		self.taskgroup = data.pop(_.tw_taskgroup)  # type: TaskGroupEntry
		self.asset     = data.pop(_.tw_asset)      # type: AsssetEntry
		self._QUERY    = data.pop('_QUERY', 'BOOGERS')        # type: str

		self._unused_data = data

	def __repr__(self):
		return _encode_str(u"<QClockRow '%s'>" % self[_.qr_code])

	def __getitem__(self, key):
		if key.startswith('qr_'):
			return self.__dict__[key[3:]]
		return self.__dict__[key]



# **************************************************************************************


class ActivityPanelProject(sdict):
	"""Dict-like class that holds data for project entities fetched from
	database. All keys are prefixed with `pp_` for debug purposes. The prefix will
	eventually be removed`"""
	def __init__(self, data):
		self._db_row = data.copy()

		self.pp_id           = data.pop('id')     # type: int
		self.pp_code         = data.pop('code')   # type: str
		self.pp_name         = data.pop('name')   # type: str
		self.pp_status       = data.pop('status') # type: str
		self.pp_icon         = data.pop('icon')   # type: qicons.Icon
		self.pp_is_qshot     = data.pop(_.project_is_qshot)  # type: bool
		self.pp_project_type = data.pop('project_type') # type: str
		self._unused_data = data

	def __getattr__(self, key):
		if not key.startswith('pp_'):
			return self.__dict__['pp_'+key]
		return self.__dict__[key]
	__getitem__ = __getattr__

class ActivityPanelTaskGroup(sdict):
	"""Dict-like class that holds data for taskgroup entitity fetched from database.

	All keys are prefixed with `tgrp_` for debug purposes. This prefix will eventually be removed
	"""
	def __init__(self, data):
		self._data = data
		self.tgrp_version     = data.pop('version') # type: str
		self.tgrp_category    = data.pop('category') # type hinting gets confused if this is set to str!
		self.tgrp_code        = (
			data.pop('tdef_code') if data['tg_code'] in (None, '', '-')
			else data.pop('tg_code')
		)  # type: str
		self.tgrp_label       = data.pop('label')               # type: str # type hinting gets confused if this is set to str!
		self.tgrp_number      = data.pop('number')              # type: int
		self.tgrp_id          = data.pop('id')                  # type: int
		self.tgrp_project_id  = data.pop('project_id')          # type: int
		self.tgrp_project_tb  = data.pop('project_tb', None)    # type: int | None
		self.tgrp_project_code= data.pop('project_code')        # type: str
		self.tgrp_qshot_type  = data.pop('qshot_type')          # type: str
		self.tgrp_asset_type  = data.pop('asset_type')          # type: str
		self.tgrp_step        = data.pop('step')                # type: str
		self.tgrp_ended       = data.pop('ended')               # type: bool
		self.tgrp_icon        = data.pop('icon')                # type: bool
		self.tgrp_category_number = data.pop('category_number') # type: int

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
		    u'<ActivityPanelTaskGroup {tgrp_project_code}: {tgrp_category} / {tgrp_label} ({tgrp_number})'
		    .format(**self.__dict__)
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
