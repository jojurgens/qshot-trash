from qshot.qsix import unicode
from qshot import sdict, TYPE_CHECKING, _QCLOCK_VERSION
from qshot.config.tasks.step import STEPS3
from qshot import icons2 as qicons
from qshot.qt import qtawesome
from .config import TASK_TYPES

if TYPE_CHECKING:
	from .api.mega_shitball_query import MegaQueryRow

class EntityData(sdict):
	def __init__(self, data):
		self.ent_id = data['id'] # type: int
		self.ent_code = data['code'] # type: str
		self.ent_entity_type = data['entity_type'] # type: str

class ProjectData(sdict):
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

class TaskGroupData(sdict):
	"""Dict-like class that holds data for taskgroup entitity fetched from database.

	All keys are prefixed with `tg_` for debug purposes. This prefix will eventually be removed
	"""
	def __init__(self, data):
		self._data = data
		self.tg_version     = data['version'] # type: str
		self.tg_category    = data['category'] # type hinting gets confused if this is set to str!
		self.tg_code        = (data['tdef_code']
							   if data['tg_code'] in (None, '', '-') else data['tg_code'])  # type: str # tenp hack
		self.tg_label       = data['label'] # type hinting gets confused if this is set to str!
		#self.tg_number      = data['number']
		self.tg_id          = data['id']
		self.tg_project_id  = data['project_id']
		self.tg_qshot_type  = data['qshot_type'] # type: str
		self.tg_asset_type  = data['asset_type'] # type: str
		self.tg_step        = data['step'] # type: str
		self.tg_ended       = data['ended'] # type: bool

		self.tg_is_qshot  = self.tg_qshot_type in TASK_TYPES['qshot']
		self.tg_is_active = not self.tg_ended # fixme: also use starting_date?
		self.tg_is_added  = False # ac['id'] in existing_activities_on_qa_hours

		if self.tg_is_qshot:
			if self.tg_qshot_type.lower()=='sequence':
				self.tg_listwidget_group = 'sequence'
			else:
				self.tg_listwidget_group = 'asset'
			step = STEPS3._all.get(self.tg_step)
			if step:
				self._sortkey = (self.tg_qshot_type,
								(self.tg_asset_type or ''),
								step.weight, step.code)
			else:
				self._sortkey = ('zzz', self.tg_step)
		else:
			self._sortkey = ('zzz', self.tg_label)
			self.tg_listwidget_group = 'qore'

		self.tg_icon = _get_activity_type_icon(data) # type: qicons.Icon

	def __getattr__(self, key):
		if not key.startswith('tg_'):
			print(key)
			key = 'tg_' + key
		return self.__dict__[key]

	__getitem__ = __getattr__

	def __repr__(self):
		text = (u'<TaskGroupData {projectname}: {_nfi_category} / {_nfi_name}'
				u' ({_nfi_number})'.format(**self._data))
		return text



class TaskData(sdict):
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


def _get_activity_type_icon(ac):
	qshot_entity_type = (ac['qshot_type'] or '').lower()
	if qshot_entity_type.lower()=='asset':
		asset_type = (ac['asset_type'] or '').lower()
		if asset_type == 'char':
			return qicons.qshot.action_pose
		elif asset_type=='set':
			return qtawesome.icon('ph.house', color='white', opacity=0.7)
		return qicons.shotgun.Asset
	elif qshot_entity_type.lower()=='sequence':
		return qicons.shotgun.Shot
	else:
		return qicons.shotgun.Task


_CAST_QA_ROWS_TO_CLASSES = True
MAP_STUFF = True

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

class QsActivityRow(sdict):
	def __init__(self,
				 data # type: MegaQueryRow | dict
				 ):
		data = {k: v for k, v in data.items()
				if k not in ('day', 'date', 'qore_crap', 'day_name',
							 'created', 'qore_id', 'comment')}
		super(QsActivityRow, self).__init__(data)
		self.tgrow_name = data['qq_name'] # type: str
		self._QUERY = SqlQueryString(self._QUERY)

	def __repr__(self):
		try:
			name = str(self.tgrow_name)
		except:
			name = str(self.tgrow_name.encode(errors='xmlcharrefreplace'))
		return "<QsActivityRow '%s'>" % name

class QsDayEntry(sdict):
	def __init__(self, data):
		if _QCLOCK_VERSION==3:
			asdasdasdasd
		else:
			data2 = {k: data[k] for k in ('activity', 'date',
										 'code', 'hours', 'comment', )}
			data2['daystr'] = data2['date'].strftime('%a').lower()
			data2['activity_label'] = data2['activity']
			self.dd_activity_label = data2['activity_label'] # type: str
			self.dd_code = data['code'] # type:
		super(QsDayEntry, self).__init__(data2)

	def __repr__(self):
		safestr = self.dd_activity_label.encode(errors='xmlcharrefreplace')
		return (u"<QsDayEntry '{activity_label_safe} {username} {daystr} {hours}'>"
				.format(activity_label_safe=safestr, **self))

class QsTaskworkRow(sdict):
	def __init__(self, data):
		super(QsTaskworkRow, self).__init__(data)
		self.twrow_code = data['code'] # type: str
		self.twrow_id = data['id'] # type: str

	def __repr__(self):
		safestr = self.twrow_code.encode(errors='xmlcharrefreplace')
		return (u"<QsTaskworkRow '{code} ({id})'>"
				.format(code = self.twrow_code.encode(errors='xmlcharrefreplace'),
						id = self.twrow_id))