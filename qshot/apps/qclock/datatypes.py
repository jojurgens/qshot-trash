import qshot.thumbnail
from qshot.qsix import unicode
from qshot import sdict, TYPE_CHECKING
from qshot.config.tasks.step import STEPS3
from .config import TASK_TYPES

if TYPE_CHECKING:
	import datetime as dt
	import qshot.icons2 as qicons
	import sqlalchemy.engine.row


class TaskWorkEntry(sdict): # tw
	def __init__(self,
				 data # type: sqlalchemy.engine.row.LegacyRow
				 ):
		self._db_row = data
##		data = dict(data)
##		if data['task.thumbnail']:
##			data['task.thumbnail'] = \
##				qshot.thumbnail.extract_thumbnail(data['task.thumbnail'])

		# Using butt ugly column names here, to make it easier to locate usages
		self.tw_asset = {}
		self.tw_project = {}
		self.tw_sequence = {}
		self.tw_task = {}
		self.tw_taskgroup = {}
		self.tw_taskwork = {}
		self.tw_user = {}

		for k, v in data.items():
			if '.' in k:
				k1, k2 = k.split('.')
				self['tw_' + k1][k2] = v
				self['tw_' + k1]['entity_type'] = k1.capitalize()
			else:
				#self[k] = v
				self.tw_taskwork[k] = v

##		if not data['task.link_type'] or data['task.link_type'].lower()=='qore':
##			if data['taskgroup.category'].lower() \
##			   in ('administrasjon', 'administrasjon', 'it'):
##				self.tw_data_type = 'Studio Activities'
##			else:
##				self.tw_data_type = 'Project Activities'
##		else:
##			self.tw_data_type = '%s Tasks' %  data['task.link_type'].capitalize()

##		self.tw_code = '%s/%s/%s/%s' % (
##			data['project.name'] or data['project.code'] or 'zzzZZZzzz',
##			data['task.code'] or 'zzzZZZzzz',
##			data['taskgroup.category'] or 'zzzZZZzzz',
##			data['taskgroup.label'] or 'zzzZZZzzz'
##		)

		self.tw_taskgroup_category = data['taskgroup.category'] or '' # type: str
		self.tw_taskgroup_label    = data['taskgroup.label'] or '' # type: str
		self.tw_created_by_str     = data['created_by_str'] # type: str
		self.tw_id                 = data['id'] # type: int
		self.tw_code               = data['code'] # type: int
		self.tw_name               = data['name'] or '' # type: str
		self.tw_date               = data['date'] # type: dt.datetime
		self.tw_step               = data['step'] or '' # type: str
		self.tw_hours              = data['hours'] or 0.0 # type.float
		self.tw_comment            = data['comment'] or '' # type: str
		self.projectname           = data['project.code'] # type: str
		self.tw_project_code       = data['project.code'] # type: str
		self.tw_project_name       = data['project.name'] # type: str
		self.tw_task_id            = data['task.id'] # type: int
		self.tw_status             = data['task.status'] # type: str
		self.tw_task_retired       = data['task.retired'] # type: bool
		self.tw_data_type          = data['data_type'] # type: bool
##		self.tw_taskgroup_number   = data['taskgroup.number']
##		self.tw_taskgroup_start_date=data['taskgroup.start_date']
##		self.tw_taskgroup_end_date = data['taskgroup.end_date']
##		self.tw_taskgroup_end_date = data['taskgroup.end_date']
##		self.tw_taskgroup_id       = data['taskgroup_id']
##		self.tw_username           = data['username']
##		self.tw_step               = data['step']
##		self.tw__metadata          = data['_metadata']
##		self.tw_project_id         = data['project.id']
##		self.tw_project_tb         = data['project.tb']
##		self.tw_project_fm         = data['project.fm']
##		self.tw_project_start_date = data['project.start_date']
##		self.tw_project_due_date   = data['project.due_date']
##		self.tw_user_id            = data['user.id']
##		self.tw_user_tb            = data['user.tb']
##		self.tw_user_shortname     = data['user.shortname']
##		self.tw_task_status        = data['task.status']
##		self.tw_task_thumbnail     = data['task.thumbnail']
##		self.tw_task_code          = data['task.code']
##		self.tw_task_step          = data['task.step']
##		self.tw_task_status        = data['task.status']
##		self.tw_task_bid_days      = data['task.bid_days']
##		self.tw_task_days_adjust   = data['task.days_adjust']
##		self.tw_task_worked        = data['task.worked']
##		self.tw_task_remaining     = data['task.remaining']
##		self.tw_task_link_type     = data['task.link_type']
##		self.tw_sequence_id        = data['sequence.id']
##		self.tw_sequence_code      = data['sequence.code']
##		self.tw_asset_id           = data['asset.id']
##		self.tw_asset_code         = data['asset.code']
##		self.tw_asset_type         = data['asset.type']
		self._name = (
			u'{tw_project_code} - {tw_taskgroup_category}'
			u' / {tw_taskgroup_label} / {task}'
			u' ({tw_user[shortname]}, {tw_date}, {tw_hours} hrs)'
			.format(task = self.tw_task['code'] or 'NO TASK',
					**self.__dict__))

	def copy(self):
		return self.__class__(self._db_row)

	def __repr__(self):
		return ("<%s '%s' at %s>" % (self.__class__.__name__,
									 self._name.encode(errors='xmlcharrefreplace'),
									 hex(id(self))))

	def getattr(self):
		raise ArithmeticError('No way, Jose!')

