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
    app = QtGui.QApplication([])
    if 1:
        _splash_pix = QtGui.QPixmap(Path(__file__).parent / 'task_status.png')
        _splashscreen = QtGui.QSplashScreen(_splash_pix)
        _splashscreen.showMessage('Task Status', QtCore.Qt.AlignTop|QtCore.Qt.AlignRight,
                                  QtCore.Qt.black)
        _splashscreen.show()


from qshot.apps.task_status import *


if __name__=='__main__':
    window = main()
    import qshot.qt.darkscheme as scheme
    darkScheme = scheme.DarkScheme(style='plastique', button=(75,75,75))
    darkScheme.applyStyle(window)
    window.tabWidget.setCurrentWidget(window.solanWeekly)
    app.exec_()
