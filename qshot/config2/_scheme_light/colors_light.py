from qshot import odict as _odict

_NOISY = False
_BASE = 255
_WINDOW = 255

_BASE   = 255     # list background, tab stripe, button borders
_WINDOW = 255   # general background color
_TEXT   = 22
_BUTTON = 1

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


_blueHighlight = {0: '#394a68', # default
                  1: (68,121,186),
                  2: (76,128,191),
                  3: '#39669d', # rgb(57,102,157)
                  4: '#394a68', # (52,74,104) # steven's color
                  5: '#395984', # middle between 3 and 4
                  6: '#376196'} # middle between 3 and 4

grid = {
    # colors must be tuples or string - if it's just a single int, Qt named colors will be used
    'gridLines':   COLORS3['window_value']-18,
    'rowLight':    COLORS3['window_value']-5,
    'rowDark':     COLORS3['window_value']-10,
    # shotgun colors:
    #'gridLines':   (204, 206, 210),
    #'rowLight':    (232, 234, 237),
    #'rowDark':     (230, 232, 235),

    'text':        COLORS3['text_value'],
    'rowSelected': _blueHighlight[0],
    'rowHover':    (36,50,87),
    'hoverCells':  (62,76,52),

    'groupRowBackground': 240,#(_BASE,_BASE,_BASE),#230
    'groupRowBorder': _BASE,
    'groupRowLine': 180,

    'note:rowLight': (255,251,209),
    'note:rowDark':  (218,234,254),

    'light:rowHover': (255,251,209),
    'light:rowSelected': (218,234,254),

    # `colors_updated_by_gui` will be set by the interactive color editor
    # gui when it's used, to force updating the delegates' cached colors
    'colors_updated_by_gui': False,
}

# colors must be tuples or string - if it's just a single int, Qt named colors will be used
for k,v in grid.items():
	if isinstance(v, int):
		grid[k] = (v,v,v)


accordion = {
    'show_border':     _NOISY,
    'border_color':    (11,11,11),
    'fill_header':     True,
    'headerColor':     (95,150,223),#(136,201,134),
    'highlightColor':  (255,255,255),
    'borderColor':     (136,201,134),
    'textColor':       (230,230,230),
    'textColor_disabled': (150, 150, 150),
}
{
                'headerColor': (125,125,125),#(95,150,223),
                'textColor': (240,240,240),
                'highlightColor': (255,245,130), # (68, 121, 186))
                'textColor_disabled': 150,
                'collapseIcon': (111,111,111)
            }


miscColors = {'splitterHandle': (220,220,220)}

task_status = dict(
    wtg  = (30,30,30),
    ip   = (25, 103, 33),
    hld  = (188, 150, 41),
    fin  = (30, 83, 132),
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

# much darker, muted
"""
_stepColorsConfig['editorial'] = {'rgb': (65, 63, 84),  'text': 'dark'}
_stepColorsConfig['layout']    = {'rgb': (60, 59, 71),  'text': 'dark'}
_stepColorsConfig['block']     = {'rgb':(59, 59, 81),   'text': 'dark'}
_stepColorsConfig['anim']      = {'rgb':(58, 62, 81),  'text': 'dark'}

_stepColorsConfig['cache_anim']= {'rgb': (61, 59, 59),  'text': 'light'}
_stepColorsConfig['water']     = {'rgb': (57, 56, 58), 'text': 'dark'}

_stepColorsConfig['vfx']       = {'rgb': (72, 63, 72), 'text': 'dark'}
_stepColorsConfig['light']     = {'rgb': (71, 68, 56), 'text': 'dark'}
_stepColorsConfig['render']    = {'rgb': (73, 62, 56), 'text': 'light'}
_stepColorsConfig['comp']      = {'rgb': (68, 54, 53),'text': 'dark'}
"""
# slightly more saturated
_stepColorsConfig['editorial']       = {'rgb': (255, 0, 0)}
_stepColorsConfig['layout']       = {'rgb': (194, 184, 222)}
_stepColorsConfig['block']       = {'rgb': (208, 215, 255)}
_stepColorsConfig['anim']       = {'rgb': (170, 223, 255)}
_stepColorsConfig['cache_anim']       = {'rgb': (175, 216, 208)}
_stepColorsConfig['water']       = {'rgb': (201, 230, 188)}
_stepColorsConfig['vfx']       = {'rgb': (135, 228, 213)}
_stepColorsConfig['light']       = {'rgb': (255, 215, 229)}
_stepColorsConfig['render']       = {'rgb': (255, 219, 193)}
_stepColorsConfig['comp']       = {'rgb': (255, 244, 176)}
_stepColorsConfig['default']       = {'rgb': (170, 223, 255)}

_stepColorsConfig['default']   = _stepColorsConfig['editorial']


_qubeColorsConfig = _odict()
_qubeColorsConfig['running']    = {'rgb': (216, 255, 216),  'text': 'dark'}
_qubeColorsConfig['locked']     = {'rgb': (255, 255, 100),  'text': 'dark'}
_qubeColorsConfig['idle']       = {'rgb': (255, 255, 255),  'text': 'dark'}
_qubeColorsConfig['down']       = {'rgb': (130, 130, 130),  'text': 'dark'}
_qubeColorsConfig['none']       = {'rgb':(148, 129, 123),   'text': 'dark'}
_qubeColorsConfig['complete']   = {'rgb':(216, 229, 254),   'text': 'dark'}
_qubeColorsConfig['textSelectedRow'] = {'rgb':(0, 5, 232),   'text': 'dark'}