# All the color config and stylesheet classes are an absolute mess, but
# cleaning this up is a lot of work as long as we need to support Qshot 2, so
# leave it for now.

from qshot.qt.style.stylesheet.dark import *
from qshot.qt.style.stylesheet.dark import _NOISY, _no_chrome_combo, look
from qshot.qt.style.config._scheme_light.colors_light import *
from qshot.qt.style.config._scheme_light.colors_light import COLORS3, _BASE, _WINDOW

# http://web.njit.edu/~kevin/rgb.txt.html
import sys
import socket
import qshot
from qshot import sdict
from qshot.qsix import reload
RED,GREEN,BLUE = (255,1,1),(1,255,1),(1,1,255)
LIGHT_SLATE_GREY = (119,136,153)
SLATE_GRAY_BLUISH = (159,182,205)
TRUE_IRIS_BLUE = (3,180,204)

# note branch
"""


        'grid_note': {
            'gridLines':   (50,50,50),
	        'rowDark':     (57,57,57),
	        'rowLight':    (53,53,53),
	        'rowSelected': (57, 81, 114),
	        #'rowSelectedBlue': (57,102,157),
	        #'rowSelected': (255,1,255),
	        #'rowSelectedBlue': (1,255,255),
	        'rowHover':    (36,50,87),
	        #'rowHoverLight':    (136,1,1),
	        #'rowHoverDark':    (1,1,187),
	        'hoverCells':  (62,76,52),
	        'text':  (220,220,220),

	    },
"""

DARKEST = qshot._GUI_STYLE=='darkest'
##_BASE = 55
##_WINDOW = 65
##
##
##if DARKEST:
##	_BASE = 130   # 2017-03-26 - rv lineedit
##	_WINDOW = 250 # 2017-03-26 - rv panel

##_COLORS = {
##    'base': _BASE,
##    'window': _WINDOW,
##    'text': 220
##    #'viewBackground': _BASE,
##    #'groupHeader': (_BASE, _BASE, _BASE+5)
##}
##
##_COLORS['text'] = 220

