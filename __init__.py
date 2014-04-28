import os
__packagename__ = 'qShot'
__version__ = '2.0_beta1'
__version_number__ = 2000
__version_letter__ = 'beta_1'
__version_string__ = '%s %s' % (__version__, __version_letter__)

# id is used when saving qt settings
__id__ = ('qshot', __version__+'#1')

__window_title__ = 'qShot %s' % __version_string__
__status__ = 'beta_1'
__author__ = 'Jo Jurgens'
__email__ = 'jo@qvisten.no'

if 'jj' in __file__:
	__qscripts_version__ = 'alpha'
elif 'beta' in __file__:
	__qscripts_version__ = 'beta'
elif 'current' in __file__:
	__qscripts_version__ = 'release'
else:
	try:
		__qscripts_version__ = __file__.replace('\\','/').lower().split('/qscripts_')[1].split('/')[0]
	except:
		__qscripts_version__ = '' # buggy inside Maya?

_opd = os.path.dirname
rootdir = _opd(__file__).replace('\\','/')
rootdir_qshot_releases = _opd(_opd(rootdir))
rootdir_qscripts = _opd(_opd(rootdir_qshot_releases))


# ------------------------------------------------------------------------------

from qshot.lib.qpath import Path, PathStr
import qshot.lib.helpers as helpers


def playlist():
	import qshot.programs.maya.playlist
	qshot.programs.maya.playlist.qPlayList()

def playblast():
	import qshot.programs.maya.playblast_gui
	qshot.programs.maya.playblast_gui.PlayblastGui()

def qshot():
	import sys
	if 'maya' in sys.executable:
		sys.path.append(r's:\pipeline\qscripts\qscripts_jj2\qscripts')
		sys.path.insert(0, r'C:\Python27\Lib\site-packages')
	import qshot.gui.main
	gui.main.main()
gui = qshot

def moviedrop(startfile=True):
	import qshot.apps.export_movie.gui as gui
	if startfile:
		os.startfile(gui.__file__)
	else:
		gui.main()

MODULES = {}

def _get_page_module(page_type, projectname, what):
	import imp
	page_type = page_type.lower()
##	project_override_dir = (qshot.rootdir + '/projects/%s/gui/pages/%s'\
##	                        % (page_type, projectname))
##	default_module_name = None

##	if Path(project_override_dir, what + '.py').exists():
##		modules = imp.find_module(what, [project_override_dir])
##		override_module = imp.load_module(what, *modules)
##		return override_module

	module = None
	parentdir = rootdir + '/entities/{page_type}/page'.format(**locals()).lower()
	module_path = '%s/%s_%s.py' % (parentdir, page_type, what)
	module_name = parentdir.split('qshot')[-1]#.replace('/','-').replace('\\','-')
	module_name = 'qshot%s/%s_%s' % (module_name, page_type, what)

	if module_name in MODULES:
		module = MODULES[module_name]
	elif os.path.exists(module_path):
		module = imp.load_module(module_name,
		                         *imp.find_module(page_type+'_'+what, [parentdir]))
		#MODULES[module_name] = module
	return module