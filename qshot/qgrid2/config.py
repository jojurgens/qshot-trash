import socket
_HOSTNAME = socket.gethostname().lower()
_KRISTIANSAND = _HOSTNAME=='stasjon109' or _HOSTNAME.startswith('kr')

from qshot.qt import QtGui, Qt, QT_VERSION # temp
import qshot.icons2 as qicons

THUMBNAIL_CONFIG = {
    'thread':      True,
    'mouseDown':   False,
    'scrollWheel': True,
    'threadMinimum': 100,
    'scale':       True,
    'quality':     [Qt.IgnoreAspectRatio,
                    Qt.SmoothTransformation],
    'single':      True,
    'scaleTwice':  False,
    #'testImagePath': r"S:\pipeline\qshot_storage2\placeholders\IndianHeadTestPattern16x9_redBorder_290.png",
    'testImagePath': r"C:\qvisten_pipeline\qshot\icons\BigBuckBunny_640.png",
    'placeHolderPath': qicons.gui.transparent,
    'tooltip':     False
}

USE_QIMAGE = True
QT_IMAGE_CLASS = QtGui.QImage if USE_QIMAGE else QtGui.QPixmap

FAST_AND_BUGGY = QT_VERSION != 'PySide2'

delegate_defaults = {'alternatingRowColors': True,
                     'highlightSelectedRow': True,
                     'hoverCells': False,
                     'hoverRows': True,
                     'showGridLines': True,
                     'showHorizontalLines': True,
                     'showVerticalLines': True,
                     'minimumColumnWidth': 20,
                     'minimumRowHeight': 20,
                     'cardWidth': 200}

# debug
SIGNALS = True # disable all emits - some old debug thing
CLICK = True
DOUBLECLICK = True
DELEGATES = True
CONTEXT_SIGNALS = True
MODELTEST = False
THUMBNAIL_PROXY = False
CINEMASCOPE_HACK = False
INSTACLICK_CHECKBOX = True

# DELEGATE_DRAW_GRID is an attempt at painting the grid only once,
# rather than on every cell, but it ain't working  properly
DRAW_GRID = True

THUMBNAIL_SIZES = [
		    ( 64,  36),
		    #( 96,  54),
		    (128,  72),
		    (320, 180),
		    #(512, 288),
		    (720, 405)]


import qshot.loggers2 as _loggers
CRAZY_LOGGING = False
_INSANE_LOGGING = False
PRINT_MODEL_ERRORS = 1

LOGLEVELS = {
	'controller': _loggers.NOTICE,
	'model':      _loggers.NOTICE,
    'view':       _loggers.NOTICE,
	'store':      _loggers.NOTICE,
	'filmstrip':  _loggers.NOTICE,

    'view_mouseMoveEvent': CRAZY_LOGGING,
    'View.getSelected': CRAZY_LOGGING,
    'View.getSelectedIndexes': _INSANE_LOGGING,
    'Model.data': CRAZY_LOGGING,
    'Model.flags': CRAZY_LOGGING,
    'Model.headerData': CRAZY_LOGGING,
    'Model.index': CRAZY_LOGGING,
    'Model.parent': CRAZY_LOGGING,
    'Model.rowCount': CRAZY_LOGGING,
    'Model.columnCount': CRAZY_LOGGING,
    'Model.getItem': CRAZY_LOGGING,
    'Model.columnCount': CRAZY_LOGGING,
    'Model.setupModelData_addRow': CRAZY_LOGGING,
    'Model.sort': CRAZY_LOGGING,
    'Model.group': CRAZY_LOGGING,
    'TreeView.onColumnResized': False,
    'TreeView.thumbnail_resize': CRAZY_LOGGING,

    'store._createGroupItem': False,
    'store._createGroupEntry': _INSANE_LOGGING,
    'store.RowStore': False,
    'store.sort': False,
    'store._doCreateGroupItem': False

}