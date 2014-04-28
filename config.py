import time, os

class ArgumentError(Exception):
	pass

class UserError(Exception):
	pass

class ShotgunError(Exception):
	pass

DEMO = False
GUI_DEBUG = False
GUI_TIPS = False
LAZY_DATA_INIT     = False
IS_DEV = 'jj' in __file__

SCHEME = 'dark'
#STYLE = 'Motif'

SIDEBAR_DARK = False
SHOT_TOOLBAR_SEQCOMBO = False

RUN_QUBE_THREAD = False

IMSEQ_BETA = False
_SKIP_THUMBNAILS = False
_SKIP_IMSEQS = False

VIEW_GROUPING = True
QUBE_GROUPSHIT = False
UPDATEVIEW_MODEL_SORT__probably_decrepated = False
PERSIST_MODEL = False
SHOTGUN_GROUPSHIT = True
DEEPCOPY_DATA = False
IMSEQ_THREAD = True
THUMBNAIL_THREAD = True
FETCH_SHOT_TAKES = True

INCREMENTAL_SHOTGUN_LOAD = False
DOUBLE_TOOLBAR = False
SQL3 = True#'jj' in __file__

debug = {
    'reload_paint_task':   False,
    'reload_projectpaths': False,
    'reload_exploretab':   False,
    'reload_reader':       False,
    'reload_menu':         False,
    'print_load_time':     False,
    'load_time_total':     False,
    'show_imseq_info_tooltip':  False,
    'show_tooltip_cell_pformat': False,
    'show_layout_labels':  False
}
if debug['show_imseq_info_tooltip'] or debug['show_tooltip_cell_pformat']:
	print 'Warning: debug pformat tooltip is enabled. This may slow things down a lot'
if not IS_DEV:
	for k in debug.keys():
		debug[k] = False

class DatabaseError(BaseException):
	pass
class ShotgunError(BaseException):
	pass

database = 'mysql'

# prolly decrepate: projectnames = ['solan', 'pelle2']
default_project =  {'type': 'Project',
                    'name': 'Knutsen & Ludvigsen',
                    'code': 'knutsen',
                    'project_type': 'Short Film',
                    'status': 'ip',
                    'id': 408}
default_page = 'Project'

fps = 24
thumbnail_sizes = (64, 128, 240, 320, 512, 720)

_username = os.environ.get('USERNAME', os.environ.get('USER'))
_is_dev = _username in ('jo','jo') and 'jj' in __file__
_reload = _is_dev
reload_scripts = False
reload_scripts2 = True
reload_rv = True

cachedir = 'S:/pipeline/qscripts/db'
##if os.name=='nt':
##	if not os.environ['USERDOMAIN']=='QVISTEN':
##		cachedir = 'C:/Users/joju/Dump Truck/qscripts_jj2/db'

# prolly decrepate: showSideBar = False

# prolly decrepate: icons = os.path.dirname(__file__) + '/ui/icons'
# prolly decrepate: icons2 = 'S:/pipeline/qScripts/qScripts_jj/qscripts/packages/qshot/aiOnline/image'
# prolly decrepate: icons3 = 'S:/pipeline/qscripts/qScripts_jj/qscripts/packages/gui/resources'
# prolly decrepate: icons4 = 'S:/pipeline/qscripts/qScripts_jj/qscripts/packages/gui/qgrid/ui/icons'

##allow_frame_offsets = True
##auto_rename_shots = False
##auto_set_imseq = True
##
##offset_allow = True
##offset_startframe_on = True
##offset_minimum_on = True
##offset_start_on_hundred_on = True
##offset_startframe = 1001
##offset_minimum = 100
##offset_start_on_hundred = True
##offset_start_on_hundred_plus_1 = True
##
##check_imseq_exists = True # highlight missing imseqs in gui
##use_full_frame_when_no_thumbnail = False
##
##cnf = dict(
##        offset_allow = True,
##        offset_startframe_on = False,
##        offset_minimum_on = False,
##        offset_start_on_hundred_on = False,
##        offset_startframe = 1001,
##        offset_minimum = 100,
##        offset_start_on_hundred = False,
##        offset_start_on_hundred_plus_1 = True,
##
##        playback_source = 'server'
##)
##CONFIG = {}
###CONFIG['default'] = cnf.copy()
##CONFIG['pelle2'] = {'default': CONFIG['default'].copy()}
##CONFIG['pelle2']['animatic'] = CONFIG['default'].copy()
##CONFIG['pelle2']['animatic'].update({
##        'offset_startframe_on': True,
##        'offset_start_on_hundred_on': True,
##        'offset_start_on_hundred_on': True})
##
##get_seqname_from = 'filename'

