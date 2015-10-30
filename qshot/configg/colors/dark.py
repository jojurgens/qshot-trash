# http://web.njit.edu/~kevin/rgb.txt.html
import socket
NO_CHROME = False#socket.gethostname().lower() not in ('knut','stasjon70','stasjon50','sm05')
from qshot.lib.dicts import sdict
RED,GREEN,BLUE = (255,1,1),(1,255,1),(1,1,255)
LIGHT_SLATE_GREY = (119,136,153)
SLATE_GRAY_BLUISH = (159,182,205)
TRUE_IRIS_BLUE = (3,180,204)

BASE_COLOR = 65
TEXT = 220,220,220
NOISY = False
DARK_WINDOW = False
a,b,c = 220,180,240
if not NO_CHROME:
	a,b,c = 220,220,240

fancy_tooltip = False
fancy_tooltip2 = False

_no_chrome_combo = False

look = sdict(**{
    'documentMode': not NOISY,
    'stylesheets': {
        'header': '''
            background-color: qlineargradient(spread:pad,x1:0,y1:0,x2:0,y2:1,
                                              stop:0 rgba({a},{a},{a},255),
                                              stop:1 rgba({b},{b},{b},255));
                                              border-bottom-color: rgb(0,0,0);'''.format(a=a,b=b),

        'header_subBar': 'background-color: rgb(43,43,43);',# 185

        'header_buttons': '''
                QPushButton{color: rgb(66,66,66);
                            background-color: transparent;
                            border-color: transparent;}
                QPushButton:hover{color: orange}
                QPushButton:checked{color: white;}''',

        'subheader_buttons': '''
            QPushButton{color: rgb(180,180,180);
                        background-color: transparent;
                        padding-bottom: 0px;
                        border-color: transparent;}
            QPushButton:hover{color:orange}
            QPushButton:checked{color: rgb(230,230,230);
                        padding-bottom: 1px;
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
                   padding: 8px 30px 10px 10px; /*trbl*/
                   font-size: 12px;
                   /*border-bottom: 1px solid rgb(60,60,60);*/
                }
                QMenu::item:selected {
                    color: orange;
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
                    background-color: qlineargradient(x1: 0,y1: 0,x2: 0,y2: 1,
                                           stop: 0 rgb(70,70,70),stop: 1 rgb(60,60,60));
                }
                QPushButton::menu-indicator {
                    image: url(:ice.png);
                    subcontrol-origin: padding;
                    subcontrol-position: right bottom;
                    left: 6px;
                }
                QPushButton:checked {
                    background-color: qlineargradient(x1: 0,y1: 0,x2: 0,y2: 1,
                                                      stop: 0 rgb(63,63,63),stop: 1 rgb(51,51,51));
                }""",

        'noChromeCombo': ['',"""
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
    'colors': sdict(**{

        # Base: Used mostly as the background color for text
        # entry widgets,but can also be used for other painting - such as the
        # background of combobox drop down lists and toolbar handles.
        'base': 55, # 373737

        'window': 65,

        # Button: The general button background color. This background can be
        # different from Window as some styles require a different background
        # color for buttons.
        'button': 80,

        'text':         TEXT,# 220

		# WindowText
		# Text color on labels,tab titles,pulldown/scrollbar arrows
		# Uses Text color if not set
        #'windowText':   (221,1,222),

        'brightText':   240,
        'viewText':     220,

        'disabledText': 115,
        'disabledBackground': 60,# disabled widget color

		# Highlight
		# A color to indicate a selected item or the current item -
        # eg selected text,selected QTree row,focused QTree border
        'highlight': (57,81,114),# same as grid.rowSelectedBlue

        'viewHighlight': (72,78,94),# focus border on grids
        'viewBackground': 60,# QTreeView,part with no rows
        'viewButtonText': (222,1,1),# not in use

        'grid': {
            'gridLines':   (55,55,55),
	        'rowDark':     (65,65,65),
	        'rowLight':    (57,57,57),
	        #'rowSelected': (61,81,53),
	        #'rowSelectedBlue': (57,102,157),
	        'rowSelected': (255,1,255),
	        'rowSelectedBlue': (1,255,255),
	        'rowHover':    (36,50,87),
	        #'rowHoverLight':    (136,1,1),
	        #'rowHoverDark':    (1,1,187),
	        'hoverCells':  (62,76,52)
	    },

        'accordion':{
            'show_border': NOISY,
            'border_color': 11,# w:200

            'fill_header':    True,
            'headerColor':     (50,50,50),# w (136,201,134)
            'borderColor':     (58,58,58),# w (136,201,134)
            'textColor':       (200,200,200),# w (93,174,90)
            'highlightColor':  (110,192,255),
            'textColor_disabled': (150, 150, 150),
        },

        'taskSummary': {
            'gridBackground': (54,64,53),
            'textGrey': (175,175,175),
            'text': TEXT
        },

        'task_status': dict(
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
        ),
        'asset': sdict(
            char        = '#eff4a7',
##            prop_bakery = '#90EAC0',
##            prop_morten = '#55FFAA',
            prop_bakery = '#9fffaa',
            prop_morten = '#9fffaa',
            prop        = '#9fffaa',
            prop2       = '#94d39b', # dimmer
            set         = '#adc9ea', #'#bddbfe',
            set2        = '#adc9ea' # dimmer
            )
    })
})
look['colors']['grid']['text'] = look['colors']['text']


PRETTY_BLUE = 4
if PRETTY_BLUE==1:
	look['colors']['grid']['rowSelected'] = (68,121,186)
elif PRETTY_BLUE==2:
	look['colors']['grid']['rowSelected'] = (76,128,191)
elif PRETTY_BLUE==3:
	look['colors']['grid']['rowSelected'] = '#39669d'# rgb(57,102,157)
elif PRETTY_BLUE==4:
	look['colors']['grid']['rowSelected'] = '#394a68'# (52,74,104) # steven's color
elif PRETTY_BLUE==25:
	look['colors']['grid']['rowSelected'] = '#395984' # middle between 3 and 4
elif PRETTY_BLUE==5:
	look['colors']['grid']['rowSelected'] = '#376196' # middle between 3 and 4


def _copy_look_dict():
	lookcopy = look.copy()
	lookcopy['colors'] = look['colors'].copy()
	lookcopy['colors']['grid'] = look['colors']['grid'].copy()
	lookcopy['colors']['accordion'] = look['colors']['accordion'].copy()
	return lookcopy


_very_dark = False
_look_darker = _copy_look_dict()

_look_darker['colors'].update({
        'base': [66,60][_very_dark],
        'view_background': [60,56][_very_dark]
    })
_look_darker['colors']['grid']['rowDark'] = [(64,64,64),(63,63,63)][_very_dark]
_look_darker['colors']['grid']['rowLight'] = [(58,58,58),(57,57,57)][_very_dark]
_look_darker['colors']['text_grid'] = (220,220,220)



def ding_dong_diddle(data):
	for k,v in data.items():
		if isinstance(v,bool):
			continue
		elif isinstance(v,int):
			data[k] = (v,v,v)
		elif isinstance(v,dict):
			data[k] = ding_dong_diddle(v)
	return data

CHECKBOX = ("""
		QCheckBox {
		    spacing: 5px;
	        margin-right: 3px;
	        margin-bottom: 4px;
            
		}
	    /*QLabel { qproperty-alignment: AlignBottom; }*/

		QCheckBox::indicator {
		    width: 13px;
		    height: 13px;
		}
		QCheckBox::indicator:unchecked {
		    image: url(:/icons/checkBox/unchecked.png);}
		QCheckBox::indicator:unchecked:hover {
		    image: url(:/icons/checkBox/unchecked_hover.png);}
		QCheckBox::indicator:unchecked:pressed {
		    image: url(:/icons/checkBox/unchecked_hover.png);}
		QCheckBox::indicator:checked {
		    image: url(:/icons/checkBox/checked.png);}
		QCheckBox::indicator:checked:hover {
		    image: url(:/icons/checkBox/checked_hover.png);}
		QCheckBox::indicator:checked:pressed {
		    image: url(:/icons/checkBox/checked_hover.png);}
		QCheckBox::indicator:indeterminate:hover {
		    image: url(:/icons/checkBox/checked-checkbox-16.png);}
		QCheckBox::indicator:indeterminate:pressed {
		    image: url(:/icons/checkBox/checked-checkbox-16.png);}


		QAbstractItemView::indicator:unchecked {
		    image: url(:/icons/checkBox/unchecked.png);}
		QAbstractItemView::indicator:unchecked:hover {
		    image: url(:/icons/checkBox/unchecked_hover.png);}
		QAbstractItemView::indicator:unchecked:pressed {
		    image: url(:/icons/checkBox/unchecked_hover.png);}
		QAbstractItemView::indicator:checked {
		    image: url(:/icons/checkBox/checked.png);}
		QAbstractItemView::indicator:checked:hover {
		    image: url(:/icons/checkBox/checked_hover.png);}
		QAbstractItemView::indicator:checked:pressed {
		    image: url(:/icons/checkBox/checked_hover.png);}
		QAbstractItemView::indicator:indeterminate:hover {
		    image: url(:/icons/checkBox/checked-checkbox-16.png);}
		QAbstractItemView::indicator:indeterminate:pressed {
		    image: url(:/icons/checkBox/checked-checkbox-16.png);}
	""")

# normal tabs,but only show active one
TABWIDGET_STYLESHIT_single_tab = """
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

# pretty link style
_TABWIDGET_STYLESHIT = """
        QTabWidget::pane { /* The tab widget frame */
            border-top: 1px solid rgb(KAKKA);
            margin: 0px,0px,0px,10px;
            border: 3px;
            border-top: 1px solid rgb(KAKKA);
         }
        QTabBar::tab {
            background: transparent;
            border: 1px solid transparent;
            border-bottom: 0px;
            border-top-left-radius: 5px;
            border-top-right-radius: 5px;
            min-width: 8ex;
            font-size: 11px;

            padding: 2px;
            padding-left: 10px;
            padding-right: 10px;
            padding-top: 2px;
            margin-top: 1px;
         }
         QTabBar::tab:hover {background-color: rgb(TAB_HOVER);}
         QTabBar::tab:!selected {color: rgb(TEXT_NOT_SELECTED);
                                 border-bottom: 1px solid rgb(KAKKA);}
         QTabBar::tab:selected {
             font-weight: bold;
             /*color:rgb(254,194,58);*/
             color: rgb(TEXT_SELECTED);
             border-bottom: 2px solid grey;
        }
"""

# more maya'ish tabs
##_TABWIDGET_STYLESHIT = """
##        QTabWidget::pane { /* The tab widget frame */
##            border-top: 1px solid rgb(KAKKA);
##            margin: 0px,0px,0px,10px;
##            border: 3px;
##            border-top: 1px solid rgb(KAKKA);
##         }
##        QTabBar::tab {
##            background: rgb(50,50,50);
##            border: 1px solid transparent;
##            border-bottom: 0px;
##            border-top-left-radius: 3px;
##            border-top-right-radius: 3px;
##            min-width: 8ex;
##            font-size: 11px;
##
##            padding: 2px;
##            padding-left: 10px;
##            padding-right: 10px;
##            padding-top: 2px;
##            margin-top: 1px;
##            margin-right: 1px;
##            margin-left: 1px;
##         }
##         QTabBar::tab:hover {background-color: rgb(TAB_HOVER);}
##         QTabBar::tab:!selected {color: rgb(TEXT_NOT_SELECTED);}
##         QTabBar::tab:selected {
##             /*font-weight: bold;
##             color:rgb(254,194,58);*/
##             background-color: rgb(111,111,111);
##             color: white;
##             border-bottom: 2px rgb(111,111,111);
##        }
##"""
APPLICATION_STYLESHEET = """
/*
	QPushButton {
		padding: 4px;
		font-size: 8pt;
		background: rgb(85,85,85);
		color: #FFF;
		border: 1px solid #373737;
		border-radius: 4px;
	 }
	QPushButton::hover {
		background: rgb(90,90,90);
		border-top: 1px solid rgb(57,81,114);
		border-bottom: 1px solid rgb(57,81,114);
	 }
	QPushButton::pressed {
		background: rgb(95,95,95);
		border: 1px solid rgb(57,81,114);
	 }
*/

    QStatusBar::item {
        border: 0px solid black; }
         /*QMenu{
             background-color: yellow;
             color: black;
         }
         QMenu::tearoff{
             background-color: green;
         }*/
"""
TABWIDGET_STYLESHIT = _TABWIDGET_STYLESHIT.replace('KAKKA','55,55,55')\
                                          .replace('TAB_HOVER','55,55,55')\
                                          .replace('TEXT_NOT_SELECTED','222,222,222')\
                                          .replace('TEXT_SELECTED','250,250,250')
TABWIDGET_STYLESHIT2 = TABWIDGET_STYLESHIT_single_tab


def default_stylesheet():
	import qshot.ui.icons_gui.gui_qrc
	return APPLICATION_STYLESHEET + CHECKBOX
	# note that this is defined in a function,not in main namespace,because we
	# dont; want to import qt just yet
	import qshot.ui.icons_gui.gui_qrc
	return CHECKBOX #+ TABWIDGET