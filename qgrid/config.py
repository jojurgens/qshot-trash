_dark, _light = 54,42
_dark, _light, _grid = 65,57, 45
_niceGreen = (61,81,53)
_rowSelectBlue = (55,69,104)
_whatever = (67, 107, 150)
_niceGreenSaturated = (61,81,53)

import qshot.qt.darkscheme as sc
colors = {
    'gridLines': [sc.GRID_LINES, sc.GRID_LINES],
    'gradient1': [(245,245,245), (245,245,245)],
    'gradient2': [(255,255,255), (22,88,111)],
    'text':      [sc.GRID_TEXT, sc.GRID_TEXT],
    'hoverCells': [((_dark+2),(_dark+2),(_dark+2)), (62,76,52)],
    'rowSelected': [(199,217,255), _niceGreenSaturated],
    'rowDark':  [sc.GRID_ROW_DARK,  sc.GRID_ROW_DARK],
    'rowLight': [sc.GRID_ROW_LIGHT, sc.GRID_ROW_LIGHT],
    'rowHover': [sc.GRID_ROW_HOVER, sc.GRID_ROW_HOVER]
}
import qshot.config
if qshot.config.SCHEME == 'white':
	_dark, _light = 250,242
	_rowSelectBlue = (155,169,204)
	_dark, _light, _grid = 200,200,200

	colors = {
		'gridLines': [(1,1,1), (_grid,_grid,_grid)],
		'gradient1': [(1,1,1), (245,245,245)],
		'gradient2': [(1,1,1), (22,88,111)],
		'text':      [(1,1,1), (12,12,12)],
		'hoverCells': [((_dark+2),(_dark+2),(_dark+2)), (255,1,1)],
		'rowSelected': [(1,1,1), (205,212,233)],
		'rowDark':  [(1,1,1), (240,240,240)],
		'rowLight': [(1,1,1), (250,250,250)],
		'rowHover': [(1,1,1), (215,231,195)]
	}
fancy_tooltip = False
fancy_tooltip2 = False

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

##delegateLines = {
##	showHorizontalLines  = QGRID_CONFIG2.delegate_defaults['showHorizontalLines'],
##	             showVerticalLines    = QGRID_CONFIG2.delegate_defaults['showVerticalLines'],
##	             showGridLines        = QGRID_CONFIG2.delegate_defaults['showGridLines'],
##	             showColumnBorders    = True,
##	             showTree             = True,
##	             showBottomBorder     = True,