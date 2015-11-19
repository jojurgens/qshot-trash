import os, sys, time

print 'Load Qshot Python scripts from', __file__
from _debug import *

if 'nuke' in sys.executable.lower():
	import nuke
else:
	from _debug import _dummy_nuke
	nuke = _DummyNuke()

@catch_errors('Installing callbacks failed.\n'
              'Automatically loading footage into read nodes will not work.')
def _install_callbacks():
	import callbacks
	callbacks.install()


#-------------------------------------------------------------------------------

# put parent folder back into sys.path - it may be removed by qshot.startup
qnuke_root = os.path.dirname(os.path.dirname(__file__))
if qnuke_root not in sys.path:
	sys.path.insert(0, qnuke_root)
	sys.path.insert(1, qnuke_root+os.sep+'startup')

_install_callbacks()
##import qmenu_add
##qmenu_add.qmenu()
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

nuke.pluginAddPath(r'C:\qvisten_pipeline\qshot_64\qshot\programs\nuke\startup\gizmos')


"""
U:/.nuke/rvnuke
S:/pipeline/plugins/nuke_plugins_9.0/J_Ops/icons
S:/pipeline/plugins/nuke_plugins_9.0/J_Ops/ndk
S:/pipeline/plugins/nuke_plugins_9.0/bokeh/icons
S:/pipeline/plugins/nuke_plugins_9.0/bokeh/ndk
S:/pipeline/plugins/nuke_plugins_9.0/OpticalFlares/icons
S:/pipeline/plugins/nuke_plugins_9.0/OpticalFlares/ndk
S:/pipeline/plugins/nuke_plugins_9.0/J_Ops
S:/pipeline/plugins/nuke_plugins_9.0/bokeh
S:/pipeline/plugins/nuke_plugins_9.0/OpticalFlares
S:\pipeline\qscripts\qscripts_current\qscripts\apps\nuke2/ToolSets
S:\pipeline\qscripts\qscripts_current\qscripts\apps\nuke2/gizmos
C:\qvisten_pipeline\qshot_64\qshot\programs\nuke
C:\qvisten_pipeline\qshot_64\qshot\programs\nuke\startup
S:\pipeline\qscripts\qscripts_current\qscripts\apps\nuke2
C:\qvisten_pipeline\qshot_64
C:\qvisten_pipeline\qshot_64\external
C:\qvisten_pipeline\qshot_64\external\sqlalchemy
C:\qvisten_pipeline\python\py27-x64
C:\qvisten_pipeline\python\py27-x64\PyQt-maya2014
C:\qvisten_pipeline\programfiles\Nuke9\plugins
C:\qvisten_pipeline\programfiles\Nuke9\pythonextensions\site-packages\setuptools-0.6c11-py2.6.egg
C:\qvisten_pipeline\programfiles\Nuke9\pythonextensions\site-packages\protobuf-2.5.0-py2.6.egg
C:\qvisten_pipeline\programfiles\Nuke9\pythonextensions\site-packages
C:\qvisten_pipeline\pyblish\lib\pyblish-x\integrations\maya
C:\qvisten_pipeline\pyblish\pythonpath
C:\qvisten_pipeline\programfiles\Nuke9\python27.zip
C:\qvisten_pipeline\programfiles\Nuke9\DLLs
C:\qvisten_pipeline\programfiles\Nuke9\lib
C:\qvisten_pipeline\programfiles\Nuke9\lib\plat-win
C:\qvisten_pipeline\programfiles\Nuke9\lib\lib-tk
C:\qvisten_pipeline\programfiles\Nuke9
C:\qvisten_pipeline\programfiles\Nuke9\lib\site-packages
C:\qvisten_pipeline\programfiles\Nuke9\plugins\modules
C:\Program Files (x86)\Wing IDE 5.1
S:/pipeline/plugins/nuke_plugins_9.0/OpticalFlares/py
S:/pipeline/plugins/nuke_plugins_9.0/bokeh/py
S:/pipeline/plugins/nuke_plugins_9.0/J_Ops/py
"""