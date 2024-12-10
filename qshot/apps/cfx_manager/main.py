import os, sys

def launch(parent, projectcode='fullgass'):
    from qshot.apps.cfx_manager import app
    manager = app.CFxManager(parent, gui=True, projectcode=projectcode)
    manager.window.show()
    return manager


if __name__=='__main__':
    # Add this version of Qshot to top of sys.path when running this file directly
    x = os.path.dirname(__file__)
    while not os.path.exists(x + '/_qshot_bootstrap.py'):
        x = os.path.dirname(x)
    sys.path.insert(1, x)

    from qshot.qt.QtGui import QApplication
    from qshot.qt.style import applyStyle
    from qshot.lib.qdebug.widgets import make_debug_hotkeys

    qapp = QApplication([])
    applyStyle()
    if len(sys.argv) > 1:
        projectcode = sys.argv[1]
    else:
        projectcode = 'fullgass'
    manager = launch(None, projectcode)
    make_debug_hotkeys(manager.window)

    sys.exit(qapp.exec_())


