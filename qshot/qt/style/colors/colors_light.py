import qshot as _qshot
from qshot.qt.color import ColorName, ColorList
from qshot import odict as _odict

_NOISY = False

_BASE   = 255   # list background, tab stripe, button borders
_WINDOW = 255   # general background color
_TEXT   = 22
_BUTTON = 1

# used by grid, not by gui
COLORS3 = {
    # Base (QPalette.Window): Used mostly as the background color for text
    # entry widgets, but can also be used for other painting - such as the
    # background of combobox drop down lists and toolbar handles.
    '2base_value':      _BASE,

    'window_value':    _WINDOW,
    'text_value':      _TEXT,

    # Button: The general button background color. This background can be
    # different from Window as some styles require a different background
    # color for buttons. Not sure if this is in use
    '2button_value':    _TEXT,

    'base_rgb':   (_BASE,_BASE,_BASE),
    'window_rgb': (_WINDOW,_WINDOW,_WINDOW),
    'button_rgb': (_BUTTON,_BUTTON,_BUTTON), # button, scrollbar, header
    'text_rgb':   (_TEXT,_TEXT,_TEXT),
    '2rowDarkNot_rgb':  (65,65,65),
    '2rowLightNot_rgb': (57,57,57),
}
BASE_RGB   = COLORS3['base_rgb']
WINDOW_RGB = COLORS3['window_rgb']
BUTTON_RGB = COLORS3['button_rgb']
TEXT_RGB   = COLORS3['text_rgb']

def _paletteColors():
	return {
	 'base': BASE_RGB,
	 'brightText': 240,
	 'button': BUTTON_RGB,
	 'disabledBackground': (60, 60, 60),
	 'disabledText': (115, 115, 115),
	 'highlight': (57, 81, 114),
	 'text': TEXT_RGB,
	 'viewBackground': 47,
	 'viewButtonText': (222, 1, 1),
	 'viewHighlight': (72, 78, 94),
	 'viewText': 220,
	 'window': WINDOW_RGB
	}

grid = _qshot.sdict(**{
    # colors must be tuples or string - if it's just a single int, Qt named colors will be used
    #'gridLines':   COLORS3['window_value']+110,
    #'gridLines':   40,
    'gridColors_gridLines':   COLORS3['window_value']-18,
    'gridColors_rowLight':    COLORS3['window_value']-5,
    'gridColors_rowDark':     COLORS3['window_value']-10,
    # shotgun colors:
    #'gridLines':   (204, 206, 210),
    #'rowLight':    (232, 234, 237),
    #'rowDark':     (230, 232, 235),

    'gridColors_text':        COLORS3['text_value'],

    # trying out a lot of different grid selection highlight colors
    'gridColors_rowSelected': {0: '#394a68', # default
                    1: (68,121,186),
                    2: (76,128,191),
                    3: '#39669d', # rgb(57,102,157)
                    4: '#394a68', # (52,74,104) # steven's color
                    5: '#395984', # middle between 3 and 4
                    6: '#376196'}[0], # middle between 3 and 4,
    '2rowHover':    (36,50,87),
    '2hoverCells':  (62,76,52),

    'gridColors_groupRowBackground': '#dcdee1',
    'gridColors_groupRowBorder': _BASE,
    'gridColors_groupRowLine': 180,

    #'note:rowLight': (255,251,209),
    #'note:rowDark':  (218,234,254),

    'light:rowHover': (255,251,209),
    'light:rowSelected': (218,234,254),

    # `colors_updated_by_gui` will be set by the interactive color editor
    # gui when it's used, to force updating the delegates' cached colors
    'colors_updated_by_gui': False,
})
grid._hello = __file__

# colors must be tuples or string - if it's just a single int, Qt named colors will be used
for k,v in grid.items():
	if isinstance(v, int):
		grid[k] = (v,v,v)


accordion = {
    'show_border':     _NOISY,
    'border_color':    (11,11,11),
    'fill_header':     True,
    'headerColor':     (95,150,223),
    'highlightColor':  (255,255,255),
    'borderColor':     (136,201,134),
    'textColor':       (230,230,230),
    'textColor_disabled': (150, 150, 150),
}

class seqlist_task_status:
	default = COLORS3['text_rgb']
	wtg  = 'grey'
	#ip   = (194,235,197) #beta2
	#ip   = (143,246,132) # strong
	ip   = 'darkgreen'
	#hld  = (231,226,181) beta2
	#hld  = (255,247,125)
	hld  = 'orange'
	fin  = 'darkblue'
	show_text_color = True
	show_wtg  = True
	show_ip   = True
	show_hld  = True
	show_fin  = True
	show_separate_ip_hld = True
	show_apr_as_fin = True

class asset_cell:
	default     = 'darkgrey'
	char        = 'blue'
	prop_bakery = '#9fffaa'
	prop_morten = '#9fffaa'
	prop        = 'green'
	prop2       = 'red' # dimmer
	set         = 'fuchsia' #'#bddbfe'
	set2        = 'pink' # dimmer
	vfx         = 'brown'
	vehicle     = 'orange'
	setdress    = 'grey'

class slateColumns:
	nameSeq = 'lightgreen'
	nameShot = 'yellow'

class taskSummary:
	gridBackground = (227, 255, 229)
	text          =  COLORS3['text_rgb']
	grey          =  (80,  80,  80)
	text          =  (44, 44, 44)
	bidDays       =  (90, 90, 90)
	error         =  'red'
	overdue       =  (255, 80, 80)
	overdueFinal  =  (200, 100, 100)
	darkGreen     =  'darkgreen'

class versionSummary:
	gridBackground = (229,255,201)

class editSummary:
	gridBackground = (209,225,255)

class slateColumns(ColorList):
	nameSeq = ColorName('darkgreen')
	nameShot = ColorName('blue')

	class count(ColorList):
		countDefault   = ColorName('darkgrey')
		countMultiple  = ColorName('orange')
		codeSingle     = ColorName('darkblue')
		codeMultiple   = ColorName('blue')


_qubeColorsConfig = _odict()
_qubeColorsConfig['running']    = {'rgb': (216, 255, 216),  'text': 'dark'}
_qubeColorsConfig['locked']     = {'rgb': (255, 255, 100),  'text': 'dark'}
_qubeColorsConfig['idle']       = {'rgb': (255, 255, 255),  'text': 'dark'}
_qubeColorsConfig['down']       = {'rgb': (130, 130, 130),  'text': 'dark'}
_qubeColorsConfig['none']       = {'rgb':(148, 129, 123),   'text': 'dark'}
_qubeColorsConfig['complete']   = {'rgb':(216, 229, 254),   'text': 'dark'}
_qubeColorsConfig['textSelectedRow'] = {'rgb':(0, 5, 232),   'text': 'dark'}