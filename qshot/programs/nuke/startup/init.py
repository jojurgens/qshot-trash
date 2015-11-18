'''
This is executed on startup *after* the default module in Nuke/plugins/init.py
Add any custom stuff here.

Custom menus are added by menu.py in the same folder as this file.
'''
#-------------------------------------------------------------------------------
import os, sys, time

# We need socket in the global namespace, if we want to use it in node Python code
import socket

print 'Load Qvisten Nuke scripts from', __file__
import __init__
from _debug import *
wing()

QSHOT_3 = DEV
SET_SYS_PATH = True#not DEV

if 'nuke' in sys.executable.lower():
	import nuke
else:
	from _debug import _dummy_nuke
	nuke = _DummyNuke()


@catch_errors('Loading Qshot failed.')
def _load_qshot():
	tm = time.time()
	for i, p in enumerate(sys.path):
		if 'qshot' in p:
			sys.path.pop(i)

	if QSHOT_3:
		# todo: Assert versions
		sys.path.insert(0, r'C:\qvisten_pipeline\qshot_64')
	elif os.path.exists(r'C:\qvisten_pipeline\qshot_beta'):
		sys.path.insert(0, r'C:\qvisten_pipeline\qshot_beta')
	else:
		sys.path.insert(0, r'S:\pipeline\qscripts\deploy\qshot_3_0_beta')

	import qshot.startup
	qshot.startup.startup()

def _set_qscripts_paths():
	if DEV:
		NUKE_PATH = os.path.dirname(__init__.__file__)
	else:
		try:
			NUKE_PATH = os.environ["NUKE_PATH"]
			NUKE_PATH += os.path.dirname(__init__.__file__)

			DEBUG('Nuke script path: ' + NUKE_PATH)
		except Exception as err:
			DEBUG('%s: %s' % (err.__class__.__name__, err))
			DEBUG('Failed to get Nuke scripts path. Using default: ' + NUKE_PATH)
			return False

	DEBUG("NUKE_PATH: '%s'" % NUKE_PATH)

	# set qscripts Python paths - eg S:\pipeline\qscripts\qscripts_current\qscripts
	qscripts_root = ''
	try:
		qscripts_root = NUKE_PATH.partition('apps')[0]
		DEBUG("qscripts_root: '%s'" + NUKE_PATH)

	except Exception as err:
		DEBUG("getting qscripts_root failed: %s('%s')" \
		    % (err.__class__.__name__, err))

		qscripts_root = r'S:\pipeline\qscripts\qscripts_current\qscripts'

		DEBUG("setting qscripts_root to default: '%s'" % qscripts_root)

	# add qscripts root to sys.path
	sys.path.append(qscripts_root)

	# set all custom scripts paths.
	# store current sys.path, to merge with qscripts paths
	current_sys_path = sys.path[:]
	DEBUG("install.set_paths.main() # set custom script paths")
	import install.set_paths
	install.set_paths.main()

	DEBUG("set custom script paths")

	# QSHOT HACK 2014-08-06
	paths = current_sys_path + sys.path
	#paths = sorted([p.replace('\\','/') for p in paths])
	sys.path = paths

	DEBUG('qshot path: '+sys.path[0])

	return NUKE_PATH

def _load_qscripts_nuke():
	# import main qnuke functions
	#if USERNAME=='qube':
	#	log('running as qube user - dont import qnuke/qshot')
	if DEV:
		DEBUG('import qnuke')
		import qshot.programs.nuke as qnuke
		DEBUG("imported qnuke from '%s'" % str(qnuke).split("'")[-2])
	else:
		try:
			DEBUG('import qnuke')
			import qshot.programs.nuke as qnuke
			DEBUG("imported qnuke from '%s'" % str(qnuke).split("'")[-2])
		except Exception as err:
			print err.__class__.__name__, err
			nuke.message(("Failed to load Qvisten Python scripts."))



@catch_errors('Installing callbacks failed.\n'
              'Automatically loading footage into read nodes will not work.')
def _install_callbacks():
	import callbacks
	callbacks.install()


#-------------------------------------------------------------------------------
# SET SYS PATHS, LOAD QSHOT

_load_qshot()
try:
	import qshot.loggers as _loggers
	_logname = _loggers.get_logname(__file__)
	DEBUG = _loggers.register_logger(_logname).debug
except:
	DEBUG = lambda x: x

if USERNAME != 'nuke':
	DEBUG('NUKE_PATH = _set_qscripts_paths()')
	NUKE_PATH = _set_qscripts_paths()
	DEBUG('_set_qscripts_paths() done')

_load_qscripts_nuke()
_install_callbacks()

import init_plugins as _init_plugins



#-------------------------------------------------------------------------------
# some basic helper commands. Move this somewhere else

def node(name):
	nodes = [n for n in nuke.allNodes() if n.name()==name]
	if nodes:
		return nodes[0]

def makedir():
	pth = os.path.dirname(nuke.filename(nuke.thisNode()))
	if not os.path.exists(pth):
		os.makedirs(pth)
