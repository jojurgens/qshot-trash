
from qshot.qt import launch
from qshot.qt.qtawesome.icon_browser import IconBrowser
launch.launch(IconBrowser)



import sys
sys.version
sys.path.append(r'C:\qvisten_pipeline\qshot\qshot-master')
p.sceneName
import qshot

qshot.wing()
qshot.refresh()
qshot.qload()
import qscripts.commands as qcm
import qscripts.apps.maya.startup.global_usersetup as glusr
import qscripts.apps.maya.startup.menus.menu_look
glusr.main()
import qdebug

import qshot4.api
custards = qshot4.api.find('CustomColumn', code='pipepath/Asset/megalist', value='foo')
assets = custards.assets
[ass.code for ass in assets]
custards
shot_ids = [c['shot_id'] for c in custards]
shot_ids
[58523L]
qshot.api.find('Shot', )



import sys
print('\n'.join([p for p in sys.path if 'Autodesk' not in p]))
print(sys.executable)
print(sys.version)
sys.path.append(r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta\packages')
sys.path.append(r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta')
import qshot
qshot.qload()

import qscripts
sys.path.insert(1, r'S:\pipeline\qscripts\vendor\python3')
import pymysql
pymysql.install_as_MySQLdb()
import MySQLdb
import sqlalchemy
print(
    "\nMAYA PYTHON 3:"
    "\n    sqlalchemy {sqa_v}:\t{sqa}"
    "\n    pymysql {pysql_v}:\t\t{pysql}"
   .format(
       sqa_v = sqlalchemy.__version__,
       sqa = sqlalchemy.__file__,       
       pysql_v = pymysql.__version__,
       pysql = pymysql.__file__			       
   )
)

# ......................................................................................

import sys
print('\n'.join([p for p in sys.path if 'Autodesk' not in p]))
print(sys.executable)
print(sys.version)

import qsnap
from qdebug import wing, refresh
wing()
refresh()
import qsnap.snapshot
wing()
import yaml
wing()
import qload
import qshot, _qshot_bootstrap
qshot.qload()
_qshot_bootstrap.bootstrap_sqalchemy()
import qshot
os.getenv('QSHOT_DEV')=='1' or os.getenv('QSHOT_BETA')
import qpublish
sys.path.insert(1, r'S:\pipeline\qscripts\qscripts\qscripts-py3')
sys.path.insert(2, r'S:\pipeline\qscripts\qdebug\qdebug-dev')
sys.path.insert(3, r'S:\pipeline\qscripts\vendor\python3')
sys.path.insert(4, r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\packages')
sys.path.insert(5, r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev')

from qdebug import wing
import yaml
wing()
import qshot, _qshot_bootstrap
_qshot_bootstrap.bootstrap_sqalchemy()

import qshot
qshot.qload()

# ......................................................................................

import sys
print('\n'.join([p for p in sys.path if 'Autodesk' not in p]))
#print('\n'.join([p for p in sorted(sys.modules) if p.startswith('q')]))

print(sys.version)
qshot_release = 'beta' # dev, master, etc
sys.path.insert(1, r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-%s' % qshot_release)
sys.path.insert(2, r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-%s\packages' % qshot_release)
"""
sys.path.append(r'S:\pipeline\qscripts\qscripts\qscripts-dev')
sys.path.append(r'S:\pipeline\qscripts\qdebug\qdebug-dev')
sys.path.append(r'S:\pipeline\qscripts\qtemplates\qtemplates-dev')
sys.path.append(r'S:\pipeline\qscripts\qtemplates\qcam-dev')
sys.path.append(r'S:\pipeline\qscripts\vendor\python')
sys.path.append(r'S:\pipeline\qscripts\vendor\python3')
"""
import sqlalchemy

# import qload FIRST while testing with custom QShot package
import qload
import qshot
qshot.wing()
#qshot.refresh()
#qshot.qload() 

import qshot, qshot35, qload, qshot4; 
print(qshot)
print(qload)
print(qshot35)
print(qshot4)

from qcam import playblast_gui
playblast_gui.PlayblastGui()
	


from qshot.qt import getMainWindow
from qshot.qt.qtawesome.icon_browser import IconBrowser
mayaWindow = getMainWindow()
browser = IconBrowser(mayaWindow)
browser.show()
import qtpy


# --------------------------------------------------------------------------------------

import sys
sys.version
import six
import qdebug
from qdebug.qsix import cPickle
import studio
from qshot.qt import mayaWindow

print('\n'.join([p for p in sys.path if 'c:' in p.lower()]))
#print('\n'.join([p for p in sorted(sys.modules) if p.startswith('q')]))
from PySide2 import QtWidgets, QtCore
QtWidgets.QApplication.setAttribute(QtCore.Qt.AA_EnableHighDpiScaling, True)

qshot_release = 'beta' ## dev, master, etc
sys.path.insert(1, r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-%s' % qshot_release)
sys.path.insert(2, r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-%s\packages' % qshot_release)

sys.path.append(r'S:\pipeline\qscripts\qscripts\qscripts-dev')
sys.path.append(r'S:\pipeline\qscripts\qdebug\qdebug-dev')
sys.path.append(r'S:\pipeline\qscripts\qtemplates\qtemplates-dev')
sys.path.append(r'S:\pipeline\qscripts\qcam\qcam-dev')
sys.path.append(r'S:\pipeline\qscripts\qcache\qcache-dev')
sys.path.append(r'S:\pipeline\qscripts\vendor\python')
#sys.path.append(r'S:\pipeline\qscripts\vendor\python3')

# import qload FIRST while testing with custom QShot package
import qload
qload.launch()

import qshot
qshot.__version__
import qcam
qcam.__version__
#qshot.qload()
import qcache
"""
qshot.wing()
qshot.refresh()
qshot.qshot()
"""
"""
import qcache.build_anim_scene.gui as gui
animGui = gui.BuildAdnimSceneGui()
animGui.show()

import qcam
qcam.publishShotlist()
"""
import qcam
qcam.playlistWindow()
from qcam import playblast_gui
playblast_gui.PlayblastGui()

from qshot.qt import launch
from qshot.qt.qtawesome.icon_browser import IconBrowser
launch.launch(IconBrowser)
browser = IconBrowser(parent)
browser.show()
import qtpy


qshot.qload()
import qload_beta.launch
qload_beta.launch.launch()