import qshot as _qshot
from qshot import odict as _odict
_NOISY = False

if _qshot.SCHEME == '2x':
	# colors
	_BASE = 55     # list background, tab stripe, button borders
	_WINDOW = 65   # general background color
	_TEXT = 220
	_BUTTON = 80

	if EXECUTABLE=='rv':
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
	_BASE   = 45     # list background, tab stripe, button borders
	_WINDOW = 51   # general background color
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
    'gridLines':   COLORS3['window_value']-10,
    'rowLight':    COLORS3['window_value']-4,
    'rowDark':     COLORS3['window_value']-7,

    'text':        COLORS3['text_value'],
    'rowSelected': _blueHighlight[0],
    'rowHover':    (36,50,87),
    'hoverCells':  (62,76,52),

    'groupRowBackground': (33,33,33),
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


_stepColorsConfig = _odict()
#_stepColorsConfig['editorial'] = {'rgb': (50, 60, 97),  'text': 'dark'}
#_stepColorsConfig['layout']    = {'rgb': (39, 56, 80),  'text': 'dark'}
#_stepColorsConfig['block']     = {'rgb':(66, 74, 93),   'text': 'dark'}
#_stepColorsConfig['anim']      = {'rgb':(61, 89, 170),  'text': 'dark'}
##	_stepColorsConfig['editorial'] = {'rgb': (65, 63, 84),  'text': 'dark'}
##	_stepColorsConfig['layout']    = {'rgb': (87, 78, 142),  'text': 'dark'}
##	_stepColorsConfig['block']     = {'rgb':(64, 71, 175),   'text': 'dark'}
##	_stepColorsConfig['anim']      = {'rgb':(55, 99, 156),  'text': 'dark'}
##
##	_stepColorsConfig['cache_anim']= {'rgb': (92, 89, 100),  'text': 'light'}
##	_stepColorsConfig['water']     = {'rgb': (104, 98, 100), 'text': 'dark'}
##
##	_stepColorsConfig['light']     = {'rgb': (110, 87, 84), 'text': 'dark'}
##	_stepColorsConfig['render']    = {'rgb': (100, 85, 58), 'text': 'light'}
##	_stepColorsConfig['comp']      = {'rgb': (113, 108, 76),'text': 'dark'}
##	_stepColorsConfig['vfx']       = {'rgb': (100, 79, 57), 'text': 'dark'}

_stepStyle = 'muted'
if _stepStyle=='muted':
	_stepColorsConfig['animatic']  = {'rgb': (52, 60, 60),  'text': 'dark'}
	_stepColorsConfig['editorial'] = {'rgb': (55, 60, 66),  'text': 'dark'}
	_stepColorsConfig['layout']    = {'rgb': (65, 61, 86),  'text': 'dark'}
	_stepColorsConfig['block']     = {'rgb':(73, 73, 100),   'text': 'dark'}
	_stepColorsConfig['anim']      = {'rgb':(68, 85, 110),  'text': 'dark'}
	_stepColorsConfig['shoot']     = _stepColorsConfig['anim'].copy()

	_stepColorsConfig['cache_anim']= {'rgb': (93, 79, 99),  'text': 'light'}
	_stepColorsConfig['water']     = {'rgb': (92, 89, 104), 'text': 'dark'}

	_stepColorsConfig['vfx']       = {'rgb': (63, 96, 92), 'text': 'dark'}
	_stepColorsConfig['light']     = {'rgb': (72, 104, 77), 'text': 'dark'}
	_stepColorsConfig['cleanup']    = {'rgb': (107, 108, 75), 'text': 'light'}
	_stepColorsConfig['render']    = {'rgb': (107, 108, 75), 'text': 'light'}
	_stepColorsConfig['comp']      = {'rgb': (114, 89, 72),'text': 'dark'}
else: # darkSaturated
	# slightly more saturated
	_stepColorsConfig['editorial'] = {'rgb': (61, 60, 76),  'text': 'dark'}
	_stepColorsConfig['layout']    = {'rgb': (87, 78, 141), 'text': 'dark'}
	_stepColorsConfig['block']     = {'rgb':(54, 99, 156),  'text': 'dark'}
	_stepColorsConfig['anim']      = {'rgb':(64, 71, 175),  'text': 'dark'}

	_stepColorsConfig['cache_anim']= {'rgb': (92, 106, 81), 'text': 'light'}
	_stepColorsConfig['water']     = {'rgb': (92, 106, 81),  'text': 'dark'}

	_stepColorsConfig['vfx']       = {'rgb': (79, 104, 84), 'text': 'dark'}
	_stepColorsConfig['light']     = {'rgb': (108, 72, 92), 'text': 'dark'}
	_stepColorsConfig['render']    = {'rgb': (111, 71, 72), 'text': 'light'}
	_stepColorsConfig['comp']      = {'rgb': (108, 86, 66),'text': 'dark'}

_stepColorsConfig['default']   = _stepColorsConfig['anim']