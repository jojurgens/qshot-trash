# Embedded file name: C:\qvisten_pipeline\qshot-dev\qshot_debug.py
import os, sys, time
_here = os.path.dirname(__file__)

if __name__ == '__main__':
    sys.stdout = open(_here + '/QSHOT_LOG.txt', 'w')
    sys.stderr = open(_here + '/QSHOT_ERRORS.txt', 'w')

    tm = time.time()
    import _init_qt
    print 'Imported Qt in {0:.2f} sec'.format(time.time() - tm)

    tm = time.time()
    QtCore, QtGui, Qt, qapp = _init_qt.startup(applyStyle=False, getQtModules=True)
    print 'Start Qt', round(time.time() - tm, 3)

    tm = time.time()
    import _qshot_bootstrap as bootstrap
    print 'Imported _qshot_bootstrap in {0:.2f}'.format(time.time() - tm)

    tm = time.time()
    import qshot.core
    print 'Imported qshot.core in {0:.2f} sec'.format(time.time() - tm)

    tm = time.time()
    import qshot.qt
    print 'Imported qshot.qt in {0:.2f} sec'.format(time.time() - tm)
else:
    import _init_qt
    import _qshot_bootstrap as bootstrap

def main():
    qapp, splashscreen = _init_qt.show_qshot_splashscreen(qshot_version=bootstrap.__version__)
    import qshot.gui.manage
    app, gui = qshot.gui.manage.launch(parent=None, splashscreen=splashscreen, errorlogger='')
    qapp.exec_()
    return


if __name__ == '__main__':
    main()