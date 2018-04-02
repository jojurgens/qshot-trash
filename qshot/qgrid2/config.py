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