class QClockRow(sdict): # qr
	def __init__(self, **data):
##		data2 = {k: v for k, v in data.items()
##				if k in [#'fuckkball',
##						 'id',
##						 #'days',
##						 'icon',
##						 #'_db_row',
##						 #'_name',
##						 #'_QUERY',
##						 #'code',
##						 #'fetched',
##						 #'projectname',
##						 #'tw_comment',
##						 #'tw_created_by_str',
##						 #'tw_data_type',
##						 #'tw_date',
##						 #'tw_hours',
##						 #'tw_id',
##						 #'tw_name',
##						 #'tw_project_code',
##						 #'tw_project_name',
##						 #'tw_task_id',
##						 #'tw_task_retired',
##						 #'tw_taskgroup_category',
##						 #'tw_taskgroup_label',
##						 #' ',
##						 #' ',
##						 #'',
##						 #' ',
##						 #' ',
##						 #' ',
##						 #' ',
##						 #'source',
##						 #'status',
##						 'step',
##						 'week']}
##		super(QClockRow, self).__init__(data2)
		self.qr_taskgroup_category = data['tw_taskgroup_category'] # type: str
		self.qr_taskgroup_label    = data['tw_taskgroup_label'] # type: str
		self.qr_project_name       = data['tw_project_name'] # type: str
		self.qr_data_type          = data['tw_data_type'] # type: str
		self.qr_name               = data['tw_name'] # type: str
		#self.qr_code               = data['code'] # type: str
		self.qr_code                = data['tw_code'] # type: str
		#self.qr_icon                = data['icon']
		self.id                     = data['tw_id'] # type: int
		self._QUERY                 = data['_QUERY'] # type: str
		self.qr_week               = data['tw_week'] # type: int
		self.qr_task               = data['tw_task'] # type: dict
		self.qr_step               = data['tw_step'] # type: str
		self.qr_status             = data['tw_status'] # type: str
		self.qr_fetched            = data['tw_fetched'] # type: dt.datetime
		self.qr_projectname        = data['projectname'] # type: dict

		self.qr_user                = data['tw_user'] # type: dict
		self.qr_asset               = data['tw_asset'] # type: dict
		self.qr_project             = data['tw_project'] # type: dt.datetime
		self.qr_sequence            = data['tw_sequence'] # type: dt.datetime
		self.qr_taskwork            = data['tw_taskwork'] # type: str
		#self.qr_taskgroup           = data['tw_taskgroup'] # type: str
##		self._QUERY = SqlQueryString(data['_QUERY'])

	def __repr__(self):
		try:
			name = str(self.qr_name)
		except:
			name = str(self.qr_name.encode(errors='xmlcharrefreplace'))
		return "<QClockRow '%s'>" % name

class EntityData(sdict):
	def __init__(self, data):
		#self.__dict__ = data
		self.ent_id = data['id'] # type: int
		self.ent_code = data['code'] # type: str
		self.ent_entity_type = data['entity_type'] # type:

