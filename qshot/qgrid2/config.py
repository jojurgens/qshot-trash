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


GLOBAL_GRID_OPTIONS = {
    'singleclick_edit': False,
    'show_filmstrip_overlay': False,
    'pixmap_thread': True,
    'local_cache': False,
}