import time, os

class ArgumentError(Exception):
	pass

class UserError(Exception):
	pass

class ShotgunError(Exception):
	pass

from config2 import look

process_events = False

#OLD_STYLE_SIGNALS_main_page = True
#OLD_STYLE_SIGNALS_main = True

SCOPED_SESSION = True

LOAD_SETTINGS = {
    'defer_thumbs': False,
    'defer_paint': False,
    'extract_thumbs': 0,
    'tasks': False,
    'task_thumbnails': {
        'defer': 'all'
        }
    }


EMIT_DATA = True # decr
DEMO = False
GUI_DEBUG = False
GUI_TIPS = False
LAZY_DATA_INIT     = False
IS_DEV = 'jj' in __file__
ENABLE_TICKETS = 1
INJECT = True
SPLIT_TAB_WIDGET = False

SCHEME = 'dark'

#SIDEBAR_DARK = False
SHOT_TOOLBAR_SEQCOMBO = False

BETA_DELAYED_BUILD = False
BETA_DELAYED_THUMBNAIL_DECODE = False
#RUN_QUBE_THREAD = False

#IMSEQ_BETA = False
#_SKIP_THUMBNAILS = False
#_SKIP_IMSEQS = False

VIEW_GROUPING = True
#QUBE_GROUPSHIT = False
#UPDATEVIEW_MODEL_SORT__probably_decrepated = False
#PERSIST_MODEL = False
#SHOTGUN_GROUPSHIT = True
#DEEPCOPY_DATA = False
#IMSEQ_THREAD = True
#THUMBNAIL_THREAD = True
#FETCH_SHOT_TAKES = True

#INCREMENTAL_SHOTGUN_LOAD = False
#DOUBLE_TOOLBAR = False
#SQL3 = True#'jj' in __file__

debug = {
    'load_asset_sidebar': True,
    'build_subtabs': True,

    'print_query_timing':  False,
    'print_build_timing':  False,
    'print_load_time':     False,

    'reload_details_scratch': False,
    'reload_notes':        False,
    'reload_model_sort':   False,
    'reload_paint_task':   False,
    'reload_projectpaths': False,
    'reload_exploretab':   False,
    'reload_reader':       False,
    'reload_menu':         False,
    'reload_task_contextMenu': False,
    'reload_task_sidebar_queries': False,
    'reload_query_condition': False,
    'load_time_total':     False,
    'show_layout_labels':  False,
    'show_menu_labels':  False,
    'show_imseq_info_tooltip':   False,
    'show_tooltip_cell_pformat': False,
    'joinload_entities_with_notes': False,

    'show_request_as_tooltip': False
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
#default_project =  {'type': 'Project',
			#'name': 'Knutsen & Ludvigsen',
			#'code': 'knutsen',
			#'project_type': 'Feature',
			#'status': 'ip',
			#'id': 408}
default_project =  {'type': 'Project',
                    'name': 'Solan og Ludvig 2',
                    'code': 'solan2',
                    'project_type': 'Feature',
                    'status': 'ip',
                    'id': 409}
default_page = 'Help'

fps = 24
thumbnail_sizes = (64, 128, 240, 320, 512, 720)

_username = os.environ.get('USERNAME', os.environ.get('USER'))
_is_dev = _username in ('jo','jo') and 'jj' in __file__
cachedir = 'S:/pipeline/qscripts/db'

default_project =  {'type': 'Project',
                    'name': 'Knutsen & Ludvigsen',
                    'code': 'knutsen',
                    'project_type': 'Short Film',
                    'status': 'ip',
                    'id': 408}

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

##class steps(_kuk):
##	import qshot.qt.icons as qicons
##	layout  = ('layout',  'Layout',  qicons.tasks.layout_12)
##	block   = ('block',   'Block',   qicons.tasks.block_12)
##	anim    = ('anim',    'Anim',    qicons.tasks.anim_12)
##	cleanup = ('cleanup', 'Cleanup', qicons.tasks.cleanup_12)
##	light   = ('light',   'Light',   qicons.tasks.light_12)
##	render  = ('render',  'Render',  qicons.tasks.render_12)
##	comp    = ('comp',    'Comp',    qicons.tasks.comp_12)
##	fx      = ('fx',      'FX')
##	vfx     = ('vfx',     'Vfx')
##
##	#def get_icon(self, step):
##	#	return

##class Step(object):
##	def __init__(self, code, name, icon, weight):
##		self.__dict__ = locals().copy()
##		del(self.self)
##
##	@property
##	def qicon(self):
##		from qshot.qt import QtGui
##		return QtGui.QIcon(self.icon)

##class Steps(steps):
##	def __init__(self):
##		import qshot.qt.icons as qicons
##		all_ = (
##		    ('block',   'Block',   qicons.tasks.anim_12),
##		    ('anim',    'Anim',    qicons.tasks.anim_12),
##		    ('cleanup', 'Cleanup', qicons.tasks.cleanup_12),
##		    ('light',   'Light',   qicons.tasks.light_12),
##		    ('render',  'Render',  qicons.tasks.render_12),
##		    ('comp',    'Comp',    qicons.tasks.comp_12),
##		    ('fx',      'FX',      qicons.tasks.fx_12),
##		    ('vfx',     'Vfx',     qicons.tasks.fx_12))
##		self.by_code, self.by_name, self.ordered = {}, {}, []
##
##		for i, (code, name, icon) in enumerate(all_):
##			step = Step(code, name, icon, i)
##			self.by_code[code] = step
##			self.by_name[code] = step
##			self.ordered.append(step)
##
##			self.__dict__.update({
##			    code: step, name: step, i: step})


##class gui:
##	view_margin = 5