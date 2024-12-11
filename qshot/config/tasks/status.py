"""
Defines classes and functions for managing statuses.
Includes the `Status` and `Statuses` classes for creating and handling status objects,
and functions to retrieve statuses based on entity types and projects.

- Classes:
  - `Status`: Represents a single status with code, name, icon, and weight.
  - `Statuses`: Manages a collection of Status instances.
  - `GalleryStatuses`: Manages a collection of Status instances for gallery entities.

- Functions:
  - `get_statuses(entity_type, projectname, step='', caller='')`:
     Retrieves statuses for a given entity type and project.
  - `get_all_statuses()`:
     Returns a list of all available statuses.
  - `get_status_color(status, projectname='', qcolor=False)`:
    Returns the color associated with a status.
  - `get_status_name_icon_weight(status, imgsrc=False)`:
    Returns the name, icon, and weight of a status.
  - `get_status_groups()`:
    Returns a dictionary of status groups - such as 'Not started', 'Working', 'Done', etc.
  - `get_status_name_icon_weight(status, imgsrc=False)`:
    Returns the name, icon, and weight of a status.

- Variables
  - `STATUS_WAITING`: List of status codes representing waiting statuses - *wtg, rdy*.
  - `STATUS_WORKING`: List of status codes representing working statuses - *ip, tfix, rev, rej*.
  - `STATUS_FINAL`: List of status codes representing final statuses - *apr, fin, omt*.
  - `STATUS_NOT_FINAL`: List of status codes not considered final - * wish, apr, fin, omt*.
  - `STATUS_GROUPS`: Dictionary grouping statuses into categories - *Not Started, Working, Done*, etc.
  - `STATUS_GROUPS_ORDER`: List defining the order of status groups - *Not Started, Working, Done*, etc.
  - `STATUSES`: Instance of `Statuses`, initialized with default statuses.
  - `GALLERY_STATUSES`: Instance of `GalleryStatuses`.

  ::
     [
          ('Not started', [<Status wtg>, <Status rdy>, <Status smhld>]),
          ('Working', [<Status ip>, <Status rej>, <Status tfix>, <Status tchk>, <Status hld>,  etc]),
          ('Work/Approval', [<Status ip>, <Status rej>, <Status view>, <Status rev>]),
          ('Work/Apr/Done', [<Status ip>, ... <Status apr>, <Status fin>, <Status omt>]),
          ('Approval', [<Status view>, <Status rev>]),
          ('Done', [<Status wish>, <Status apr>, <Status fin>, <Status omt>]),
          ('Not Done', [<Status wtg>, <Status rdy>, etc>])
    ]

"""
from __future__ import division
from qshot.qsix	import basestring, long

__all__ = ['Status', 'Statuses', 'GalleryStatuses', 'get_statuses', 'get_all_statuses',
           'get_status_color', 'get_status_name_icon_weight', 'get_status_groups',
           'STATUS_GROUPS', 'STATUSES', 'GALLERY_STATUSES',
		   'STATUS_WAITING', 'STATUS_WORKING', 'STATUS_FINAL', 'STATUS_NOT_FINAL']


# This module is used by qshot.api.rest, which needs to be able to run without Qt.
# Some functions require `qshot.qt.style`, but do not import it up here.
import qshot
import qshot.constants as c
import qshot.icons2 as _qicons
import qshot.core._timing as _timing
try:
	import qshot.config.tasks.step_status_config as stconf
	from qshot.config.tasks.step_status_config import STEP_STATUS_CONFIG, get_step_icon
	import qshot.config.tasks.step as cnf_step # circular import
except:
	# goddamn py3 import problem - try the old way
	from . import step_status_config as stconf
	from .step_status_config import STEP_STATUS_CONFIG, get_step_icon
	from . import step as cnf_step # circular import


_ = qshot.sdict
STATUS_WAITING = ['wtg','rdy']
STATUS_WORKING = ['ip', 'anim_ready', 'tchk', 'tfix', 'rev', 'rej']
STATUS_FINAL = ['apr', 'fin','omt']
STATUS_NOT_FINAL = STATUS_WAITING + STATUS_WORKING + ['rev']


