from __future__ import print_function
import os, sys, time
import qshot
qshot.RAISE_HELL('qshot.puke deprecated!')

from qshot import wing
wing()
print('Load Qshot Python scripts from', __file__)
if os.getenv('OLD_NUKE_10_STARTUP'):
	import _debug
else:
	from qnuke.startup import _debug

if 'nuke' in sys.executable.lower():
	import nuke
else:
	from qnuke.startup._nuke_placeholder import nuke

#-------------------------------------------------------------------------------

# put parent folder back into sys.path - it may be removed by qshot.startup
qnuke_root = os.path.dirname(os.path.dirname(__file__))
if qnuke_root not in sys.path:
	sys.path.insert(0, qnuke_root)
	sys.path.insert(1, qnuke_root+os.sep+'startup')

##_install_callbacks()
##import qmenu_add
##qmenu_add.qmenu()
#-------------------------------------------------------------------------------
# some basic helper commands. Move this somewhere else


@_debug.catch_errors('Installing callbacks failed.\n'
                     'Automatically loading footage into read nodes will not work.')
def _install_callbacks():
	import callbacks # C:\qvisten_pipeline\qshot-dev\qshot\programs\nuke\startup\callbacks.py
	callbacks.install()

def node(name):
	nodes = [n for n in nuke.allNodes() if n.name()==name]
	if nodes:
		return nodes[0]

def makedir():
	pth = os.path.dirname(nuke.filename(nuke.thisNode()))
	if not os.path.exists(pth):
		os.makedirs(pth)

def init():
	_install_callbacks()
	import __main__
	__main__.node = node

#nuke.pluginAddPath(r'C:\qvisten_pipeline\qshot_64\qshot\programs\nuke\startup\gizmos')