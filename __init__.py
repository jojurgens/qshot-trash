import os

__packagename__ = 'qShot'
__version__ = '2.0'
__version_number__ = 2000
__version_letter__ = 'alpha'
__version_string__ = '%s %s' % (__version__, __version_letter__)

# id is used when saving qt settings
__id__ = ('qshot', __version__)

__window_title__ = 'qShot %s' % __version_string__
__status__ = 'alpha'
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


def playlist():
	import qshot.programs.maya.playlist
	qshot.programs.maya.playlist.qPlayList()

def playblast():
	import qshot.programs.maya.playblast_gui
	qshot.programs.maya.playblast_gui.PlayblastGui()

def qshot():
	import qshot.gui.main
	gui.main.main()

def moviedrop(startfile=True):
	import qshot.apps.export_movie.gui as gui
	if startfile:
		os.startfile(gui.__file__)
	else:
		gui.main()