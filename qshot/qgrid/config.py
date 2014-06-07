_dark, _light = 54,42
_dark, _light, _grid = 65,57, 45
_niceGreen = (61,81,53)
_rowSelectBlue = (55,69,104)
_whatever = (67, 107, 150)
_niceGreenSaturated = (61,81,53)

import qshot.qt.darkscheme as sc
import qshot.config2
clr = qshot.config2.look['colors']['grid']

colors = {
    'gridLines':   [clr['gridLines'], clr['gridLines']],
    'gradient1':   [(245,245,245), (245,245,245)],
    'gradient2':   [(255,255,255), (22,88,111)],
    'text':        [sc.COLORS['text'], sc.COLORS['text']],
    'hoverCells':  [clr['hoverCells'], clr['hoverCells']],
    'rowSelected': [clr['rowSelected'], clr['rowSelected']],
    'rowDark':     [clr['rowDark'],  clr['rowDark']],
    'rowLight':    [clr['rowDark'], clr['rowLight']],
    'rowHover':    [clr['rowDark'], clr['rowHover']]
}
##if qshot.config2.SCHEME == 'white':
##	_dark, _light = 250,242
##	_rowSelectBlue = (155,169,204)
##	_dark, _light, _grid = 200,200,200
##
##	colors = {
##		'gridLines': [(221,221,221), (_grid,_grid,_grid)],
##		'gradient1': [(1,1,1), (245,245,245)],
##		'gradient2': [(1,1,1), (22,88,111)],
##		'text':      [(1,1,1), (12,12,12)],
##		'hoverCells': [((_dark+2),(_dark+2),(_dark+2)), (255,1,1)],
##		'rowSelected': [(200,212,233), (205,212,233)],
##		'rowDark':  [(244,244,244), (244,244,244)],
##		'rowLight': [(250,250,250), (250,250,250)],
##		'rowHover': [(122,221,111), (122,122,222)]
##	}
##fancy_tooltip = False
##fancy_tooltip2 = False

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