import qshot as _qshot
from qshot.qt.color import Color2, ColorName, ColorList
from qshot import odict as _odict

_NOISY = False

_BASE   = 255   # list background, tab stripe, button borders
_WINDOW = 255   # general background color
_TEXT   = 22
_BUTTON = 1

class Colors:
	# https://doc.qt.io/qt-6/qpalette.html#ColorRole-enum

    # (QPalette.Base): Used mostly as the background color for text
    # entry widgets, but can also be used for other painting - such as the
    # background of combobox drop down lists, toolbar handles, tab stripe, button borders
	#base   =  (210, 212, 215)
	base   =  (255, 255, 255)

	#window =  (250, 252, 255)   # A general background color
	window =  (255, 255, 255)   # A general background color

	# (QPalette.Text) The foreground color used with Base. This is usually
	# the same as the WindowText, in which case it must provide good contrast
	# with Window and Base.
	text = (22, 22, 22)

    # Button: The general button background color. This background can be
    # different from Window as some styles require a different background
    # color for buttons. Used by scrollBars, QHeaders, etc
	button = (230, 232, 235)

def _paletteColors():
	return {
	 'base': Colors.base,
	 'brightText': 240,
	 'button': Colors.button,
	 'disabledBackground': (60, 60, 60),
	 'disabledText': (115, 115, 115),
	 'highlight': (57, 81, 114),
	 'text': Colors.text,
	 'viewBackground': 47,
	 'viewButtonText': (222, 1, 1),
	 'viewHighlight': (72, 78, 94),
	 'viewText': 220,
	 'window': Colors.window
	}

happyGridColors = _qshot.sdict(**{
    # colors must be tuples or string - if it's just a single int, Qt named colors will be used
    #'gridLines':   Colors.window+110,
    #'gridLines':   40,
    'gridColors_gridLines':   Colors.window[0]-18,
    'gridColors_rowLight':    Colors.window[0]-5,
    'gridColors_rowDark':    Colors.window[0]-10,

    'gridColors_text':        Colors.text,

    # trying out a lot of different grid selection highlight colors
    'gridColors_rowSelected': {0: '#394a68', # default
                               1: (68,121,186),
                               2: (76,128,191),
                               3: '#39669d',  # rgb(57,102,157)
                               4: '#394a68',  # (52,74,104) # steven's color
                               5: '#395984',  # middle between 3 and 4
                               6: '#376196'}[0], # middle between 3 and 4,

    'gridColors_groupRowBackground': '#dcdee1',
    'gridColors_groupRowBorder': Colors.base[0],
    'gridColors_groupRowLine': (180, 180, 180),

    #'note:rowLight': (255,251,209),
    #'note:rowDark':  (218,234,254),

    'light:rowHover': (255,251,209),
    'light:rowSelected': (218,234,254),

    # `colors_updated_by_gui` will be set by the interactive color editor
    # gui when it's used, to force updating the delegates' cached colors
    'colors_updated_by_gui': False,
})
happyGridColors._hello = __file__

# colors must be tuples or string - if it's just a single int, Qt named colors will be used
for k,v in happyGridColors.items():
	if isinstance(v, int):
		happyGridColors[k] = (v, v, v)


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
	default = Colors.text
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
	text          =  Colors.text
	grey          =  (80,  80,  80)
	text          =  (44, 44, 44)
	bidDays       =  (90, 90, 90)
	error         =  'red'
	overdue       =  (255, 80, 80)
	overdueFinal  =  (200, 100, 100)
	darkGreen     =  'darkgreen'

class versionSummary:
	gridBackground = (229,255,201)
	text = '#BAA793'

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
		codeZero       = ColorName('darkGrey')


# new 2023 way. Been trying this so many different ways it's silly
class BackgroundForegroundColors(object):
	def __init__(self, bg, fg):
		self.bg = Color2(bg) if bg else None
		self.fg = Color2(fg) if fg else None
_bgfg = BackgroundForegroundColors

class QClockRows(object):
	error      = _bgfg('red', 'black')
	ended      = _bgfg('#383f45', (127, 127, 127))
	endedToday = _bgfg(ended.bg, '#6eaa86')
	past       = _bgfg('#3a637c', None)
	today      = _bgfg('#3d7051', None)
	future     = _bgfg('#2e3e4e', None)
	default    = _bgfg('#214365', None)