STATUS_GROUPS = {
    'Not started':  ['wtg', 'rdy', 'smhld','urg', 'stop'],
    'Working':      ['ip', 'wait', 'rej', 'tfix', 'tchk', 'hld',
                     'pend', 'started', 'run', 'cloud_pend', 'cloud_run',
                     'prv_ip', 'prv_fin'],
    'Approval':     ['view', 'rev'],
    'Done':         ['wish', 'apr', 'fin', 'omt']
    }
STATUS_GROUPS['Work/Approval'] = STATUS_GROUPS['Working'] + STATUS_GROUPS['Approval']
STATUS_GROUPS['Approval/Done'] = STATUS_GROUPS['Approval'] + STATUS_GROUPS['Done']
STATUS_GROUPS['Work/Apr/Done'] = STATUS_GROUPS['Working'] + STATUS_GROUPS['Approval'] + STATUS_GROUPS['Done']
STATUS_GROUPS['Not Done']      = (STATUS_GROUPS['Not started'] + STATUS_GROUPS['Working']
                                  + STATUS_GROUPS['Approval'])

##STATUS_GROUPS = qshot.odict()
##STATUS_GROUPS['Not started'] =  ['wtg', 'rdy', 'smhld','urg']
##STATUS_GROUPS['Working'] =      ['ip', 'rej', 'tfix', 'tchk', 'hld',
##                                'pend', 'started', 'run', 'cloud_pend', 'cloud_run',
##                                'prv_ip', 'prv_fin']
##STATUS_GROUPS['Work/Approval'] = None
##STATUS_GROUPS['Work/Apr/Done'] = None
##STATUS_GROUPS['Approval/Done'] = None
##STATUS_GROUPS['Approval']      = ['view', 'rev']
##STATUS_GROUPS['Done']          = ['wish', 'apr', 'fin', 'omt']
##STATUS_GROUPS['Not Done']      = None
##
##STATUS_GROUPS['Work/Approval'] = STATUS_GROUPS['Working'] + STATUS_GROUPS['Approval']
##STATUS_GROUPS['Approval/Done'] = STATUS_GROUPS['Approval'] + STATUS_GROUPS['Done']
##STATUS_GROUPS['Work/Apr/Done'] = STATUS_GROUPS['Working'] + STATUS_GROUPS['Approval'] + STATUS_GROUPS['Done']
##STATUS_GROUPS['Not Done']      = (STATUS_GROUPS['Not started'] + STATUS_GROUPS['Working']
##                                  + STATUS_GROUPS['Approval'])

STATUS_GROUPS_ORDER = ['Not started', 'Working', 'Work/Approval', 'Work/Apr/Done',
                       'Approval/Done', 'Approval', 'Done', 'Not Done']


class Status(qshot.sdict):
	"""
    Represents a *single* status in the pipeline.

    Attributes:
        `code` (str): The unique code for the status (e.g., 'ip', 'fin').
        `name` (str): The display name of the status.
        `icon` (Icon): The icon associated with the status.
        `weight` (int): The weight used for sorting statuses.
        `steps` (list): List of steps this status is associated with.
        id (int): Unique identifier for the status instance.
	"""
	entity_type = 'Status'
	__status_ids = 0
	def __init__(self, code, name='', weight=None, icon=None, steps=None, unique=False):
		self.code = code
		self.name = name or code
		self.progress = None
		self._args = locals().copy()

		if isinstance(icon, _qicons.Icon):
			self.icon = icon
		elif isinstance(icon, basestring) and icon.startswith('qicons'):
			tokens = icon.split('.')
			try:
				self.icon = getattr(_qicons, tokens[1])['.'.join(tokens[2:])]
			except:
				self.icon = _qicons.shotgun.Task
		else:
			# No icon defined. Usually, tasks have a lot of specific statuses,
			# whereas shots, assets, etc have statuses which correspond with
			# the various task steps. So, first see if there's a step icon with
			# the same name. Otherwise, current status will just get the default
			# Shotgun task icon
			## icon qshot.RAISE_HELL('icon path')
			step = [x for x in cnf_step.get_steps('Asset', '') if x.code==code]
			if not step:
				step = [x for x in cnf_step.get_steps('Shot', '') if x.code==code]
			if not step:
				step = [x for x in cnf_step.get_steps('Sequence', '') if x.code==code]
			if step:
				self.icon = step[0].icon
			else:
				self.icon = _qicons.shotgun.Task

		self.steps = steps
		self.weight = weight

		self.id = self.__class__.__status_ids # is this same as status.weight?
		self.__class__.__status_ids += 1

	def __str__(self):
		return self.code

	def __repr__(self):
		return '<Status %s>' % self.code

	def __deepcopy__(self, memo):
		#return Status(self.code, self.name, self.weight)
		return {'code': self.code, 'name': self.name,
		        'entity_type': 'Status', 'id': self.id}

	"""
	Fix later - sorting list of statuses etc
	def __gt__(self, other):
		self

	def __gte__(self, other):
		self

	def __lt__(self, other):
		self

	def __lte__(self, other):
		self
	"""

	@property
	def ID(self):
		qshot.RAISE_HELL('Status.ID')
		return {'entity_type': self.entity_type, 'code': self.code, 'id': self.id}