class ActivityPanelProject(sdict):
	"""Dict-like class that holds data for project entitity fetched from
	database. All keys are prefixed with `pp_` for debug purposes. This will
	eventually be removed`"""
	def __init__(self, data):
		self.pisseskunk = data
		self.pp_id           = data['id'] # type: int
		self.pp_code         = data['code'] # type: str
		self.pp_name         = data['name'] # type: str
		self.pp_status       = data['status'] # type: str
		self.pp_icon         = data['icon'] # type: qicons.Icon
		self.pp_project_type = data['project_type'] # type: str
		self.pp_is_qshot     = data['qshot']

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
		self.tgrp_code        = (data['tdef_code']
								 if data['tg_code'] in (None, '', '-')
								 else data['tg_code'])  # type: str # temp hack
		self.tgrp_label       = data['label'] # type hinting gets confused if this is set to str!
		#self.tgrp_number      = data['number']
		self.tgrp_id          = data['id']
		self.tgrp_project_id  = data['project_id']
		self.tgrp_qshot_type  = data['qshot_type'] # type: str
		self.tgrp_asset_type  = data['asset_type'] # type: str
		self.tgrp_step        = data['step'] # type: str
		self.tgrp_ended       = data['ended'] # type: bool
		self.tgrp_icon        = data['icon'] # type: bool

		self.tgrp_is_qshot  = self.tgrp_qshot_type in TASK_TYPES['qshot']
		self.tgrp_is_active = not self.tgrp_ended # fixme: also use starting_date?
		self.tgrp_is_added  = False # ac['id'] in existing_activities_on_qa_hours

		if self.tgrp_is_qshot:
			if self.tgrp_qshot_type.lower()=='sequence':
				self.tgrp_listwidget_group = 'sequence'
			else:
				self.tgrp_listwidget_group = 'asset'
			step = STEPS3._all.get(self.tgrp_step)
			if step:
				self._sortkey = (self.tgrp_qshot_type,
								(self.tgrp_asset_type or ''),
								step.weight, step.code)
			else:
				self._sortkey = ('zzz', self.tgrp_step)
		else:
			self._sortkey = ('zzz', self.tgrp_label)
			self.tgrp_listwidget_group = 'qore'

##		self.tgrp_icon = _get_activity_type_icon(data) # type: qicons.Icon

	def __getattr__(self, key):
		if not key.startswith('tgrp_'):
			print(key)
			key = 'tgrp_' + key
		return self.__dict__[key]

	__getitem__ = __getattr__

	def __repr__(self):
		text = (u'<ActivityPanelTaskGroup {projectname}: {_nfi_category} / {_nfi_name}'
				u' ({_nfi_number})'.format(**self._data))
		return text


class ActivityPanelTask(sdict):
	"""Dict-like class that holds data for task entitity fetched from
	database. All keys are prefixed with `tt_` for debug purposes. This will
	eventually be removed`"""
	def __init__(self, data):
		seq, asset = data.get('sequence'), data.get('asset')
		self.tt_link_type = data['link_type'] # type: str
		self.tt_asset     = EntityData(asset) if asset else None # type: EntityData | None
		self.tt_sequence  = EntityData(seq) if seq else None # type: EntityData | None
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
		return '< ... %s>' % brarrfggghjh


class DayPlaceHolder(sdict):
	pass

##class QsDayEntry(sdict):
##	def __init__(self, data):
##		if _QCLOCK_VERSION==3:
##			asdasdasdasd
##		else:
##			data2 = {k: data[k] for k in ('activity', 'date',
##										 'code', 'hours', 'comment', )}
##			data2['daystr'] = data2['date'].strftime('%a').lower()
##			data2['activity_label'] = data2['activity']
##			self.dd_activity_label = data2['activity_label'] # type: str
##			self.dd_code = data['code'] # type:
##		super(QsDayEntry, self).__init__(data2)
##
##	def __repr__(self):
##		safestr = self.dd_activity_label.encode(errors='xmlcharrefreplace')
##		return (u"<QsDayEntry '{activity_label_safe} {username} {daystr} {hours}'>"
##				.format(activity_label_safe=safestr, **self))
##
##class QsTaskWorkEntry(sdict):
##	def __init__(self, data):
##		super(QsTaskWorkEntry, self).__init__(data)
##		self.twrow_code = data['code'] # type: str
##		self.twrow_id = data['id'] # type: str
##
##	def __repr__(self):
##		safestr = self.twrow_code.encode(errors='xmlcharrefreplace')
##		return (u"<QsTaskWorkEntry '{code} ({id})'>"
##				.format(code = self.twrow_code.encode(errors='xmlcharrefreplace'),
##						id = self.twrow_id))