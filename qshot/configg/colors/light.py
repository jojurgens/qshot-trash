from qshot.configg.colors.dark import *
import qshot.configg.colors.dark as dark

a,b = 245,240
TEXT = 22
look['stylesheets'].update({
            'header': '''
            background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                                              stop:0 rgba({a}, {a}, {a}, 255),
                                              stop:1 rgba({b}, {b}, {b}, 255));

            border-bottom-color: rgb(0, 0, 0);'''.format(a=a,b=b),

            'header_subBar': 'background-color: rgb(43,87,154);', # office

            'header_buttons': '''
                QPushButton{color: rgb(66,66,66);
                            background-color: transparent;
                            border-color: transparent;}
                QPushButton:hover{color: orange}
                QPushButton:checked{color: rgb(255,255,255);
                                    font-weight: bold}''',


            'subheader_buttons': '''
                QPushButton{color: rgb(220,220,220);
                            background-color: transparent;
                            border-color: transparent;}
                QPushButton:hover{color:orange}
                QPushButton:checked{color: rgb(250,250,250);
                                    font-weight: bold}''',


            'header_menu': """
                    QMenu {
                       color: black;
                       background-color: rgb(55,55,55);
                       margin: 2px; /* some spacing around the menu */
                    }
                    QMenu::item {
                       padding: 10px 30px 10px 10px; /*trbl*/
                       font-size: 12px;
                       border-bottom: 1px solid rgb(60,60,60);
                    }
                    QMenu::item:selected {
                        color: red;
                    }""",

            'viewButtons': """
                    QPushButton {
                        border: 1px solid rgb(150,150,150);
                        %s
                        min-width: 30px;
                        min-height: 18px;
                        background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                               stop: 0 rgb(240,240,240), stop: 1 rgb(230,230,230));
                    }

                      QPushButton:checked {
                        background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                                          stop: 0 rgb(220,220,220), stop: 1 rgb(210,210,210));
                    }"""
    })

BASE = 255
ROW_DARK = 245
ROW_LIGHT = 250

look['colors'].update({

    # Base (QPalette.Window): Used mostly as the background color for text
    # entry widgets, but can also be used for other painting - such as the
    # background of combobox drop down lists and toolbar handles.
    'base': 250,
    'window': 250,

    # Button: The general button background color. This background can be
    # different from Window as some styles require a different background
    # color for buttons.
    'button': 255,

    'text': TEXT,
    'view_background': ROW_LIGHT, # QTreeView, part with no rows

    'grid': {
        'text':   (22,22,22),
        'gridLines':   (200,200,200),
        'rowDark':     (ROW_DARK,ROW_DARK,ROW_DARK),
        'rowLight':    (ROW_LIGHT,ROW_LIGHT,ROW_LIGHT),
        'rowSelected': (218,234,254),
        'rowHover':    (255,251,209),
        'hoverCells':  (255,1,1)
    }})

look['colors']['accordion'].update({
                'headerColor': (43,87,154),#(95,150,223),
                'textColor': (240,240,240),
                'highlightColor': (255,245,130), # (68, 121, 186))
                'textColor_disabled': 150,
                'collapseIcon': (111,111,111)
            })

look['colors']['taskSummary'].update({'gridBackground': (209,255,221),
                                      'textGrey': (100,100,100),
                                      'text': (100,100,100)
            })


look['stylesheets']['header_menu'] = \
        look['stylesheets']['header_menu'].replace('rgb(55,55,55)', 'rgb(210,210,210)')


##TABWIDGET_STYLESHIT = dark._TABWIDGET_STYLESHIT.replace('KAKKA','245,245,245')\
##                                               .replace('TEXT_NOT_SELECTED','50,50,50')\
##                                               .replace('TEXT_SELECTED', '1,1,250')