class Statuses(qshot.sdict):
	"""
    Manages a collection of Status instances.

    Attributes:
        `_status_by_code`: Dict of statuses indexed by code.
        `_status_by_name`: Dict of statuses indexed by name.
        `_status_by_weight`: List of statuses sorted by weight.
	"""
	class _NoneStatus(object):
		code = None
		name = None
		steps = None
		weight = 666

		@property
		def icon(self):
			return _qicons.gui.transparent

	_none = _NoneStatus()
	_projects = {}
	_tasks = []
	_inited = []

	def __init__(self, statuses=None, version=1):
		self._statuses = statuses or self._default_statuses()
		self._version = version
		self._instance_inited = False # strange new bug

	def __getattr__(self, key):
		if not self._inited:
			# Why are we delaying setting the statuses on this class?
			# 2022: Oh, I think I remember now. We need to make sure
			# QApplication has started before creating QPixmaps etc
			self._init()
		return self.__dict__[key]
	__getitem__ = __getattr__

	def __resumains__(self, key):
		if not self._inited:
			self._init()
		return key in self.__dict__

	def _default_statuses(self):
		return stconf.STATUS_CONFIG

	def _init(self):
		statuses = self._default_statuses()
		self._status_by_code, self._status_by_name, self._status_by_weight = {}, {}, []
		for i, s in enumerate(statuses):
			kwargs = {}
			if len(s)==3:
				if isinstance(s[2], dict):
					kwargs = s[2]
				else:
					kwargs['icon'] = s[2]
			if self._version==2:
				s = Status2(code=s[0], name=s[1], weight=i+1, **kwargs)
			else:
				s = Status(code=s[0], name=s[1], weight=i+1, **kwargs)
			self._status_by_code[s.code] = s
			self._status_by_name[s.name] = s
			self._status_by_weight.append(s)

		self._status_by_code['none'] = Status(code='', name='', weight=-1)
		self._status_by_name['none'] = self._status_by_code['none']
		self._status_by_weight.append(self._status_by_code['none'])

		self._icons = {st.code: st.icon for st in self._status_by_code.values()} # type: dict[str, _qicons.Icon]
		# add all step icons
		self._icons.update(get_step_icon(None))

		self.__dict__.update(self._status_by_code)
		self.__dict__.update(self._status_by_name)
		self.__class__._inited = True
		self._instance_inited = True

	def get_statuses(self, statuses):
		if not self._inited:
			self._init()
		return [getattr(self, st) for st in statuses]

	def get_icons(self, statuses):
		qshot.RAISE_HELL('Statuses.get_icons')
		if not self._inited:
			self._init()
		return [getattr(self, st) for st in statuses]

	def get(self, key, default=None):
		"""::

            >>> statuses = Statuses()
            >>> ip = statuses.get('ip')
            >>> ip
            <Status ip>
            >>> ip.__dict__
            {'code': 'ip',
             'name': 'In Progress',
             'progress': None,
             'icon': Icon('{...}icons/qshot/status/sg_ip_yellow.png'),
             'steps': None,
             'weight': 9,
             'id': 85}
            >>> statuses.get('foo', 'bar')
            'bar'
		"""
		if not self._inited or '_status_by_code' not in self.__dict__: # some silly bug
			self._init()
		if default is None:
			default = self._none
		return self.__dict__.get(key, default)

	def __getattr__(self, key):
		if not self._instance_inited:
			self._init()
		return super(Statuses, self).__getattr__(key)


