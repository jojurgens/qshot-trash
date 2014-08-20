# http://web.njit.edu/~kevin/rgb.txt.html

from qshot.lib.dicts import sdict
RED, GREEN, BLUE = (255,1,1), (1,255,1), (1,1,255)
LIGHT_SLATE_GREY = (119, 136, 153)
SLATE_GRAY_BLUISH = (159,182,205)
TRUE_IRIS_BLUE = (3,180,204)

NOISY = False
DARK_WINDOW = False
a,b, c = 220, 180, 240
##a,b, c = 70, 60, 55

fancy_tooltip = False
fancy_tooltip2 = False

_no_chrome_combo = False

look = sdict(**{
    'documentMode': not NOISY,
    'stylesheets': {
        'header': '''
            background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                                              stop:0 rgba({a}, {a}, {a}, 255),
                                              stop:1 rgba({b}, {b}, {b}, 255));
                                              border-bottom-color: rgb(0, 0, 0);'''.format(a=a,b=b),

        'header_subBar': 'background-color: rgb(43,43,43);', # 185

        'header_buttons': '''
                QPushButton{color: rgb(66,66,66);
                            background-color: transparent;
                            border-color: transparent;}
                QPushButton:hover{color: orange}
                QPushButton:checked{color: rgb(255,255,255);
                                    font-weight: bold}''',

        'subheader_buttons': '''
                QPushButton{color: rgb(180,180,180);
                            background-color: transparent;
                            border-color: transparent;}
                QPushButton:hover{color:orange}
                QPushButton:checked{color: rgb(230,230,230);
                                    font-weight: bold}''',

##        #'header':'background-color: rgb(62,62,62);',
##        'header_subBar':'background-color: rgb(40,40,40);',
##        'header_buttons':'''
##                QPushButton{color: rgb(166,166,166);
##                            background-color: transparent;
##                            border-color: transparent;}
##                QPushButton:hover{color: orange}
##                QPushButton:checked{color: rgb(255,255,255);
##                                    font-weight: bold}''',
##        'subheader_buttons':'',

        'header_menu': """
                QMenu {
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
        'tooltip': 'QToolTip { color: black; background-color: rgb(245,234,178); border: 1px solid white; }',

        'tooltipXX': """
                QToolTip {
                    background-color: rgb(245,234,178);
                    color: black;
                    white-space: pre;
                    border: 1px solid rgb(20,20,20) ;
                    }""",

        'buttonMenu_noIndicator': """
                QPushButton::menu-indicator {
                    image: url(:ice.png);
                    subcontrol-origin: padding;
                    subcontrol-position: right bottom;
                    left: 6px;
                }""",

        'viewButtons': """
                QPushButton {
                    border: 1px solid rgb(50,50,50);
                    %s
                    min-width: 30px;
                    min-height: 18px;
                    background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                           stop: 0 rgb(70,70,70), stop: 1 rgb(60,60,60));
                }
                QPushButton::menu-indicator {
                    image: url(:ice.png);
                    subcontrol-origin: padding;
                    subcontrol-position: right bottom;
                    left: 6px;
                }
                QPushButton:checked {
                    background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                                      stop: 0 rgb(63,63,63), stop: 1 rgb(51,51,51));
                }""",

        'noChromeCombo': ['', """
                QComboBox {
                   background-color: transparent;

                }
                QComboBox::hover {
                    background: rgb(68,68,68);
                 }

                QAbstractItemView {
                     border: 1px solid rgb(28,28,28);
                 }"""][_no_chrome_combo]
    },
    'colors': {
        'fuckShot': '',#'background-color:rgb(38,38,38)',
        'pissShot': '',#'background-color:rgb(48,48,48)',
        'EntityTabWidget': '',# 'background-color:rgb(62,62,62)',
        'MainWindow': '',#'background-color:rgb(38,38,38)',

        'base': 68,
        'text': (220,220,220),
        'text_grid': (220,220,220),
        'view_background': 60, # QTreeView, part with no rows

        'grid': {
            'gridLines':   (51,51,51),
	        'rowDark':     (65,65,65),
	        'rowLight':    (57,57,57),
	        'rowSelected': (61,81,53),
	        'rowSelectedBlue': (57, 102, 157),
	        'rowHover':    (36,50,87),
	        'hoverCells':  (62,76,52)
	    },

        'accordion':{
            'show_border': NOISY,
            'border_color': 11, # w:200

            'fill_header':    True,
            'headerColor':     50, # w (136,201,134)
            'borderColor':     58, # w (136,201,134)
            'textColor':       200, # w (93,174,90)
            'highlightColor':  (110,192,255),
            'textColor_disabled': 150
        }
    }
})
look['colors']['grid']['text'] = look['colors']['text']


PRETTY_BLUE = 4
if PRETTY_BLUE==1:
	look['colors']['grid']['rowSelected'] = (68, 121, 186)
elif PRETTY_BLUE==2:
	look['colors']['grid']['rowSelected'] = (76, 128, 191)
elif PRETTY_BLUE==3:
	look['colors']['grid']['rowSelected'] = (57, 102, 157)
elif PRETTY_BLUE==4:
	look['colors']['grid']['rowSelected'] = (52,74,104) # steven's color


def _copy_look_dict():
	lookcopy = look.copy()
	lookcopy['colors'] = look['colors'].copy()
	lookcopy['colors']['grid'] = look['colors']['grid'].copy()
	lookcopy['colors']['accordion'] = look['colors']['accordion'].copy()
	return lookcopy


_very_dark = False
_look_darker = _copy_look_dict()

_look_darker['colors'].update({
        'base': [66, 60][_very_dark],
        'view_background': [60, 56][_very_dark]
    })
_look_darker['colors']['grid']['rowDark'] = [(64,64,64), (63,63,63)][_very_dark]
_look_darker['colors']['grid']['rowLight'] = [(58,58,58), (57,57,57)][_very_dark]
_look_darker['colors']['text_grid'] = (220,220,220)



def ding_dong_diddle(data):
	for k, v in data.items():
		if isinstance(v, bool):
			continue
		elif isinstance(v, int):
			data[k] = (v,v,v)
		elif isinstance(v, dict):
			data[k] = ding_dong_diddle(v)
	return data

CHECKBOX = ("""
		QCheckBox {
		    spacing: 5px;
	        margin-right: 3px;
	        margin-bottom: 4px;
	        text-ali
		}
	    /*QLabel { qproperty-alignment: AlignBottom; }*/

		QCheckBox::indicator {
		    width: 13px;
		    height: 13px;
		}
		QCheckBox::indicator:unchecked {
		    image: url(:/icons/checkBox/unchecked.png);
		}
		QCheckBox::indicator:unchecked:hover {
		    image: url(:/icons/checkBox/unchecked_hover.png);
		}
		QCheckBox::indicator:unchecked:pressed {
		    image: url(:/icons/checkBox/unchecked_hover.png);
		}
		QCheckBox::indicator:checked {
		    image: url(:/icons/checkBox/checked.png);
		}
		QCheckBox::indicator:checked:hover {
		    image: url(:/icons/checkBox/checked_hover.png);
		}
		QCheckBox::indicator:checked:pressed {
		    image: url(:/icons/checkBox/checked_hover.png);
		}
		QCheckBox::indicator:indeterminate:hover {
		    image: url(:/icons/checkBox/checked-checkbox-16.png);
		}
		QCheckBox::indicator:indeterminate:pressed {
		    image: url(:/icons/checkBox/checked-checkbox-16.png);
		}
	""")


colors = {
	    'tab_1': '64',
	    'tab_2': '63',
	    'tab_3': '62',
	    'tab_4': '62',

	    'sel_1': '85',
	    'sel_2': '85',
	    'sel_3': '70',
	    'sel_4': '70'
	}

##				                         stop: 0.4 rgb(T2,T2,T2),
##				                         stop: 0.5 rgb(T3,T3,T3),
##
##				                         stop: 0.4 rgb(S2,S2,S2),
##				                         stop: 0.5 rgb(S3,S3,S3),
##TABWIDGET_STYLESHIT = """
##        QTabWidget::pane { /* The tab widget frame */
##             border-top: 1px solid rgb(35,35,35);
##             margin: 0px,0px,0px,10px;
##             border: 0px;
##             border-top: 1px solid rgb(55,55,55);
##         }
##         /*
##         QTabWidget::tab-bar {
##             left: 5px; / * move to the right by 5px * /
##         }
##         */
##
##         /* Style the tab using the tab sub-control. Note that
##             it reads QTabBar _not_ QTabWidget */
##
##         QTabBar::tab {
##             background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
##                                         stop: 0 rgb(T1,T1,T1),
##                                         stop: 1.0 rgb(T4,T4,T4));
##             border: 1px solid rgb(50,50,50);
##             border-bottom: 0px;
##             /*border-bottom-color: pink; */
##             border-top-left-radius: 4px;
##             border-top-right-radius: 4px;
##             min-width: 8ex;
##
##             padding: 2px;
##             padding-left: 5px;
##             padding-right: 5px;
##         }
##
##         QTabBar::tab:selected, QTabBar::tab:hover {
##             background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
##                                         stop: 0 rgb(S1,S1,S1),
##                                         stop: 1.0 rgb(S4,S4,S4));
##         }
##         /*
##         QTabBar::tab:selected {
##             border-color: #9B9B9B;
##             border-bottom-color: yellow; * same as pane color *
##         }
##         */
##
##         QTabBar::tab:!selected {
##             margin-top: 3px; /* make non-selected tabs look smaller */
##         }
##
##         /* make use of negative margins for overlapping tabs */
##         QTabBar::tab:selected {
##             /* expand/overlap to the left and right by 4px */
##             margin-left: 0px;
##             margin-right: 0px;
##         }
##
##         QTabBar::tab:first:selected {
##             margin-left: 0; /* the first selected tab has nothing to overlap with on the left */
##         }
##
##         QTabBar::tab:last:selected {
##             margin-right: 0; /* the last selected tab has nothing to overlap with on the right */
##         }
##
##         QTabBar::tab:only-one {
##             margin: 0; /* if there is only one tab, we don't want overlapping margins */
##         }"""
##
##TABWIDGET_STYLESHIT = TABWIDGET_STYLESHIT.replace('T1', colors['tab_1'])\
##                         .replace('T2', colors['tab_2'])\
##                         .replace('T3', colors['tab_3'])\
##                         .replace('T4', colors['tab_4'])\
##                         .replace('S1', colors['sel_1'])\
##                         .replace('S2', colors['sel_2'])\
##                         .replace('S3', colors['sel_3'])\
##                         .replace('S4', colors['sel_4'])
TABWIDGET_STYLESHIT = """
        QTabWidget::pane { /* The tab widget frame */
             border-top: 1px solid rgb(35,35,35);
             margin: 0px,0px,0px,10px;
             border: 3px;
             border-top: 1px solid rgb(55,55,55);
         }
         QTabBar::tab {
             background: transparent;
             border: transparent;
             /*border-left: 1px solid rgb(55,55,55);*/
             border-bottom: 2px solid transparent;
             border-top-left-radius: 4px;
             border-top-right-radius: 4px;
             min-width: 8ex;
             font-size: 11px;
             margin-top:10px;
             padding-left: 10px;
             padding-right: 10px;
             padding-top: 4px;
             padding-bottom: 2px;
         }
         QTabBar::tab:first {
             border-left: 1px solid transparent;
             padding-left: 5px;}
         QTabBar::tab:hover {
             color: orange;
             font-color: yellow;
             background: rgb(71,71,71);
             border-bottom: 2px solid lightGrey;
        }
         QTabBar::tab:!selected {color:rgb(222,222,222);}
         QTabBar::tab:selected {
             font-weight: bold;
             background: rgb(79,79,79);
             color: white;
             border: 1px solid rgb(55,55,55);
             border-bottom: 1px solid grey;
         }"""
##TABWIDGET_STYLESHIT = """
##        QTabWidget::pane { /* The tab widget frame */
##             border-top: 1px solid rgb(35,35,35);
##             margin: 0px,0px,0px,10px;
##             border: 3px;
##             border-top: 1px solid rgb(55,55,55);
##         }
##         QTabBar::tab {
##             background: transparent;
##             border: transparent;
##             border-bottom: 2px solid transparent;
##             border-top-left-radius: 4px;
##             border-top-right-radius: 4px;
##             min-width: 8ex;
##             font-size: 11px;
##             margin-top:10px;
##             padding-left: 10px;
##             padding-right: 10px;
##             padding-top: 4px;
##             padding-bottom: 2px;
##         }
##         QTabBar::tab:first {
##             border-left: 1px solid transparent;
##             padding-left: 5px;}
##         QTabBar::tab:hover {
##             color: orange;
##             font-color: yellow;
##             background: rgb(75,75,75);
##             border-bottom: 2px solid transparent;
##        }
##         QTabBar::tab:!selected {color:rgb(222,222,222);}
##         QTabBar::tab:selected {
##             font-weight: bold;
##             background: rgb(64,64,64);
##             background: rgb(72,72,72);
##             color: white;
##             border: 1px solid rgb(58,58,58);
##             border-bottom: 1px solid rgb(68,68,68);
##             border-bottom: 2px solid rgb(95,95,95);
##         }"""


### documentMode TRue
##TABWIDGET_STYLESHIT = """
##        QTabWidget::pane { /* The tab widget frame */
##             border-top: 1px solid rgb(35,35,35);
##             margin: 0px,0px,0px,10px;
##             border: 3px;
##             border-top: 1px solid rgb(55,55,55);
##         }
##         QTabBar::tab {
##             background: transparent;
##             border: transparent;
##             border-bottom: 1px solid rgb(55,55,55);
##             border-top-left-radius: 4px;
##             border-top-right-radius: 4px;
##             min-width: 8ex;
##             font-size: 11px;
##             margin-top:10px;
##             padding-left: 10px;
##             padding-right: 10px;
##             padding-top: 4px;
##             padding-bottom: 2px;
##         }
##         QTabBar::tab:first {
##             border-left: 1px solid transparent;
##             padding-left: 5px;}
##         QTabBar::tab:hover {
##             color: orange;
##             font-color: yellow;
##             background: rgb(72,72,72);
##        }
##         QTabBar::tab:!selected {color:rgb(222,222,222);}
##         QTabBar::tab:selected {
##             font-weight: bold;
##             color: orange;
##             border: 1px solid rgb(58,58,58);
##             border-bottom: 1px solid rgb(68,68,68);
##             border-bottom: 1px solid rgb(99,99,99);
##             border-bottom: 1px solid transparent;
##         }"""

TABWIDGET_STYLESHIT = """
        QTabWidget#EntityTabs-tabBar::pane { /* The tab widget frame */
             border-top: 1px solid rgb(35,35,35);
             margin: 0px,0px,0px,10px;
             border: 3px;
             background-color: pink;
             border-top: 1px solid rgb(55,55,55);
         }
         QTabBar#EntityTabs-tabBar::tab {
             background: transparent;
             border: 1px solid transparent;
             border-bottom: 1px solid rgb(55,55,55);
             border-top-left-radius: 5px;
             border-top-right-radius: 5px;
             min-width: 8ex;
             font-size: 11px;
             color: rgb(200,200,200);

             padding: 2px;
             padding-left: 10px;
             padding-right: 10px;
             padding-top: 3px;
             margin-top:10px;
         }
         QTabBar#EntityTabs-tabBar::tab:hover {
             background: rgb(74,74,74);
             /*border-top-left-radius: 0px;
             border-top-right-radius: 0px;*/

             border-top: 1px solid rgb(55,55,55);
             border-left: 1px solid rgb(55,55,55);
             border-right: 1px solid rgb(55,55,55);

             /*border-bottom: 1px solid grey;*/
        }
         QTabBar#EntityTabs-tabBar::tab:!selected {
             color:rgb(222,222,222);
         }
         QTabBar#EntityTabs-tabBar::tab:selected {

             font-weight: bold;
             background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                         stop: 0 rgb(80,80,80),
                                         stop: 1.0 rgb(72,72,72));
             color: white;
             border: 1px solid rgb(55,55,55);
             border-bottom: transparent;
             /*
             font-weight: bold;
             background: rgb(79,79,79);
             background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                         stop: 0 rgb(79,79,79),
                                         stop: 1.0 rgb(69,69,69));
             color: white;
             border: 1px solid rgb(55,55,55);
             border-bottom: 1px solid grey;
            */
         }"""

TABWIDGET_STYLESHIT2 = """
        QTabWidget::pane { /* The tab widget frame */
             border-top: 1px solid rgb(35,35,35);
             margin: 0px,0px,0px,10px;
             border: 3px;
             border-top: 1px solid rgb(55,55,55);
         }
         QTabBar::tab {
             background: transparent;
             border: transparent;
             /*border-left: 1px solid rgb(55,55,55);*/
             border-bottom: 1px solid rgb(55,55,55);
             border-top-left-radius: 4px;
             border-top-right-radius: 4px;
             min-width: 8ex;
             font-size: 11px;
             /*margin-top:10px;*/
             margin-botton:1px;
             padding-left: 10px;
             padding-right: 10px;
             padding-top: 4px;
             padding-bottom: 1px;
         }
         QTabBar::tab:first {
             border-left: 1px solid transparent;
             padding-left: 5px;}
         QTabBar::tab:hover {
             background: rgb(79,79,79);
             border-bottom: 1px solid orange;
        }
         QTabBar::tab:!selected {color:rgb(222,222,222);}
         QTabBar::tab:selected {
             font-weight: bold;
             background: rgb(64,64,64);
             color: orange;
             border: 1px solid rgb(58,58,58);
             border-bottom: 1px solid rgb(68,68,68);
             border-bottom: 1px solid grey;
         }"""

TABWIDGET_STYLESHIT2 = ''

HORIZONTAL_TABS = """
        QTabWidget::pane {
             border-left: 1px solid rgb(35,35,35);
             margin: 0px,0px,0px,10px;
             border: 0px;
             border-left: 1px solid rgb(1,55,155);
         }
         QTabBar::tab {
             background: rgb(1,T4,222);
             border: 1px solid rgb(50,50,50);
             border-bottom: 0px;
             border-top-right-radius: 4px;
             border-bottom-right-radius: 4px;
             min-width: 8ex;

             padding: 2px;
             padding-top: 5px;
             padding-bottom: 5px;
         }

         QTabBar::tab:selected, QTabBar::tab:hover {
             background: rgb(65,1,S4);
         }"""

HORIZONTAL_TABS = HORIZONTAL_TABS.replace('T1', colors['tab_1'])\
    .replace('T2', colors['tab_2'])\
    .replace('T3', colors['tab_3'])\
    .replace('T4', colors['tab_4'])\
    .replace('S1', colors['sel_1'])\
    .replace('S2', colors['sel_2'])\
    .replace('S3', colors['sel_3'])\
    .replace('S4', colors['sel_4'])



def default_stylesheet():
	return ''
	# note that this is defined in a function, not in main namespace, because we
	# dont; want to import qt just yet
	import qshot.ui.icons_gui.gui_qrc
	return CHECKBOX #+ TABWIDGET