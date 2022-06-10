# All the color config and stylesheet classes are an absolute mess, but
# cleaning this up is a lot of work as long as we need to support Qshot 2, so
# leave it for now.

import qshot as _qshot
from qshot import odict as _odict
_NOISY = False

if _qshot._GUI_STYLE == '2x':
	# colors
	_BASE = 35     # list background, tab stripe, button borders
	_WINDOW = 65   # general background color
	_TEXT = 220
	_BUTTON = 80

	if _qshot.EXECUTABLE=='rv':
		_BASE = 45
		_WINDOW = 50

	# used by grid, not by gui
	COLORS3 = {
		'base_value':  _BASE,
		'window_value':_WINDOW,
		'text_value':  _TEXT,
		'button_value':_TEXT,
		'base_rgb':   (_BASE,_BASE,_BASE),
		'window_rgb': (_WINDOW,_WINDOW,_WINDOW),
		'button_rgb': (_BUTTON,_BUTTON,_BUTTON), # button, scrollbar, header
		'text_rgb':   (_TEXT,_TEXT,_TEXT),
		'rowDarkNot_rgb':  (65,65,65),
		'rowLightNot_rgb': (57,57,57),
	}
else:
	if _qshot.DEBUGMODE or _qshot._RUNNING_QCLOCK2:
		_BASE   = 35   # list background, tab stripe, button borders, group row etc
		_WINDOW = 43   # general background color
	else:
		_BASE   = 45   # list background, tab stripe, button borders
		_WINDOW = 53   # general background color

	_TEXT   = 220
	_BUTTON = 80

	if _qshot.EXECUTABLE=='rv':
		_BASE = 45
		_WINDOW = 50

	# used by grid, not by gui
	COLORS3 = {
		# Base (QPalette.Window): Used mostly as the background color for text
		# entry widgets, but can also be used for other painting - such as the
		# background of combobox drop down lists and toolbar handles.
		'base_value':      _BASE,

		'window_value':    _WINDOW,
		'text_value':      _TEXT,

	    # Button: The general button background color. This background can be
	    # different from Window as some styles require a different background
	    # color for buttons. Not sure if this is in use
		'button_value':    _TEXT,

		'base_rgb':   (_BASE,_BASE,_BASE),
		'window_rgb': (_WINDOW,_WINDOW,_WINDOW),
		'button_rgb': (_BUTTON,_BUTTON,_BUTTON), # button, scrollbar, header
		'text_rgb':   (_TEXT,_TEXT,_TEXT),
		'rowDarkNot_rgb':  (65,65,65),
		'rowLightNot_rgb': (57,57,57),
	}

	### used by grid, not by gui
	##COLORS3 = {
	##	# Base (QPalette.Window): Used mostly as the background color for text
	##	# entry widgets, but can also be used for other painting - such as the
	##	# background of combobox drop down lists and toolbar handles.
	##	'base': _BASE,
	##	'window': COLORS3['window_value'],
	##
	##
	##	# Button: The general button background color. This background can be
	##	# different from Window as some styles require a different background
	##	# color for buttons. Not sure if this is in use
	##	'button': 210,
	##	'text': 220
	##}

_blueHighlight = {0: '#394a68', # default
                  1: (68,121,186),
                  2: (76,128,191),
                  3: '#39669d', # rgb(57,102,157)
                  4: '#394a68', # (52,74,104) # steven's color
                  5: '#395984', # middle between 3 and 4
                  6: '#376196'} # middle between 3 and 4

grid = _qshot.sdict(**{
    # colors must be tuples or string - if it's just a single int, Qt named colors will be used
    #'gridLines':   COLORS3['window_value']+110,
    #'gridLines':   40,
    'gridLines':   65,
    'rowLight':    COLORS3['window_value'],
    'rowDark':     COLORS3['window_value']-4,

    'text':        COLORS3['text_value'],
    'rowSelected': _blueHighlight[0],
    'rowHover':    (36,50,87),
    'hoverCells':  (62,76,52),

    'groupRowBackground': (37,37,37),
    'groupRowBorder': _BASE,
    'groupRowLine': (72,100,178), #(110,192,255),

    'note:rowLight': (255,251,209),
    'note:rowDark':  (218,234,254),

    'light:rowHover': (255,251,209),
    'light:rowSelected': (218,234,254),

    # `colors_updated_by_gui` will be set by the interactive color editor
    # gui when it's used, to force updating the delegates' cached colors
    'colors_updated_by_gui': False,
})
for k,v in grid.items():
	if isinstance(v, int):
		grid[k] = (v,v,v)

accordion = {
    'show_border':     _NOISY,
    'border_color':    (11,11,11),
    'fill_header':     True,
    'headerColor':     (33,33,33),# w (136,201,134)
    'highlightColor':  (110,192,255),
    'borderColor':     (58,58,58),# w (136,201,134)
    'textColor':       (200,200,200),# w (93,174,90)
    'textColor_disabled': (150, 150, 150),
}

miscColors = {'splitterHandle': (180,180,180)}

task_status = dict(
    wtg  = (180,180,180),
    #ip   = (194,235,197),#beta2
    #ip   = (143,246,132),# strong
    ip   = (180,237,174),
    #hld  = (231,226,181),beta2
    #hld  = (255,247,125),
    hld  = (253,247,145),
    fin  = (185,209,243),
    show_text_color = True,
    show_wtg  = True,
    show_ip   = True,
    show_hld  = True,
    show_fin  = True,
    show_separate_ip_hld = True,
    show_apr_as_fin = True,
    show_status_icons = True
)

_qubeColorsConfig = _odict()
_qubeColorsConfig['running']    = {'rgb': (216, 255, 216),  'text': 'dark'}
_qubeColorsConfig['locked']     = {'rgb': (255, 255, 100),  'text': 'dark'}
_qubeColorsConfig['idle']       = {'rgb': (255, 255, 255),  'text': 'dark'}
_qubeColorsConfig['down']       = {'rgb': (130, 130, 130),  'text': 'dark'}
_qubeColorsConfig['none']       = {'rgb':(148, 129, 123),   'text': 'dark'}
_qubeColorsConfig['complete']   = {'rgb':(216, 229, 254),   'text': 'dark'}
_qubeColorsConfig['textSelectedRow'] = {'rgb':(0, 5, 232),   'text': 'dark'}