class GalleryStatuses(Statuses):
	def _init(self):
		super(GalleryStatuses, self)._init()

	def _default_statuses(self):
		statuses = ['rev',
		            'view',
		            'vwd',
		            'apr',
		            'rej',
		            'ign']
		statuses = [x for x in stconf.STATUS_CONFIG if x[0] in statuses]
		return statuses

	def statuses(self):
		if not self._inited:
			self._init()
		statuses = []
		for code, name, icon in self._statuses:
			statuses.append(STATUSES.get(code))
		return statuses

	def __getitem__(self, key):
		return self.get(key)

import time

# todo: gettings task statuses over and over again. Need to chache it
def get_all_statuses():
	return get_statuses('ALL','ALL')

def get_statuses(entity_type, projectname, step='', caller=''):
	"""
	Retrieves list of statuses for a given entity type and project. ::

	    >>> get_statuses('Asset', 'big_buck_bunny')
	    [<Status design>, <Status model>, <Status look>, ...]

    Pass `step` (str) to show statuses for a specific step.
	"""
	if not STATUSES._inited:
		STATUSES._init()

	if entity_type in ('Task', c.DEADLINE_ENTITY_TYPE):
		task_statuses = STEP_STATUS_CONFIG.tasks \
		                                  .get(projectname, {})\
			                              .get('status', {}) \
		                                  .get('Task', {})
		if not step:
			# Get statuses for ALL steps - some steps may have different steps
			# (Qube statuses on various render steps, for example)
			codes = []
			for stp, statuses in task_statuses.items():
				if stp == 'editotial':
					# This step has a lot of custom statuses we don\t want to show elsewhere
					pass
				else:
					codes.extend(statuses)
			codes = sorted(set(map(str, codes)))
		else:
			codes = task_statuses.get(step)
		if not codes:
			codes = STEP_STATUS_CONFIG.tasks.default.status
		status_list = sorted(_map_statuslist(codes, step=step), key=lambda st: st.weight)

	elif entity_type in ('Note','Version'):
		status_list = STATUSES._projects.get(projectname, {}).get(entity_type, [])
		if not status_list:
			status_list = _get_cached_statuses(entity_type, projectname)

	else:
		status_list = _get_cached_statuses(entity_type, projectname)

	# Annoying bug on knutsen/shot status - fix later
	for i, st in enumerate(status_list):
		if st is None:
			status_list.pop(i)

	# do some standard cleanup (hacky)
	if step=='design':
		status_list = [st for st in status_list if st.code not in ['tchk','tfix']]
	return status_list


def _get_cached_statuses(entity_type, projectname):
	from qshot.config.tasks.step import get_steps

	if not STATUSES._inited:
		STATUSES._init()

	if entity_type==c.QCLOCK_ENTITY_TYPE:
		return STATUSES._status_by_weight

	# first see if a specific list of statuses have been defined for entities of
	# given type on given project
	if not STATUSES._init:
		STATUSES._init()

	cached_statuses = STATUSES.__class__._projects
	status_list = cached_statuses.get(projectname, {}).get(entity_type, [])
	if status_list:
		return status_list

	if projectname=='ALL':
		status_list = STATUSES._status_by_weight # 2.6.5
	else:
		status_list = STEP_STATUS_CONFIG.status.get(projectname, {}).get(entity_type)
	# was in get_statuses
	#status_list = STEP_STATUS_CONFIG.status.get(projectname, {}).get(entity_type)
	if status_list:
		status_list = status_list[:]
	else: # Just use the default statuses, if any have been defined
		status_list = STEP_STATUS_CONFIG.status.get('default', {}).get(entity_type)
		if not status_list:
			# on most none-task entity types, we use the task steps as statuses
			tm = str(time.time()).split('.')[0]
			if qshot.DEBUGMODE:
				ID = 'DEFAULT %s STATUS ls0wkw - %s' % (entity_type, tm)
				status_list = [ID, 'wtg', 'rdy']
			else:
				status_list = ['wtg', 'rdy']
			status_list.extend(get_steps(entity_type, projectname))
			status_list.extend(['fin', 'omt', 'hld'])
	# cast entries to Status, and set weight
	status_list = _map_statuslist(status_list, unique=True)
	cached_statuses.setdefault(projectname, qshot.sdict())
	cached_statuses[projectname][entity_type] = status_list
	return status_list

