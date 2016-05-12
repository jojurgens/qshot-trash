# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp,time
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
    x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

from qshot.qt import QtGui, QtCore, Qt, set_windows_app_id
from qshot import Path

if __name__=='__main__':
    qapp = QtGui.QApplication([])
    try:
        _splash_pix = QtGui.QPixmap(Path(__file__).parent / 'task_status.png')
        SPLASH = QtGui.QSplashScreen(_splash_pix)
        #SPLASH.showMessage('Task Status', QtCore.Qt.AlignTop|QtCore.Qt.AlignRight,
        #                          QtCore.Qt.black)
        SPLASH.show()
    except:
        pass


from qshot.apps.task_status import *


if __name__=='__main__':
    window = main()
    import qshot.qt.darkscheme as scheme
    darkScheme = scheme.DarkScheme(style='plastique', button=(75,75,75))
    darkScheme.applyStyle(window)
    window.tabWidget.setCurrentWidget(window.solanWeekly)
    SPLASH.hide()
    qapp.exec_()
