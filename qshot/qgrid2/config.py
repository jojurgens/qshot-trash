import qshot
from qshot.qt import QtGui, Qt, _QT5 # temp
import qshot.icons2 as qicons

firstColAutoHide = not _QT5
hideFirstColInMenu = True #not _QT5
firstColWidth = 20
firstColIndentation = 25
firstColName = ' '
firstColNameDeprecated = 'hack'

class REFACTOR_2024:
	betaSchmeta = 'dev' in __file__.lower()

	use_item_getRowData = betaSchmeta
	use_item_getRowData_validate = use_item_getRowData
	getRowData_dont_require_item_argument = betaSchmeta
	getRowData_dont_allow_columnString = betaSchmeta
	deprecate_ID_attribute = betaSchmeta
	deprecate_item_ROOT_attribute = betaSchmeta
	dont_swallow = betaSchmeta

DEFAULT_COLUMN_WIDTH = 50
HEADER_DEBUG_TOOLTIPS = False
SUBCHILDREN_TEST = True

HTML_HEADERS = {
	'default': False,
	'fontSize': 9,
	'highlight': False
}
PAINT_GRIDLINE_CELL_UNDERCURSOR = False
_CRASHING_IS_BAD = True

# beta functionality
HIGHLIGHT_ACTIVE_CELL = False # '#546b3b' if qshot.DEBUGMODE else False
HIGHLIGHT_VERTICAL    = '#44617b' if qshot.DEBUGMODE else False
COLUMNS_RESTORE_DEFAULTS = False

class CRASHY:
	dataIsQObject = False
	dataEmitLayoutChanged = False if dataIsQObject else False

	buildModel_deleteLater = False
	buildData_deleteLater = False #if dataIsQObject else False
	buildModel_emitLayoutChanged = False

	setOnData_controller              = False
	setOnData_requestRefreshCallback  = False

	clearData = False   # Empty previous DisplayData
	clearModel = True  # Empty previous TreeModel
	clearStore = True  # Empty previous TreeModel.store
	clearItems = True  # Empty all TreeItems, GroupItems, RootItem
	trackItems = False
	fixClearMethod = True
	setGroupingCrash = False
	fixClearMethod = True
	deprecateInjectGrid = True
	refreshModelAfterUpdate = True

	"""
	abortWhenModelDestroyed: The controller will empty previous model and
	delete the objects when replacing the model on views. By then aborting any
	call to model.index() and model parent() on the previous model instance, we
	can probably avoid a problem that's been causing crashes and errors for
	several years - where various model methods continue being called on the
	previous model even though it has been deleted.
	"""
	abortWhenModelDestroyed = True

	"""pysideThumbScaleFix - avoid a lot of crashes from PySide2"""
	pysideThumbScaleFix = True

	emitLessSelectionData = True
	disableMousePressSignalsFromView = False

	separateFlatAndGroupStore = True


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
VERY_BIG_TOOLTIP = False

THUMBNAIL_SIZES = [
		    ( 64,  36),
		    #( 96,  54),
		    (128,  72),
		    (320, 180),
		    #(512, 288),
		    (720, 405)]


from qshot import loggers
CRAZY_LOGGING = False
_INSANE_LOGGING = False
PRINT_MODEL_ERRORS = False

LOGLEVELS = {
	'qshot.qgrid_loading':     loggers.NAG2 if CRAZY_LOGGING else loggers.NOTICE,
	'qshot.qgrid.controller':  loggers.NAG2 if CRAZY_LOGGING else loggers.NOTICE,
	'qshot.qgrid.model':       loggers.NAG2 if CRAZY_LOGGING else loggers.NOTICE,
	'qshot.qgrid.view':        loggers.NAG2 if CRAZY_LOGGING else loggers.NOTICE,
	'qshot.qgrid.store':       loggers.NAG2 if CRAZY_LOGGING else loggers.NOTICE,
	'qshot.qgrid.filmstrip':   loggers.NAG2 if CRAZY_LOGGING else loggers.NOTICE,
	'qshot.qgrid.ColumnList':  loggers.NAG2 if CRAZY_LOGGING else loggers.NOTICE,
	'qshot.qgrid.ViewManager': loggers.NAG2 if CRAZY_LOGGING else loggers.NOTICE,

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