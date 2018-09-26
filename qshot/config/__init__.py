"""
The config modules and in particular the task config are an absolute godawful mess.
We are going to completely redesign tat evil old shit, but there is no time for
that now, so leave it as is (better than half assed attempts in different places)

Here are some notes to myself to try to remember what goes where. Please don't spit on me
"""
# Notes to self:

# configg/step_status_config.py             config/step_status/config.py
# configg/step_status_config_sabeltann.py   config/step_status/project_configs/step_status/sabeltann.py
# _config/step.py                           config/step_status/step.py
# _config/status.py                         config/step_status/status.py


# configg/step_status_config.py
"""
_STATUS_DEFAULT
_TASK_STATUS_KNUTSEN, _TASK_STATUS_SOLAN, _STATUS_DEFAULT_SOLAN3

 CONFIG = {
     playable_steps: [],
	 playable_steps_2 = {knutsen: [], knerten4: []}
	 fps: {default: 24}
	 status: {
	     default: {Take: ['rdy', 'ip', 'rej', 'apr' 'Shoot Done', 'Denoised',  'omt', 'hld']
		 Note: [], Version: [], etc}
	tasks: {
	    status = _STATUS_DEFAULT,
		 steps = {
			Asset  = ('design', 'sculpt', 'model', 'proxy', 'shapes',
			Shot = ('editorial','edit', 'animatic', 'animatic1', 'animatic2', 'animatic3',
                    'setup', 'solve', 'layout', 'block', 'bgsketch', 'projection',
					'anim', 'cache_anim', 'water', etc
					default = _(

	# Task defaults:
	default: {
	    status = _STATUS_DEFAULT,
	         steps = _(
	    	    Asset = ('design', 'model', 'texture', 'look', 'shapes', 'rig'),
				Shot  = ('animatic', 'editorial', 'layout', 'block', 'anim', 'cache_anim', 'light', 'render', 'comp'),

	# Project specific tasks:
        All = _( # not used, i think
            steps = _(
                Asset = ('design','model','rig'))
        ),
        kutoppen  = conf_kutoppen.PIPELINE_STEPS,
        sabeltann = conf_sabeltann.PIPELINE_STEPS,
        stratos_melky = _(
            steps = _(
                Asset = ('model', 'texture', 'shading', 'rig'),
                Shot = ('anim', 'light', 'comp')),
            status = _TASK_STATUS_KNUTSEN
        ),


STATUS_CODES_NAMES = [
    ('wtg',  'Not Ready'),
    ('hand',  'Handout'),
    ('rdy',  'Ready'),

def get_step_icon(step):
	# This will be deprecated. There is a similarly named function in qshot.icons.getStepIcon()
	import qshot.icons2 as qicons2
	icons = {
	    'xsheet':  qicons2.qshot.xsheet,
	    'shoot':   qicons2.film.camera_negative,
	    'convert': qicons2.qshot.processing,

"""

# configg/step_status_config_sabeltann.py
"""

STATUS_ASSET = ['wtg',   # Not Ready
                'hand',  # Handout
                'rdy',   # Ready

STATUS_SHOT = ['wtg', # Not Ready
               'rdy', # Ready
               'urg', # Ready

TASK_STATUS  = _(
    design = STATUS_ASSET[:],
    model  = STATUS_ASSET[:],

# Add some custom statuses
statuses = TASK_STATUS
index = statuses['light'].index('view') # index = position in list to insert
statuses['light'].pop(index)
statuses['light'].insert(index, 'prv_ip')


PIPELINE_STEPS = _(
    steps = _(Asset    = ('design', 'sculpt', 'mockup', 'assfx'),
              Shot     = ('animatic', 'editorial', 'layout', 'block',
              Sequence = ('layout', 'block', 'anim', )),
    status = _(Task = TASK_STATUS)
    )
"""

# _config/step.py
"""
class _StatusClass_tempHACK(sdict):
	...
class Step(_StatusClass_tempHACK):
	...
class Steps(sdict):
	...
class Steps2(Steps):
	...

class Steps3(Steps): # This is the main one
	def __init__(self, steps=None):
		self['Asset'] = odict()
		self['Shot'] = odict()
		self['Sequence'] = odict()
		self['_all'] = odict()
	def get(self, entity_type, projectcode=-1, playable=False):
		def _map_steps(steps, self, entity_type):
			step = Step(code)

def get_task_link_type(task):
def sort_tasks_by_step(entities):
def get_steps(entity_type, projectname, playable=False):
def __get_steps2(entity_type, projectname, playable=False):
def get_steps3(entity_type, projectname, playable=False):
def get_steps_all():
def __get_artists(entity_type, projectname, step=None):
"""

# _config/status.py
"""
class Status(sdict):
	def __init__(self, code, name='', weight=None, icon=None, steps=None, unique=False):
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



class Statuses(sdict):
	class _NoneStatus(object):
		...
	def __init__(self, statuses=None, version=1):
		statuses =  statuses or self._statuses
		for i, s in enumerate(statuses):
			if version==2:
				s = Status2(code=s[0], name=s[1], weight=i+1, **kwargs)
			else:
				s = Status(code=s[0], name=s[1], weight=i+1, **kwargs)
			self._status_by_code[s.code] = s
			self._status_by_name[s.name] = s
			self._status_by_weight.append(s)

	def get_statuses(self, statuses):
	def get_icons(self, statuses):
	def get(self, key, default=None):


class GalleryStatuses(Statuses):
	_statuses = [
		('rev',  'To Approval'),
	    ('view', 'View'),
	    ('vwd',  'Viewed'),
		('apr',  'Approved'),
		('rej',  'Rejected'),
		('ign',  'Ignore'),
	]

STATUSES = Statuses()
GALLERY_STATUSES = GalleryStatuses()

def get_all_statuses():
def get_statuses(entity_type, projectname, step='', caller=''):
def _get_cached_statuses(entity_type, projectname):
def _map_statuslist(status_list, step='', unique=False):
def get_status_name_icon_weight(status, imgsrc=False):
def get_status_color(status, projectname=''):
	STATUS_COLORS = _scheme.look['colors']['task_status']

STEPS = Steps()
STEPS2 = Steps2()
STEPS3 = Steps3()
"""

# oh
# my
# god
# what a mess


import qshot as _qshot
from qshot._config import *
# explicit imports, in order to keep track of what is actually used
from qshot._config import (drives, devoptions,
                           _set_color, _set_frame, _set_tooltip)
import qshot._config.status as status
import qshot._config.step as step

# ------------------------------------------------------------------------------
# Site (studio/facility/whatev) specific settings.
if _qshot.LOCATION == 'grini':
    # The Qvisten puppet studio
    from  qshot.config.site.qvisten_sm.default_projects import default_projects
else:
    from  qshot.config.site.qvisten.default_projects import default_projects
# --------------------------

###import qshot._config.tasks as tasks
####
####import qshot.configg.gui as gui
####import qshot.configg.colors.dark as style
####
####
####CHECKABLE_TAGCOMBO = True
PRINT_SETTING_DATA = False