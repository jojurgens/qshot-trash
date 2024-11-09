"""
Do main Qt imports and api version setting as early as possible, so that
splashscreen is shown before the rest of Qshot is imported. Importing
``qshot.core`` takes about 0.5 seconds when pyc files don't exist yet - and
since we're really into premature optimization, that's way too long to wait
for the splashscreen)

This script chooses which version of Qt to use. The default is PyQt4, but
this is switched automatically to PySide in Rv, and PySide2 inside Maya,
Nuke, Houdini etc. To force a different Qt version with standalone Python,
set QSHOT_QT_VERSION environment variable, or call any QShot script with
`-qt pyqt4|pyside|pyside2|pyqt5|pyqt6|pyside6`

Note that PyQt6/PySide6 are not supported yet, but this script will still
set QT_VERSION to either of them if they are requested. This is to allow for future support.
"""
import os, sys, time

_PRINT_TIMING = True

_SPLASHSCREEN_PATH = r"S:\pipeline\qshot_storage2\splash\kid.jpg"
_SPLASHSCREEN_PATH = r'qshot_xmas.jpg'
_MAX_DIMENSIONS = (600, 800)
_AI = False # let the user know if splash is AI
_TEXT_TOP = False
_COLOR_AI = 'black'
_COLOR_MAIN = 'grey'
_COLOR_TOP = ''
_COLOR_BOTTOM = ''
##else:
##    _SPLASHSCREEN_PATH = 'qshot_3.13'
##    _MAX_DIMENSIONS = (600, 650)
##    _AI = False
##    _TEXT_TOP = False
##    _COLOR_AI = ''
##    _COLOR_MAIN = 'white'
##    _COLOR_TOP = ''
##    _COLOR_BOTTOM = ''

import _qshot_bootstrap

# Choose which version of Qt to use. The default is PyQt4, but this is
# switched automatically to PySide2 when running in Maya, Nuke, Houdini, Rv, etc.
_args = _qshot_bootstrap.simple_argparse()
_qt_arg = _args.get('qt', '').lower()
if (_qt_arg == 'pyside2' or any(
    [x in sys.executable.lower() for x in ('maya', 'nuke', 'houdini', 'rv')])):
    QT_VERSION = 'PySide2'
elif _qt_arg:
    QT_VERSION = (_qt_arg[:2].capitalize() + _qt_arg[2:].capitalize())
elif sys.version_info.major == 3:
    QT_VERSION = 'PySide2'
else:
    QT_VERSION = 'PyQt4'
del _args

tm = time.time()


