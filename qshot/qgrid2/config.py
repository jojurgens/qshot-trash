from qshot.qt import Qt # temp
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

THUMBNAIL_PROXY = False
USE_QIMAGE = True

delegate_defaults = {'alternatingRowColors': True,
                     'highlightSelectedRow': True,
                     'hoverCells': False,
                     'hoverRows': True,
                     'showGridLines': True,
                     'showHorizontalLines': True,
                     'showVerticalLines': True,
                     'minimumColumnWidth': 30,
                     'minimumRowHeight': 20,
                     'cardWidth': 200}

# debug
SIGNALS = True # disable all emits
CLICK = True
DOUBLECLICK = True
DELEGATES = True
CONTEXT_SIGNALS = True
MODELTEST = True


# DELEGATE_DRAW_GRID is an attempt at painting the grid only once,
# rather than on every cell, but it ain't working  properly
DELEGATE_DRAW_GRID = True

THUMBNAIL_SIZES = [
		    ( 64,  36),
		    #( 96,  54),
		    (128,  72),
		    (320, 180),
		    #(512, 288),
		    (720, 405)]