##imseq_info_default = {'local':None,'local_outdated':None,'local_missing':None,
##                      'status': '', 'missing':None,'versions':None,
##                      'files':None, 'loading': None}


def _set_tooltip(widget, text):
	if GUI_TIPS and text and 'jj' in __file__:
		widget.setToolTip(text)
		widget.setStatusTip(text)

def _set_frame(widget, tooltip=''):
	from qshot.qt import QtGui
	if GUI_DEBUG:
		widget.setContentsMargins(10,10,10,10)
		widget.setFrameShape(QtGui.QFrame.StyledPanel)
		widget.setFrameShadow(QtGui.QFrame.Plain)
	else:
		widget.setContentsMargins(0,0,0,0)
		widget.setFrameShape(QtGui.QFrame.NoFrame)
	_set_tooltip(widget, tooltip)

class _kuk(object):
	def __getitem__(self, k):
		return getattr(self, k)
	def __contains__(self, k):
		return k in self.__dict__

class steps(_kuk):

	import qshot.qt.icons as qicons
	layout  = ('layout',  'Layout',  qicons.tasks.layout_12)
	block   = ('block',   'Block',   qicons.tasks.block_12)
	anim    = ('anim',    'Anim',    qicons.tasks.anim_12)
	cleanup = ('cleanup', 'Cleanup', qicons.tasks.cleanup_12)
	light   = ('light',   'Light',   qicons.tasks.light_12)
	render  = ('render',  'Render',  qicons.tasks.render_12)
	comp    = ('comp',    'Comp',    qicons.tasks.comp_12)
	fx      = ('fx',      'FX')
	vfx     = ('vfx',     'Vfx')

	#def get_icon(self, step):
	#	return

class Step(object):
	def __init__(self, code, name, icon, weight):
		self.__dict__ = locals().copy()
		del(self.self)

	@property
	def qicon(self):
		from qshot.qt import QtGui
		return QtGui.QIcon(self.icon)

class Steps(steps):
	def __init__(self):
		import qshot.qt.icons as qicons
		all_ = (
		    ('layout',  'Layout',  qicons.tasks.layout_12),
		    ('block',   'Block',   qicons.tasks.anim_12),
		    ('anim',    'Anim',    qicons.tasks.anim_12),
		    ('cleanup', 'Cleanup', qicons.tasks.cleanup_12),
		    ('light',   'Light',   qicons.tasks.light_12),
		    ('render',  'Render',  qicons.tasks.render_12),
		    ('comp',    'Comp',    qicons.tasks.comp_12),
		    ('fx',      'FX',      qicons.tasks.fx_12),
		    ('vfx',     'Vfx',     qicons.tasks.fx_12))
		self.by_code, self.by_name, self.ordered = {}, {}, []

		for i, (code, name, icon) in enumerate(all_):
			step = Step(code, name, icon, i)
			self.by_code[code] = step
			self.by_name[code] = step
			self.ordered.append(step)

			self.__dict__.update({
			    code: step, name: step, i: step})


##class task_fields(_kuk):
##	assignees =  'assignees',  'task_assignees'
##	status    =  'status',     'sg_status_list'
##	start_date=  'start_date', 'start_date'
##	due_date  =  'due_date',   'due_date'
##
####	assignees =  {'code': 'assignees',  'sg': 'task_assignees', 'nicename':'Artist'}
####	status    =  {'code': 'status',     'sg': 'sg_status_list', 'nicename':'Status'}
####	start_date=  {'code': 'start_date', 'sg': 'start_date',     'nicename':'Start Date'}
####	due_date  =  {'code': 'due_date',   'sg': 'due_date',       'nicename':'Due Date'}
##
##
####for step in page_defaults.tasks.solan.status.keys():
####	if step!='Cleanup':
####		del(page_defaults.tasks.solan.status[step]['dlvr'])



class gui:
	view_margin = 5


##class FieldNames:
##	version_path = 'image_sequence'
##	current_version = 'image_sequence_info'
##
##fieldnames = FieldNames()
