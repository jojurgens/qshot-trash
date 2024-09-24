import os, sys

if __name__=='__main__':
    # Add this version of Qshot to top of sys.path when running this file directly
    x = os.path.dirname(__file__)
    while not os.path.exists(x + '/_qshot_bootstrap.py'):
        x = os.path.dirname(x)
    sys.path.insert(1, x)

    from qshot.qt.QtGui import QApplication
    from qshot.qt.style import applyStyle
    from qshot.apps.cfx_manager import app
    from qshot.lib.qdebug.widgets import make_debug_hotkeys

    qapp = QApplication([])
    applyStyle()

    manager = app.CFxManager(gui=True)

    make_debug_hotkeys(manager.window)
    manager.window.show()

    sys.exit(qapp.exec_())
