import qshot as _qshot

_BASE = 55
_WINDOW = 65

if _qshot.EXECUTABLE=='rv':
	_BASE = 45
	_WINDOW = 50

# used by grid, not by gui
_COLORS = {
    'base': _BASE,
    'window': _WINDOW,
    'text': 220
}

# used by grid, not by gui:
_COLORS = {
    'base': _BASE,
    'window': _WINDOW,
    'text': 220
}

_blueHighlight = {0: '#394a68', # default
                  1: (68,121,186),
                  2: (76,128,191),
                  3: '#39669d', # rgb(57,102,157)
                  4: '#394a68', # (52,74,104) # steven's color
                  5: '#395984', # middle between 3 and 4
                  6: '#376196'} # middle between 3 and 4

grid = _qshot.sdict(**{
    # colors must be tuples or string - if it's just a single int, Qt named colors will be used
    'gridLines':   _WINDOW-20,
    'rowLight':    _WINDOW-10,
    'rowDark':     _WINDOW-15,

    'text':        _COLORS['text'],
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