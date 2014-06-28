from qshot.configg.colors.dark import *

a,b = 240,200

look['colors'].update({
        'base': (174,178,195),
        'text': (20,20,20),

    'grid': {
        'gridLines':    (21,21,21),
        'verticalLines': True,
        'horizontalLines': True,
        'rowDark':      (87,145,145),
        'rowLight':     (95,159,159),
        'rowSelected':  (156,139,191),
        'rowHover':     (36,50,87),
        'hoverCells':   (62,76,52)
    },

    'view_background': (95,159,159), # QTreeView, part with no rows
    'accordion':{
            'show_border': NOISY,
            'border_color': 11, # w:200
            'highlightColor':  (22,192,192),
            'fill_header': True,
            'headerColor': 50, # w (136,201,134)
            'borderColor': 58, # w (136,201,134)
            'textColor': 12, # w (93,174,90)
            'textColor_disabled': 150
        }
    })

look['colors']['accordion']['show_border'] = True
look['colors']['accordion']['headerColor'] = (193,192,144)
look['colors']['accordion']['textColor'] = (1,1,1)
look['stylesheets']['header_menu'] = \
        look['stylesheets']['header_menu'].replace('rgb(55,55,55)', 'rgb(95,159,159)')
look['stylesheets']['header_subBar'] = 'background-color: rgb(143,143,143);border: 1pix solid'


look['stylesheets']['header'] = '''
                    background-color: rgba(193,192,144);
                    border-bottom-color: rgb(0, 0, 0);'''

look['stylesheets']['subheader_buttons'] = '''
                QPushButton{color: rgb(11,11,11);
                            background-color: transparent;
                            border-color: transparent;}
                QPushButton:hover{color:orange}
                QPushButton:checked{color: rgb(240,240,240);
                                    font-weight: bold}'''

import qshot.qt.QtGui as QtGui
QtGui.QApplication.setStyle('Plastique')