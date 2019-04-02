__all__ = ['Status', 'Statuses', 'GalleryStatuses', 'get_statuses', 'get_all_statuses',
           'get_status_color', 'get_status_name_icon_weight', 'get_status_groups',
           'STATUS_GROUPS', 'STATUSES', 'STATUS_CODES_NAMES', 'GALLERY_STATUSES',
		   'STATUS_WAITING', 'STATUS_WORKING', 'STATUS_FINAL', 'STATUS_NOT_FINAL']
# ------------------------------------------------------------------------------
# set sys.path
import time,os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

from qshot.lib.dicts import sdict, odict
_ = sdict
import qshot.icons2 as _qicons
from . import step as cnf_step # circular import
import qshot._timing as _timing
from qshot.config.tasks.step_status_config import STEP_STATUS_CONFIG, get_step_icon, STATUS_CODES_NAMES

NEW_STYLE_STATUSES = False # No idea what this is
STATUS_WAITING = ['wtg','rdy']
STATUS_WORKING = ['ip', 'anim_ready', 'tchk', 'tfix', 'rev', 'apr', 'rej']
STATUS_FINAL = ['fin','omt']
STATUS_NOT_FINAL = STATUS_WAITING + STATUS_WORKING + ['rev']


# This is used by the shortcut actions in the TaskFilters status menus
# Just putting this here so it is easier to find. Will refactor in Qshot 4
['wtg',   # Not Ready
 'hand',  # Handout
 'rdy',   # Ready
 'urg',   # Ready
 'ip',    # In Progress
 'smhld', # On Hold
 'view',  # View
 'rev',   # To Approval
 'apr',   # Approved
 'rej',   # Rejected
 'tchk',  # TeckCheck
 'tfix',  # TechFix
 'wish',  # WishList
 'fin',   # Final
 #'hld',  # Stopped
 'omt'    # Omit
 ]

STATUS_GROUPS = {
    'Not started':  ['wtg', 'rdy', 'smhld','urg'],
    'Working':      ['ip', 'rej', 'tfix', 'tchk', 'hld',
                     'pend', 'started', 'run', 'cloud_pend', 'cloud_run',
                     'prv_ip', 'prv_fin'],
    'Approval':     ['view', 'rev', 'apr'],
    'Done':         ['wish', 'apr', 'fin', 'omt']
    }
STATUS_GROUPS['Work/Approval'] = STATUS_GROUPS['Working'] + STATUS_GROUPS['Approval']
STATUS_GROUPS['Apr/Done']      = STATUS_GROUPS['Approval'] + STATUS_GROUPS['Done']
STATUS_GROUPS['Work/Apr/Done'] = STATUS_GROUPS['Working'] + STATUS_GROUPS['Approval'] + STATUS_GROUPS['Done']
STATUS_GROUPS['Not Done']      = (STATUS_GROUPS['Not started'] + STATUS_GROUPS['Working']
                                  + STATUS_GROUPS['Approval'])


