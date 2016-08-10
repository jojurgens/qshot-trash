from qshot.configg.colors.dark import *


# rv
look['colors'].update({
    'window': 57,
    'base': 50,
    'viewBackground': 53,# QTreeView, part with no rows
})
##look['colors'].update({
##    'window': 50,
##    'base': 45,
##    'viewBackground': 53,# QTreeView, part with no rows
##})

look['colors']['grid'].update({
            'gridLines':   (40,40,40), # 55
	        'rowDark':     (57,57,57), # 65
	        'rowLight':    (50,50,50), # 57
	        'rowSelected': '#394a68',
	        #'rowSelectedBlue': (1,255,255),
	        #'rowHover':    (36,50,87),
	        #'hoverCells':  (62,76,52)
	    })

look['colors']['accordion'].update({
            'headerColor':     (40,40,40),# w (136,201,134)
            #'borderColor':     (58,58,58),# w (136,201,134)
            #'textColor':       (200,200,200),# w (93,174,90)
            #'highlightColor':  (110,192,255),
            #'textColor_disabled': (150, 150, 150),
        })