def _desperately_try_to_import_any_qt_version():
    if _qshot_bootstrap.NO_QT:
        return {}, 'N/A', None, None, None

    global QT_VERSION
    binding, QtCore, QtGui, QtWidgets = None, None, None, None

    def _import_pyqt4():
        try:
            import sip  # type: ignore
            for thing in ('QDate', 'QDateTime', 'QString', 'QTextStream',
                          'QTime', 'QUrl', 'QVariant'):
                sip.setapi(thing, 2)
        except:
            # Let's just assume this has already been done -
            # Qt will fail soon enough otherwise
            pass

        import PyQt4 as binding
        from PyQt4 import QtCore, QtGui
        return binding, QtCore, QtGui, QtGui

    def _import(name):
        try:
            binding = __import__(name)
            QtCore = __import__(name + '.QtCore', fromlist=[None])
            QtGui = __import__(name + '.QtGui', fromlist=[None])
            QtWidgets = __import__(name + '.QtWidgets', fromlist=[None])
            return binding, QtCore, QtGui, QtWidgets
        except:
            return None, None, None, None

    _tried_pyside6 = False
    if QT_VERSION == 'PySide6':
        binding, QtCore, QtGui, QtWidgets = _import('PySide6')
        if not binding:
            print('Failed to import PyQt6. Falling back to PyQt6...')
            QT_VERSION = 'PyQt6'
            _tried_pyside6 = True

    if QT_VERSION == 'PyQt6':
        binding, QtCore, QtGui, QtWidgets = _import('PyQt6')
        if not binding:
            if not _tried_pyside6:
                print('Failed to import PyQt6. Falling back to PySide6...')
                binding, QtCore, QtGui, QtWidgets = _import('PySide6')
                if binding:
                    print('Using PySide6')
                    QT_VERSION = 'PySide6'
                else:
                    print('Failed to import PySide6. Falling back to PyQt5...')
                    QT_VERSION = 'PyQt5'

    if QT_VERSION == 'PyQt4':
        try:
            binding, QtCore, QtGui, QtWidgets = _import_pyqt4()
            QtWidgets = QtGui
        except ImportError:
            print('Failed to import PyQt4. Falling back to PySide2...')
            QT_VERSION = 'PySide2'

    if QT_VERSION == 'PySide2':
        binding, QtCore, QtGui, QtWidgets = _import('PySide2')
        if not binding:
            print('Failed to import PySide2. Falling back to PyQt5...')
            QT_VERSION = 'PyQt5'
            _happyQt = False

    if QT_VERSION == 'PyQt5':
        binding, QtCore, QtGui, QtWidgets = _import('PyQt5')
        if not binding:
            print('Failed to import PyQt5. Falling back to PySide2...')
            QT_VERSION = 'PySide2'
            binding, QtCore, QtGui, QtWidgets = _import('PySide2')
            if binding:
                print('Managed to import PySide2, praise the Lord!')
            else:
                if sys.version_info.major == 3:
                    print('Failed to import PySide2.')
                    QT_VERSION = ''
                else:
                    print('Failed to import PySide2.')
                    try:
                        binding, QtCore, QtGui, QtWidgets = _import_pyqt4()
                        QT_VERSION = 'PyQt4'
                        print('Managed to import PyQt4, praise the Lord!')
                    except:
                        print('Failed to import PyQt4. Giving up now...')

    if not binding:
        # If all attempts at importing Qt failed miserably, we won't raise any
        # exception here, since we want to avoid errors when running scripts that
        # don't necessarily require any gui, but still attempt to import this
        # module for some reason. If the user is trying to run a gui, they'll
        # notice that Qt is missing soon enough
        print(
            'Failed to import any Qt binding. All hope is lost. Check your Python installation!'
        )
        QT_VERSIONDATA = {}
    else:
        if QT_VERSION.startswith('PySide'):
            QT_VERSIONDATA = {
                'binding': QT_VERSION,
                'binding_version': binding.__version__,
                'qt_version': QtCore.__version__
            }
        else:
            QT_VERSIONDATA = {
                'binding': QT_VERSION,
                'binding_version': QtCore.PYQT_VERSION_STR,
                'qt_version': QtCore.QT_VERSION_STR
            }

        QT_VERSIONDATA.update({
            'binding': QT_VERSION,
            'binding_path': os.path.dirname(binding.__file__)
        })
        QT_VERSION_STR = '{binding} {binding_version} (Qt {qt_version})'.format(
            **QT_VERSIONDATA)
        # Set environment variable required by qtpy
        os.environ['QT_API'] = QT_VERSION.lower()
    return QT_VERSIONDATA, QT_VERSION_STR, QtCore, QtGui, QtWidgets

QT_VERSIONDATA, QT_VERSION_STR, QtCore, QtGui, QtWidgets \
 = _desperately_try_to_import_any_qt_version()

if '-print_imports' in sys.argv:
    for _k, _v in QT_VERSIONDATA.items():
        print('   Qt {:<20} {}'.format(_k + ':', _v))

_PYQT4 = QT_VERSION == 'PyQt4'
_PYQT5 = QT_VERSION == 'PyQt5'
_PYQT6 = QT_VERSION == 'PyQt6'
_PYQT = any([_PYQT4, _PYQT5, _PYQT6])
_PYSIDE2 = QT_VERSION == 'PySide2'
_PYSIDE6 = QT_VERSION == 'PySide6'
_QT5 = _PYQT5 or _PYSIDE2
_QT6 = _PYQT6 or _PYSIDE6
FUCK_QT6 = _QT6

def startup(applyStyle='dark', getQtModules=False):
    """
    Do initial imports of Qt and create the QApplication object.
    It's rather important that this is run at the beginning of any Qshot app's life cycle,
    BEFORE QAPplication is instanced!
    """
    ## if sys.version_info.major==3 and sys.version_info.minor >= 12:
    ##     # Avoid error: `QtWebEngineWidgets must be imported or  Qt.AA_ShareOpenGLContexts
    ##     # must be set before a QCoreApplication instance is created`
    ##     # Not sure what's the best solution here - just trying to get thinsg to
    ##     # work in Py 3.12 at this point
    ##     # Oh, never mind. Stil doesnt work...
    ##     from qtpy.QtWebEngineWidgets import QWebEngineView # type: ignore

    if hasattr(QtCore.Qt, 'AA_EnableHighDpiScaling'):
        QtWidgets.QApplication.setAttribute(QtCore.Qt.AA_EnableHighDpiScaling, True)

    if hasattr(QtCore.Qt, 'AA_UseHighDpiPixmaps'):
        QtWidgets.QApplication.setAttribute(QtCore.Qt.AA_UseHighDpiPixmaps, True)

    if QT_VERSION in ('PyQt5', 'PySide2'):
        for x in ('QApplication', 'QSplashScreen', 'QDesktopWidget'):
            setattr(QtGui, x, getattr(QtWidgets, x))

    if _PYSIDE2 or _PYQT5:
        if _PYQT5:
            from PyQt5.QtWebEngineCore import QtWebEngine
            QtWebEngine.initialize()
        else:
            # Set up OpenGL if needed (optional, based on environment)
            # app.setAttribute(Qt.AA_UseOpenGLES)  # Uncomment if OpenGL context issues are present
            pass

    if _QT6:
        qapp = QtGui.QGuiApplication.instance() or QtGui.QGuiApplication([])
    else:
        qapp = QtGui.QApplication.instance() or QtGui.QApplication([])

    if QT_VERSION == 'PySide2':
        import qshot.gui.ui.icons.qrc_pyside2
        import qshot.gui.ui.icons_gui.gui_qrc_pyside2
    elif QT_VERSION == 'PyQt5':
        print('Missing qrc for PyQt5')
    else:
        import qshot.gui.ui.icons.qrc
        import qshot.gui.ui.icons_gui.gui_qrc

    if applyStyle:
        tm = time.time()
        import qshot.qt.style
        qshot.qt.style.applyStyle(qt_version=QT_VERSION)
        if _PRINT_TIMING:
            print('IMPORT QSHOT.QT {0:.2f}'.format(time.time() - tm))

    if getQtModules:
        return QtCore, QtGui, QtCore.Qt, qapp

    return qapp