class Status(sdict):
	entity_type = 'Status'
	STATUS_IDS = 0
	def __init__(self, code, name='', weight=None, icon=None, steps=None, unique=False):
		_status_icons = _qicons.Shotgun().status

		self.code = code
		self.name = name or code
		self.progress = None
		self._args = locals().copy()

		if code=='wtg':
			self.icon = _qicons.qshot.waiting_to_start
		elif code=='hand':
			self.icon = _qicons.qshot.handout
		elif code=='ip':
			self.icon = _qicons.qshot.sg_ip
		elif code=='hld':
			self.icon = _qicons.qshot.stop
		elif code=='smhld':
			self.icon = _qicons.shotgun.hld
		elif code=='tchk':
			self.icon = _qicons.qshot.techCheck
		elif code in ('shoot_done','denoised','resized'):
			self.icon = _qicons.qshot.shoot_done
			self.icon = _qicons.icons.very_happy
			self.icon = _qicons.qshot.sg_task
		#if code=='xsheet':
		#	self.icon = _qicons.filetypes.xml
		elif code=='view':
			self.icon = _qicons.qshot.view
		elif code=='tfix':
			self.icon = _qicons.qshot.techFix
		elif code == 'ign':# ('ign', 'Omit'):
			self.icon = _qicons.shotgun.omt
		elif code == 'urg':# ('ign', 'Omit'):
			self.icon = _qicons.qshot.urgent
		elif code=='vwd':
			self.icon = _qicons.qshot.green_check12
		elif code=='purge':
			self.icon = _qicons.actions.kill
		elif code=='moved':
			self.icon = _qicons.actions.move_files
		elif code=='audio_xsheet_error':
			self.icon = _qicons.qshot.audio_error
		elif code=='audio_error':
			self.icon = _qicons.qshot.audio_skip
		elif code=='audio_fixed':
			self.icon = _qicons.qshot.audio_fx
		elif code=='tv_crowd':
			self.icon = _qicons.qshot.tv_crowd
		elif code=='length_change':
			self.icon = _qicons.qshot.shot_length_change
		elif code=='merge_shots':
			self.icon = _qicons.qshot.shot_merge
		elif code=='split_shots':
			self.icon = _qicons.qshot.shot_split
		elif code=='retime':
			self.icon = _qicons.qshot.shot_retime
		elif code in ('edit_error', 'in_edit'):
			self.icon = _qicons.qshot.edit_error
		elif code=='conform_error':
			self.icon = _qicons.qshot.conform_error
		elif code=='conform_error_fixed':
			self.icon = _qicons.qshot.conform_error_fixed
		elif code in ('cleanup',):
			self.icon = _qicons.qshot.processing
		elif code == 'missing':
			self.icon = _qicons.qshot.movie_missing
		elif code == 'wish':
			self.icon = _qicons.qshot.wish
		elif code == 'new':
			self.icon = _qicons.icons.star
		elif code == 'test':
			self.icon = _qicons.qshot.watermark
		elif code == 'paused':
			self.icon = _qicons.qshot.paused
		elif code == 'unknown':
			self.icon = _qicons.icons.questionmark
		elif code == 'use_cleanup':
			self.icon = _qicons.tasks.cleanup_12
		elif code == 'deflickered':
			self.icon = _qicons.qshot.focus
		elif code == 'autocrop':
			self.icon = _qicons.actions.crop_darkbg
		elif code.lower() == 'design':
			self.icon = _qicons.qshot.design
		elif code.lower() == 'build':
			self.icon = _qicons.actions.hammer_wrench_20x16
		elif code.lower() == 'fix':
			self.icon = _qicons.qshot.stop
		elif code.lower() == 'anim_ready':
			self.icon = _qicons.icons.very_happy
		elif code.lower() == 'prv_ip':
			self.icon = _qicons.shotgun.prw
		elif code.lower() == 'prv_fin':
			self.icon = _qicons.shotgun.prw_apr
		elif code.lower() == 'pend':
			self.icon = _qicons.apps.qube_grey
		elif code.lower() == 'cloud_pend':
			self.icon = _qicons.qshot.cloud_pend
		elif code.lower() == 'cloud_run':
			self.icon = _qicons.qshot.cloud_run
		elif code.lower() == 'started':
			self.icon = _qicons.apps.qube_yellow
		elif code.lower() == 'run':
			self.icon = _qicons.apps.qube
		elif code.lower() == 'redo':
			self.icon = _qicons.actions.redo_red
		elif code.lower() == 'unread': # note
			self.icon = _qicons.icons.star
		elif code.lower() == 'unread': # note
			self.icon = _qicons.icons.star
		elif code.lower() == 'read': # note
			self.icon = _qicons.shotgun.rdy
		elif code.lower() == 'closed': # note
			self.icon = _qicons.actions.lock
		else:
			self.icon = icon or _status_icons(code)

		if 'grey_16' in self.icon:
			# ugly hack for using steps as statuses - eg Model status on Asset
			step = [x for x in cnf_step.get_steps3('Asset', '') if x.code==code]
			if not step:
				step = [x for x in cnf_step.get_steps3('Shot', '') if x.code==code]
			if not step:
				step = [x for x in cnf_step.get_steps3('Sequence', '') if x.code==code]
			if step:
				self.icon = step[0].icon

		if not self.icon:
			self.icon = _qicons.gui.transparent

		self.steps = steps
		self.weight = weight

		if NEW_STYLE_STATUSES:
			# No idea what this is
			if not unique:
				self.id = self.__class__.STATUS_IDS
				self.__class__.STATUS_IDS += 1
			else:
				self.id = None
		else:
			self.id = self.__class__.STATUS_IDS
			self.__class__.STATUS_IDS += 1

	def __str__(self):
		return self.code

	def __repr__(self):
		#if NEW_STYLE_STATUSES:# No idea what this is
		#	if self.id:
		#		return "{'entity_type': '%s', 'code'='%s', 'id': %i}" % (self.entity_type, self.code, self.id)
		#	else:
		#		return "{'entity_type': '%s', 'code'='%s', 'id': None}" % (self.entity_type, self.code)
		#else:
		#	return "{'entity_type': '%s', 'code'='%s', 'id': %i}" % (self.entity_type, self.code, self.id)
		return '<Status %s>' % self.code

	def __deepcopy__(self, memo):
		#return Status(self.code, self.name, self.weight)
		return {'code': self.code, 'name': self.name,
		        'entity_type': 'Status', 'id': self.id}

	@property
	def ID(self):
		return {'entity_type': self.entity_type, 'code': self.code, 'id': self.id}