def _map_statuslist(status_list, step='', unique=False):
	from qshot.config.tasks.step import Step
	if not STATUSES._inited:
		STATUSES._init()
	for i, st in enumerate(status_list):
		if isinstance(st, str) and st in STATUSES and unique:
			#if unique: # copy existing status to make new unique one
			status_list[i] = Status(code = st,
		                            name = STATUSES[st].name,
		                            weight = i,
		                            icon = STATUSES[st].icon,
		                            unique = True)
		elif isinstance(st, str) and st in STATUSES:
			#else: # reuse existing status
			status_list[i] = STATUSES[st]
		elif isinstance(st, str): # create new status, only name was given
				status_list[i]  =  Status(code = st.lower().replace(' ','_'),
			                              name = st,
			                              weight = i,
			                              icon = None,
			                              unique = True)
		elif (isinstance(st, Status) and unique)\
	         or isinstance(st, Step):
			status_list[i]  =  Status(code = st.code,
		                              name = st.name,
		                              weight = i,
		                              icon = st.icon,
		                              unique = True)
		elif isinstance(st, Status):
			pass

	#-----------------------------------------------------------------------

	# I'm not entirely sure, but I think Status.progress is supposed to be
	# used to calculate the overall progress of an asset/shot based on how
	# many oints we give to each status. This is not in use in Qshot 2x, and
	# not fully implemented in 3x.

	old_range = (0 - len(status_list)+3)
	new_range = (100 - 0)

	progresses = []
	if step.lower()=='editorial':
		# Dunno - something happpens with audio task steps. them not have fin hld etc
		for i, st in enumerate(status_list):
			status_list[i].progress = 0
	else:
		for i, st in enumerate(status_list[:-2]):
			# stupid bug - we are assuming that we actually have more than 3 statuses,
			# and the last 2 are assumed to be hld and omt
			try:
				progress = (((i - 0) * new_range) // old_range) + 0
				progresses.append(progress * -1)
			except:
				progresses.append(0)
		for i, pr in enumerate(progresses):
			status_list[i].progress = pr

	return status_list


def get_status_groups():
	"""
    Get list of statuses grouped by various categories
    representing how far the work on each task has gotten.

       [
          ('Not started', [<Status wtg>, <Status rdy>, <Status smhld>]),
          ('Working', [<Status ip>, <Status rej>, <Status tfix>, <Status tchk>, <Status hld>,  etc]),
          ('Work/Approval', [<Status ip>, <Status rej>, <Status view>, <Status rev>]),
          ('Work/Apr/Done', [<Status ip>, ... <Status apr>, <Status fin>, <Status omt>]),
          ('Approval', [<Status view>, <Status rev>]),
          ('Done', [<Status wish>, <Status apr>, <Status fin>, <Status omt>]),
          ('Not Done', [<Status wtg>, <Status rdy>, etc>])
       ]
	"""
	groups = {}
	all_statuses = dict((st.code, st) for st in get_all_statuses())
	##found = []
	for category, statuses in STATUS_GROUPS.items():
		groups.setdefault(category, [])
		for status in statuses:
			groups[category].append(all_statuses[status])
			##found.append(all_statuses[status])
	##found = sorted(set(found))
	##not_found = [st for st  in all_statuses.values() if st not in found]
	grouplist = [(category, groups[category]) for category in STATUS_GROUPS_ORDER]
	return grouplist


def get_status_color(status, projectname='', qcolor=False):
	import qshot.qt.style as qtstyle
	clr = qtstyle.colors.seqlist_task_status
	show_apr_as_fin = projectname != 'solan2'

	if status in ('hld', 'paused'):
		color = (clr.ip,clr.hld)[clr.show_separate_ip_hld]
	elif status in ('wish', 'fin'):
		color = clr.fin
	elif status == ('apr'):
		color = (clr.ip, clr.fin)[show_apr_as_fin]
	elif status in STATUS_WAITING or status in ('omt', 'ign'):
		color = 180,180,180
	elif status in STATUS_WORKING:
		color = clr.ip
	else:
		color = clr.default
	if isinstance(color, (int, long)):
		color = (color, color, color)

	if qcolor:
		from qshot.qt.QtGui import QColor
		if isinstance(color, basestring):
			color = QColor(color)
		else:
			color = QColor(*color)
	return color # type: qshot.qt.QtGui.QColor|str|tuple


STATUSES =  GALLERY_STATUSES =  STEPS = STEPS3 = None
tm = time.time()
STATUSES = Statuses()
tm = _timing._time_load('  config_tasks.STATUSES', tm)
GALLERY_STATUSES = GalleryStatuses()
tm = _timing._time_load('  config_tasks.GALLERY_STATUSES', tm)


def get_status_name_icon_weight(status, imgsrc=False):
	"""::

        >>> get_status_name_icon_weight('ip')
        ('In Progress',  Icon(.../icons/qshot/status/sg_ip_yellow.png'), 9)
	"""
	statusobj = STATUSES.get(status)
	if isinstance(statusobj, Statuses._NoneStatus):
		return status.capitalize(), '', 666

	status_icon = statusobj.icon.url if imgsrc else statusobj.icon
	if status_icon and imgsrc:
		status_icon = '<img src="%s">' % status_icon

	return statusobj.name, status_icon, statusobj.weight

if __name__=='__main__':
	sabel = get_statuses('Task', 'sabeltann', step='render')
	print('\n'.join(['{weight}/{code}'.format(**st.__dict__) for st in sabel]))

	get_statuses('Task', '')
	get_statuses('Note', '')

	task_status_w_extra_status  = get_statuses('Task', 'elias', 'render')

	galsta = GalleryStatuses()
	galsta['ign']
	sta = get_statuses('Task','odd','projection')

	task_statuses_knutsen  = get_statuses('Task', 'knutsen')
	task_statuses_knutsen_rf  = get_statuses('Task', 'knutsen_REFACTOR')
	task_statuses_knutsen_rf_comp  = get_statuses('Task', 'knutsen_REFACTOR', 'comp')
	task_statuses_solan    = get_statuses('Task', 'solan2')
	take_statuses_solan    = get_statuses('Take', 'solan2')
	shot_statuses_solan    = get_statuses('Shot', 'solan2')
	version_statuses_solan = get_statuses('Version', 'solan2')

	shot_statuses_knut    = get_statuses('Shot', 'knutsen')
	version_statuses_knut = get_statuses('Version', 'knutsen')


	task_statuses = get_statuses('Task', 'knutsen')


	print('solan take:\n\t'     + '\n\t'.join(['%s-%s' % (st.progress, st.code) for st in take_statuses_solan]))
	print('solan shot:\n\t'     + '\n\t'.join(['%s-%s' % (st.progress, st.code) for st in shot_statuses_solan]))
	print('solan version:\n\t'  + '\n\t'.join(['%s-%s' % (st.progress, st.code) for st in version_statuses_solan]))
	print('knuts shot:\n\t'     + '\n\t'.join(['%s-%s' % (st.progress, st.code) for st in shot_statuses_knut]))
	print('knuts version:\n\t'  + '\n\t'.join(['%s-%s' % (st.progress, st.code) for st in version_statuses_knut]))
	print('tasks:        \n\t'  + '\n\t'.join(['%s-%s' % (st.progress, st.code) for st in task_statuses]))

	# assert all are same instances
	for i, st in enumerate(get_statuses('Take', 'solan2')):
		assert st is take_statuses_solan[i]