_init_qt = startup

# -----------------------------------------------------------------------------


class _SplashScreenDummy(object):
    VISIBLE = False
    _dummy = True

    def showMessage(self, *x, **xx):
        pass

    def _showSplashMessage(self, *x, **xx):
        pass

    def show(self, *x, **xx):
        pass

    def hide(self, *x, **xx):
        pass

    def deleteLater(self):
        pass


SPLASHSCREEN = _SplashScreenDummy()

def show_qshot_splashscreen(
        filename=_SPLASHSCREEN_PATH,
        qshot_version='',
        applyStyle='qshot',
        max_dimensions=_MAX_DIMENSIONS
    ):
    if 'python' not in sys.executable.lower():
        from qshot.qt.QtGui import QApplication
        return QApplication.instance() or QApplication([]), _SplashScreenDummy()
    tm = time.time()

    # Do the very first initial import of Qt modules.
    # We DO NOT use qshot.qt, in order to reduce the time spent before the
    # splashscreen shows (premature optimization is our specialty!)
    QtCore, QtGui, Qt, qapp = _init_qt(applyStyle=False, getQtModules=True)

    X = {
        'versionColor': (66, 66, 66),
        'drawLogo': False,
        'titleOffsetX': 20,
        'titleOffsetY': 20,
        'messageAlign': QtCore.Qt.AlignBottom | QtCore.Qt.AlignLeft,
        'messageColor': (180, 180, 180),
        'fontSize': 11
    }

    class Splash(QtWidgets.QSplashScreen):
        VISIBLE = None

        def __init__(self, parent, filename=filename):
            assert parent is not None
            super(Splash, self).__init__(parent)
            self.time_passed = None
            self.filename = filename

        def _showSplashMessage(self, message):
            self.showMessage(message, X['messageAlign'], QtGui.QColor(*X['messageColor']))

        def _setPen(self, color, painter):
            if isinstance(color, str):
                pen = QtGui.QPen(QtGui.QColor(color))
            else:
                pen = QtGui.QPen(QtGui.QColor(*color))
            painter.setPen(pen)

        def paintEvent(self, event):
            super(Splash, self).paintEvent(event)
            painter = QtGui.QPainter(self)
            painter.setRenderHint(painter.Antialiasing)


            r = self.rect()

            if _AI:
                font = QtGui.QFont()
                font.setPixelSize(14)
                painter.setFont(font)

                self._setPen(_COLOR_AI, painter)
                x, y, w, h = r.x(), r.y(), self.width(), self.height()
                painter.drawText(
                    (x + w - 40), (y + 10), 20, 20, Qt.AlignRight | Qt.AlignTop,
                    'AI'
                )

            font = QtGui.QFont()
            font.setPixelSize(X['fontSize'])
            painter.setFont(font)

            if _TEXT_TOP:
                self._setPen(_COLOR_TOP or _COLOR_MAIN, painter)
                x, y, w, h = r.x(), r.y(), self.width(), self.height()
                painter.drawText(
                    (x + w - 80), (y + 5), 75, 15,
                    Qt.AlignRight | Qt.AlignTop,
                    qshot_version
                )
            else:
                self._setPen(_COLOR_BOTTOM or _COLOR_MAIN, painter)
                #qshot_version = 'wFoo A\nBar B\nWoooop 3983'
                textWidth = painter.fontMetrics().width(qshot_version)
                lines = len(qshot_version.split('\n'))
                textHeight = painter.fontMetrics().height() * lines
                painter.drawText(
                    r.x() + r.width() - 5 - textWidth,
                    r.y() + r.height() - 5 - textHeight,
                    textWidth,
                    textHeight,
                    Qt.AlignRight | Qt.AlignBottom,
                    qshot_version
                )
            painter.end()

        def showEvent(self, event):
            super(Splash, self).showEvent(event)
            self.__class__.VISIBLE = True

        def hideEvent(self, event):
            super(Splash, self).hideEvent(event)
            self.__class__.VISIBLE = False

    splash_pix = None
    if sys.platform == 'darwin':
        if filename == 'qclock':
            splash_pix = QtGui.QPixmap(
                '/Users/hell/Library/Application Support/qvisten/qshot/shared/'
                'splashscreens/qclock.png')
        else:
            splash_pix = QtGui.QPixmap(
                '/Users/hell/Library/Application Support/qvisten/qshot/shared/'
                'splashscreens/qshot_3.13.png')
    else:
        if sys.platform == 'darwin':
            splashdir = os.path.join(
                os.getenv('HOME'),
                'Library/Application Support/qvisten/qshot/shared/splashscreens/'
            )
        else:
            if ':' in filename:
                splash_pix = QtGui.QPixmap(filename)
            else:
                if filename.lower()[-3:] not in ('jpg', 'png'):
                    filename += '.jpg'

                if os.path.exists(_qshot_bootstrap.SHARED_DIR +
                                  '/splashscreens'):
                    splashdir = _qshot_bootstrap.SHARED_DIR + '/splashscreens'
                else:
                    splashdir = os.path.dirname(
                        __file__) + '/resources/splashscreens/'

                splash_filepath = os.path.normpath(splashdir + '/' + filename)
                if os.path.exists(splash_filepath):
                    splash_pix = QtGui.QPixmap(splash_filepath)
                elif os.name == 'nt':
                    splash_pix = QtGui.QPixmap(
                        r'C:\qvisten_pipeline\qshot\shared\splashscreens\qshot_3.10-beta.jpg'
                    )
                else:
                    _applyStyle(applyStyle)
                    return qapp, None

    # Resize the image if needed
    if _PYQT4:
        screenGeometry = QtGui.QDesktopWidget().screenGeometry()
    else:
        screenGeometry = QtGui.QApplication.primaryScreen().availableGeometry()
        if screenGeometry.width() < 2000 and max_dimensions != (None, None):
            splash_pix = splash_pix.scaled(
                max_dimensions[0], max_dimensions[1],
                Qt.KeepAspectRatio, Qt.SmoothTransformation
            )

    if not splash_pix:
        _applyStyle(applyStyle)
        return qapp, None

    SPLASH = Splash(splash_pix)
    SPLASH.show()

    if _PRINT_TIMING:
        print('Showed splashscreen in {0:.2f}'.format(time.time() - tm))

    if applyStyle:
        _applyStyle(applyStyle)

    if 'python' in sys.executable:
        qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
        qapp.processEvents()

    global SPLASHSCREEN
    SPLASHSCREEN = SPLASH
    return qapp, SPLASH


