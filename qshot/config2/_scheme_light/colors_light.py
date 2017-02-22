#from qshot import sdict

_BASE = 255
_WINDOW = 255


_COLORS = {
    # Base (QPalette.Window): Used mostly as the background color for text
    # entry widgets, but can also be used for other painting - such as the
    # background of combobox drop down lists and toolbar handles.
    'base': _BASE,

    'window': _WINDOW,

    # Button: The general button background color. This background can be
    # different from Window as some styles require a different background
    # color for buttons.
    'button': 210,

    'text': 22
}

grid = {
    'gridLines':   _WINDOW-18,
    'rowLight':    _WINDOW-5,
    'rowDark':     _WINDOW-10,
    # shotgun colors:
    #'gridLines':   (204, 206, 210),
    #'rowLight':    (232, 234, 237),
    #'rowDark':     (230, 232, 235),

    'text':        _COLORS['text'],
    'rowSelected': (1,1,222),
    'rowHover':    (36,50,87),
    'hoverCells':  (62,76,52),

    'groupRowBackground': _COLORS['button'],
    'groupRowBackground': _WINDOW-5,
    'groupRowLine': _WINDOW-18,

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