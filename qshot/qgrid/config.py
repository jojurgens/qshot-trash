_dark, _light = 54,42
_dark, _light, _grid = 65,57, 45
_niceGreen = (61,81,53)
_rowSelectBlue = (55,69,104)
_whatever = (67, 107, 150)
_niceGreenSaturated = (61,81,53)

import qshot.qt.darkscheme as sc
import qshot.configg.gui as config_gui
import qshot.configg.colors.dark
clr = config_gui.look['colors']['grid']

colors = {
    'gridLines':   [clr['gridLines'], clr['gridLines']],
    'gradient1':   [(245,245,245), (245,245,245)],
    'gradient2':   [(255,255,255), (22,88,111)],
    'text':        [clr['text'], clr['text']],
    'hoverCells':  [clr['hoverCells'], clr['hoverCells']],
    'rowSelected':  clr['rowSelected'],
##    'rowDark':     [clr['rowLightRefactor'],  clr['rowDark']],
##    'rowLight':    [clr['rowDark'], clr['rowLight']],
##    'rowHover':    [clr['rowDark'], clr['rowHover']],
    #'rowHoverLight':    [clr['rowHoverLight'], clr['rowHoverLight']],
    #'rowHoverDark':    [clr['rowHoverDark'], clr['rowHoverDark']]
}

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