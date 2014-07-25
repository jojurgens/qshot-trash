# http://web.njit.edu/~kevin/rgb.txt.html

from qshot.lib.dicts import sdict
RED, GREEN, BLUE = (255,1,1), (1,255,1), (1,1,255)
LIGHT_SLATE_GREY = (119, 136, 153)
SLATE_GRAY_BLUISH = (159,182,205)
TRUE_IRIS_BLUE = (3,180,204)

NOISY = False
DARK_WINDOW = False
#SCHEME = 'white'
a,b, c = 220, 180, 240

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



def default_stylesheets():
	# note that this is defined in a function, not in main namespace, because we
	# dont; want to import qt just yet
	import qshot.ui.icons_gui.gui_qrc

	CHECKBOX_STYLESHEET = ("""
		QCheckBox {
		    spacing: 5px;
		    color: red;
		}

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