def _applyStyle(styleName):
    # We apply style AFTER showing splashscreen. This makes for some slightly
    # clunky code, but there's less work to do before we can show the splash
    tm = time.time()
    import qshot.qt.style
    qshot.qt.style.applyStyle(styleName, QT_VERSION)
    if _PRINT_TIMING:
        print('APPLIED QSHOT.QT STYLE in {0:.2f} seconds'.format(time.time() -
                                                                 tm))


def _show_splashscreen(filename=_SPLASHSCREEN_PATH):
    SPLASH = None
    if '\\' in filename or '/' in filename:
        splash_pix_path = filename
    else:
        splash_pix_path = r'%s\splashscreens\%s' % (
            _qshot_bootstrap.SHARED_DIR, filename
        )

    if _PYSIDE2:
        from PySide2 import QtGui, QtWidgets
        QtCore, QtGui, Qt, qapp = _init_qt(getQtModules=True)

        splash_pix = QtGui.QPixmap(splash_pix_path)
        SPLASH = QtWidgets.QSplashScreen(splash_pix)
        SPLASH.show()

        QtGui.QApplication.processEvents()
        return qapp, SPLASH
    else:
        QtCore, QtGui, Qt, qapp = _init_qt(getQtModules=True)
        splash_pix = QtGui.QPixmap(splash_pix_path)
        SPLASH = QtGui.QSplashScreen(splash_pix)
        SPLASH.show()

        QtGui.QApplication.processEvents()
        return qapp, SPLASH


if __name__ == '__main__':
    qapp, SPLASH = show_qshot_splashscreen()
    qapp.exec_()