pikk = ({
            'header': '''
            background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                                              stop:0 rgba({a}, {a}, {a}, 255),
                                              stop:1 rgba({b}, {b}, {b}, 255));

            border-bottom-color: rgb(0, 0, 0);'''.format(a=a,b=b),

            'header_subBar': 'background-color: rgb(33,33,33);', # office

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


a,b = _BASE, _WINDOW
TEXT = COLORS3['text_rgb']
ROW_DARK = 245
ROW_LIGHT = 250

look = sdict(**{
    'colors': sdict(**{

        # Base: Used mostly as the background color for text
        # entry widgets,but can also be used for other painting - such as the
        # background of combobox drop down lists and toolbar handles.
        # shotgun: 'base': [33,33,35] if DARKEST else COLORS3['base'],
        'base': COLORS3['base_rgb'],

        'window': COLORS3['window_rgb'],

        # Button: The general button background color. This background can be
        # different from Window as some styles require a different background
        # color for buttons.
        # eg
        'button': COLORS3['button_rgb'],

        'text':         COLORS3['text_rgb'],
        'textNegative': [220,20][COLORS3['text_rgb']>150],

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
        'viewBackground': 47,# QTreeView, the part with no rows
        'viewButtonText': (222,1,1),# not in use

        'accordion':{
            'show_border':     _NOISY,
            'border_color':    11,
            'fill_header':     True,
            'headerColor':     (33,33,33) if DARKEST else (50,50,50),# w (136,201,134)
            'highlightColor':  (110,192,255),
            'borderColor':     (58,58,58),# w (136,201,134)
            'textColor':       (200,200,200),# w (93,174,90)
            'textColor_disabled': (150, 150, 150),
        },

        'taskSummary': {
            'gridBackground': (54,64,53),
            'textGrey': (175,175,175),
            'text': COLORS3['text_rgb']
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
            char        = 'blue',
            prop_bakery = '#9fffaa',
            prop_morten = '#9fffaa',
            prop        = 'green',
            prop2       = 'red', # dimmer
            set         = 'fuchsia', #'#bddbfe',
            set2        = 'pink', # dimmer
            vfx         = 'brown',
            vehicle     = 'orange',
            setdress    = 'grey',
            )
    }),

    'documentMode': not _NOISY,
    'style': 'Plastique',
    'stylesheets': {
##        'header': '''
##            background-color: rgb(240,240,240);
##            border-bottom-color: rgb(0,0,0);'''.format(a=a,b=b),
        'header': '''
            background-color: rgb(255, 255, 255);
            border-bottom-color: rgb(0,0,0);'''.format(a=a,b=b),

        'header_subBar': 'background-color: rgb(220, 222, 225);',

        'header_buttons': '''
            QPushButton{
                color:rgb(54,54,54);
                background-color: transparent;}
            QPushButton:hover{
                color:orange;}
            QPushButton:checked{
                color:blue;}
            QPushButton:focus:pressed {
                 color:orange;}''',

        'subheader_buttons': '''
            QPushButton{color: rgb(22,22,22);
                        background-color: transparent;
                        padding-bottom: 0px;
                        border-color: transparent;}
            QPushButton:hover{color:orange}
            QPushButton:checked{color: rgb(22,22,22);
                        padding-bottom: 1px;
                        font-weight: bold}''',


	'header_menu': """
                QMenu {
                   background-color: %s;
                   margin: 2px; /* some spacing around the menu */
                }
                QMenu::item {
                   padding: 8px 30px 10px 10px; /*trbl*/
                   font-size: 12px;
                   /*border-bottom: 1px solid rgb(60,60,60);*/
                }
                QMenu::item:selected {
                    color: orange;
                }""" % css_color(COLORS3['base_rgb']),

        'tooltip': ('QToolTip { color: black; '
                    'background-color: rgb(245,234,178); '
                   ' border: 1px solid black; }'),

##        'tooltipXX': """
##                QToolTip {
##                    background-color: rgb(245,234,178);
##                    color: black;
##                    white-space: pre;
##                    border: 1px solid rgb(20,20,20) ;
##                    }""",

        'buttonMenu_noIndicator': """
                QPushButton::menu-indicator {
                    image: url(:ice.png);
                    subcontrol-origin: padding;
                    subcontrol-position: right bottom;
                    left: 6px;
                }""",

        'viewButtons': """
                QPushButton {
                    border: 1px solid BASE;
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
                }""".replace('BASE', css_color(COLORS3['base_rgb'])),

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
})

##look['colors'].update({
##    #'text': TEXT,
##    'view_background': (1,222,1), # QTreeView, part with no rows
##})

##look['colors']['grid'].update({
##        'text':   (22,22,22),
##        'gridLines':   (200,200,200),
##        'rowDark':     (ROW_DARK,ROW_DARK,ROW_DARK),
##        'rowLight':    (ROW_LIGHT,ROW_LIGHT,ROW_LIGHT),
##        'rowSelected': (218,234,254),
##        'rowHover':    (255,251,209),
##        'hoverCells':  (255,1,1)
##    })

look['colors']['accordion'].update({
                'headerColor': (125,125,125),#(95,150,223),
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



def _cleanup_rgb_values(data):
	for k,v in data.items():
		if isinstance(v,bool):
			continue
		elif isinstance(v,int):
			data[k] = (v,v,v)
		elif isinstance(v,dict):
			data[k] = _cleanup_rgb_values(v)
	return data
look = _cleanup_rgb_values(look)

DARKSTYLE = True

QGROUPBOX = """
QGro2upBox{
    background-clip: border;
    border: 1px rgb(111,111,111);
    outline: 0;
}


QGroupBox {
    border:1px solid rgb(40,40,40);
    border-radius: 2px;
    margin-top: 20px;
}

QGroupBox::title {
    color: rgb(220,220,220);
    subcontrol-origin: margin;
    padding-left: 10px;
    padding-right: 10px;
    padding-top: 10px;
}
/*
QGroupBox::indicator{
    width: 18px;
    height: 18px;
}
QGroupBox::indicator{
    margin-left: 2px;
}
QGroupBox::indicator:unchecked:hover,
QGroupBox::indicator:unchecked:focus,
QGroupBox::indicator:unchecked:pressed{
  border: none;
    image: url(:/qss_icons/rc/checkbox_unchecked_focus.png);
}

QGroupBox::indicator:checked:hover,
QGroupBox::indicator:checked:focus,
QGroupBox::indicator:checked:pressed{
  border: none;
    image: url(:/qss_icons/rc/checkbox_checked_focus.png);
}

QGroupBox::indicator:checked:disabled{
    image: url(:/qss_icons/rc/checkbox_checked_disabled.png);
}

QGroupBox::indicator:unchecked:disabled{
    image: url(:/qss_icons/rc/checkbox_unchecked_disabled.png);
}
*/
"""
def default_stylesheet(darkstyle=DARKSTYLE, reload_css=False, plastique=True):
	import light_stylesheet as css
	if reload_css:
		reload(css) # ok
	# qrc is imported inside this function, instead of the module,
	# because we dont want to import Qt when the color config modules are
	# imported at startup
	# todo: this should happen elsewhere
	import dark_stylesheet as css
	if reload_css:
		reload(css) # ok
	# qrc is imported inside this function, instead of the module,
	# because we dont want to import Qt when the color config modules are
	# imported at startup
	# todo: this should happen elsewhere
	import qshot.ui.icons_gui.gui_qrc

	if darkstyle:
		try:
			if qshot.qt._QT5 == 'PyQt5':
				import qshot.qt.style.stylesheet.QDarkStyleSheet.pyqt5_style_rc
			elif qshot.qt.QT_VERSION == 'PySide':
				import qshot.qt.style.stylesheet.QDarkStyleSheet.pyside_style_rc
			else:
				import qshot.qt.style.stylesheet.QDarkStyleSheet.pyqt_style_rc
		except ImportError:
			stylesheet = css.APPLICATION_STYLESHEET + (css.CHECKBOX + css.QHEADER)

		stylesheet = css.APPLICATION_STYLESHEET + (#getattr(css, 'DARK_COMBO', '') +\
		                                           getattr(css, 'LIGHT_TABS', '') +\
		                                           getattr(css, 'TREEVIEW', '') +\
		                                           getattr(css, 'CHECKBOX', '') +\
		                                           getattr(css, 'QHEADER', '') +\
		                                           getattr(css, 'DARK_SCROLLBAR', ''))

		stylesheet += """
QToolBar {
    border: 1px transparent;
}
*/
"""
		c = look.colors
		c_base = c.base
		base            = css_color(200)
		dark_tab_line   = base#css_color(c_base-5)
		#dark_tab_line  = css_color(c_base-5)
		window          = css_color(150)
		base = 'red'
		window = 'yellow'
		stylesheet = stylesheet.replace('[base]',             'red')\
		                       .replace('[SCROLLBAR_HANDLE]', 'rgb(200,200,200)')\
		                       .replace('[window]',           'rgb(230,230,230)')\
				               .replace('[QHEADER_BGCOLOR]',  'rgb(230,230,230)')\
		                       .replace('[QHEADER_SECTION_HOVER]',   'rgb(240,240,240)')\
				               .replace('[QHEADER_COLOR]',    'red')\
				               .replace('[QHEADER_TEXTCOLOR]','rgb(30,30,30)')\
		                       .replace('[DARK_TAB_LINE]',   'rgb(200,200,200)')\
		                       .replace('[QHEADER_SECTION_BORDER]',  'rgb(202,202,202)')
		#stylesheet += 'QWidget { background-color: rgb(55,55,55);}'
		return stylesheet
	else:
		return css.APPLICATION_STYLESHEET + css.TABWIDGET_STYLESHIT

	import qshot.ui.icons_gui.gui_qrc
	return CHECKBOX