class Statuses(sdict):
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

	def __getattr__(self, keys):
		if not self._inited:
			# Why are we delaying setting the statuses on this class?
			self._init()
		return self.__dict__[key]

	def __contains__(self, key):
		if not self._inited:
			self._init()
		return key in self.__dict__

	def _default_statuses(self):
		return STATUS_CODES_NAMES

	def _init(self):
		statuses = self._default_statuses()
		self._status_by_code, self._status_by_name, self._status_by_weight = {}, {}, []
		for i, s in enumerate(statuses):
			kwargs = len(s)==3 and s[2] or {}
			if self._version==2:
				s = Status2(code=s[0], name=s[1], weight=i+1, **kwargs)
			else:
				s = Status(code=s[0], name=s[1], weight=i+1, **kwargs)
			self._status_by_code[s.code] = s
			self._status_by_name[s.name] = s
			self._status_by_weight.append(s)

		self._icons = dict((st.code, st.icon) \
		                    for st in self._status_by_code.values())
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
		if not self._inited:
			self._init()
		return [getattr(self, st) for st in statuses]

	def get(self, key, default=None):
		if not self._inited or '_status_by_code' not in self.__dict__: # some fucking bug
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
		statuses = [x for x in STATUS_CODES_NAMES if x[0] in statuses]
		return statuses

	def statuses(self):
		if not self._inited:
			self._init()
		statuses = []
		for code, name in self._statuses:
			statuses.append(STATUSES.get(code))
		return statuses

	def __getitem__(self, key):
		return self.get(key)

import time
##STATUS_TOTAL_TIME = 0
# todo: gettings task statuses over and over again. Need to chache it
def get_all_statuses(): # 2.6.5
	return get_statuses('ALL','ALL')

def get_statuses(entity_type, projectname, step='', caller=''):
	if not STATUSES._inited:
		STATUSES._init()
	if entity_type=='Task':
		task_statuses = STEP_STATUS_CONFIG.tasks.get(projectname, {}).get('status', {}).get('Task',{})
		codes = task_statuses.get(step)
		if not codes:
			codes = STEP_STATUS_CONFIG.tasks.default.status
		status_list = _map_statuslist(codes, step=step)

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
	from qshot.config.tasks.step import get_steps3
	# NOTE: Status is onl really used on Task? Should we call it Stage elsewhere? Nah
	if not STATUSES._inited:
		STATUSES._init()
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
			ID = 'DEFAULT %s STATUS - %s' % (entity_type, tm)
			status_list = [ID, 'wtg', 'rdy']
			status_list.extend(get_steps3(entity_type, projectname))
			status_list.extend(['fin', 'omt', 'hld'])
	# cast entries to Status, and set weight
	status_list = _map_statuslist(status_list, unique=True)
	cached_statuses.setdefault(projectname, sdict())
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
				progress = (((i - 0) * new_range) / old_range) + 0
				progresses.append(progress * -1)
			except:
				progresses.append(0)
		for i, pr in enumerate(progresses):
			status_list[i].progress = pr

	return status_list


def get_status_groups():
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
	return groups


def get_status_color(status, projectname=''):
	import qshot.qt.style.config.gui as guiconfig3 # circular import
	c = guiconfig3.colors.task_status
	show_apr_as_fin = projectname != 'solan2'

	if status in ('hld','paused'):
		return (c['ip'],c['hld'])[c['show_separate_ip_hld']]
	elif status in ('wish','fin'):
		color = c['fin']
	elif status == ('apr'):
		color = (c['ip'], c['fin'])[show_apr_as_fin]
	elif status in STATUS_WAITING or status=='omt':
		color = 180,180,180
	elif status in STATUS_WORKING:
		color = c['ip']
	else:
		color = guiconfig3.colors.COLORS3['text_rgb']
	if isinstance(color, (int,long)):
		color = color,color,color
	return color

STATUSES =  GALLERY_STATUSES =  STEPS = STEPS3 = None
tm = time.time()
STATUSES = Statuses()
tm = _timing._time_load('  config_tasks.STATUSES', tm)
GALLERY_STATUSES = GalleryStatuses()
tm = _timing._time_load('  config_tasks.GALLERY_STATUSES', tm)




def get_status_name_icon_weight(status, imgsrc=False):
	statusobj = STATUSES.get(status)
	if isinstance(statusobj, Statuses._NoneStatus):
		return status.capitalize(), '', 666

	status_icon = statusobj.icon.url if imgsrc else statusobj.icon
	if status_icon and imgsrc:
		status_icon = '<img src="%s">' % status_icon

	return statusobj.name, status_icon, statusobj.weight

if __name__=='__main__':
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


	print 'solan take:\n\t',    '\n\t'.join(['%s-%s' % (st.progress, st.code) for st in take_statuses_solan])
	print 'solan shot:\n\t',    '\n\t'.join(['%s-%s' % (st.progress, st.code) for st in shot_statuses_solan])
	print 'solan version:\n\t', '\n\t'.join(['%s-%s' % (st.progress, st.code) for st in version_statuses_solan])

	print 'knuts shot:\n\t',    '\n\t'.join(['%s-%s' % (st.progress, st.code) for st in shot_statuses_knut])
	print 'knuts version:\n\t', '\n\t'.join(['%s-%s' % (st.progress, st.code) for st in version_statuses_knut])

	print 'tasks:        \n\t', '\n\t'.join(['%s-%s' % (st.progress, st.code) for st in task_statuses])

	# assert all are same instances
	for i, st in enumerate(get_statuses('Take', 'solan2')):
		assert st is take_statuses_solan[i]
