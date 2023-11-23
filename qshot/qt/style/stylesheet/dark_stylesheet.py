# All the color config and stylesheet classes are an absolute mess, but
# cleaning this up is a lot of work as long as we need to support Qshot 2, so
# leave it for now.

from __future__ import absolute_import
import qshot as _qshot
from qshot import Path as _Path
from qshot.qt import QtGui as _QtGui
from .dark_button import *
from .helpers import css_color


qss = _Path(__file__).parent / 'qss'

CHECKBOX       = _Path(qss, 'QCheckBox.qss').read()
RADIOBUTTON    = _Path(qss, 'QRadioButton.qss').read()
DARK_SCROLLBAR = _Path(qss, 'QScrollBar.qss').read()
DARK_COMBO     = _Path(qss, 'QComboBox.qss').read()
TREEVIEW       = _Path(qss, 'QTreeView.qss').read()
QHEADER        = _Path(qss, 'QHeaderView.qss').read()
DARK_TABS      = _Path(qss, 'QTabWidget.qss').read()
#PUSHBUTTON     = _Path(qss, 'QPushButton.qss').read()
#LIGHT_TABS     = _Path(qss, 'QTabWidget-light.qss').read()
SHOTGUN        = ''#_Path(qss, 'shotgun.qss').read()
QSPLITTER      = '' #_Path(qss, 'trash.qss').read() > pyqt5 ugly qsplitter


# HEADER_STYLE
# The styles used for the header in the mainWindow
# ---------------------------------------------------------------------
# header
# projects   users  tasks  notes    <--topHeaderButtons
# ---------------------------------------------------------------------
# subHeader
# assets sequences shots versions  <--subHeaderButtons


def headerStyle(what):
    # Had to make this a function to avoid circular import
    from qshot.qt.style import Colors
    styles = {
        'header': (
            'background-color: rgb(245, 245, 245);'
            'border-bottom-color: rgb(0,0,0);'
        ),

        'header_subBar': 'background-color: rgb(23,23,23);',

        'header_buttons': '''
            QPushButton{
                color: rgb(54,54,54);
                background-color: transparent;
                border: 0px solid transparent;
            }
            QPushButton:hover{
                color: orange;
            }
            QPushButton:checked{
                color: rgb(2,31,208);
            }
            QPushButton:focus:pressed {
                 color: orange;
            }''',

        'subheader_buttons': '''
            QPushButton{
                color: rgb(180,180,180);
                background-color: transparent;
                padding-bottom: 0px;
                border-color: transparent;
            }
            QPushButton:hover{color:orange}
            QPushButton:checked{
                color: rgb(230,230,230);
                padding-bottom: 1px;
                font-weight: bold
            }''',

        'headerMenu': """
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
            }""" % css_color(Colors.base)
    }
    return styles[what]
'''
def stupidQtCrap(what, a=1):
    # Had to make this a function to avoid circular import
    from qshot.qt.style import Colors
    colors = {
        'topButtonTextColor': 'green',
        'entityBarColor':    'rgb(13,13,13)',
        'adminBarColor':     'rgb(255,23,23)',
        'topHeaderColor':    'rgb(245, 245, 245)',
    }


    styles = {
        'header': """
            background-color: %(topHeaderColor)s;
            border-bottom-color: yellow;
            color: %(topButtonTextColor)s;
        """ % colors,
        #  QMenu{background-color:rgb(50,50,50)}
        'entityBar': 'background-color: %(entityBarColor)s;' % colors,
        'adminBar': 'background-color: %(adminBarColor)s;' % colors,

        'driteFaen':  """
            QWidget{
                background-color: %(topHeaderColor)s;
                border-bottom-color: yellow;
                color: %(topButtonTextColor)s;
            }
            QPushButton{
                color: red;
                background-color: green;
                border-color: lightblue;
            }
            QPushButton:hover{
                color: orange;
            }
            QPushButton:checked{
                color: pink;
                background-color: yellow;
                background-color: transparent;
            }
            QPushButton:focus:pressed {
                 color:green;
            }""" % colors,


        'entityTypeButton': """
            QPushButton{
                color: rgb(180,180,180);
                background-color: %(entityBarColor)s;
                padding-bottom: 0px;
                border-color: transparent;
            }
            QPushButton:hover{
                color:orange
            }
            QPushButton:checked{
                color: rgb(230,230,230);
                padding-bottom: 1px;
                font-weight: bold
            }""" % colors,

        'qprojectButton': """
            QPushButton{
                color: rgb(1,255,1);
                background-color: %(entityBarColor)s;
                padding-bottom: 0px;
                border-color: transparent;
            }
            QPushButton:hover{
                color:orange
            }
            QPushButton:checked{
                color: rgb(230,230,230);
                padding-bottom: 1px;
                font-weight: bold
            }""" % colors,

        'headerMenu': """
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
            }""" % css_color(Colors.base)
    }
    return styles[what]
'''

class ScrollBar(_QtGui.QScrollBar):
    def sliderChange(self, *x):
        """Make scrollbar darker when it's at full size"""
        if self.maximum() == 0:
            style = """
            QScrollBar::handle:vertical {
                background-color: rgb(70,70,70);
                min-height: 30px;
                border-radius: 4px;
            }
            QScrollBar::handle:horizontal {
                background-color: rgb(70,70,70);
                min-height: 30px;
                border-radius: 4px;
        }"""
        else:
            style = ''
        self.setStyleSheet(style)


APPLICATION_STYLESHEET = """
    QStatusBar::item {
        border: 0px solid black;
    }

     QMenu::separator{
        height:1px;
        background:rgb(80,80,80);
        margin-left:5px;
        margin-right:5px;
        margin-top:3px;
        margin-bottom:3px;
    }
    QToolTip{
        color: black;
        background-color: #ffffdc;
        border: 1px solid black;
    }
"""

# Used in delegate editors
DARK_SCROLLBAR_MINIMAL = """
    QScrollBar:vertical
    {
        width: 10px;
        margin: 0px 0px 0px 0px;
    }

    /*
    QScrollBar::sub-line,QScrollBar::add-line{
        background-color: rgb(1, 222, 123);}
    */
    QScrollBar::up-arrow, QScrollBar::down-arrow{
        background-color: transparent;
        border: 1px solid transparent;
        margin: 0px 0px 0px 0px;
    }
    QScrollBar::add-page, QScrollBar::sub-page{
        background-color: rgb(40,40,40);
    }
    QScrollBar::handle{
        background-color: rgb(170,70.70)
        min-height: 25px;
    }
"""

noteCountLabel = """border-radius: 5px;
                    background: red;
                    border: 1px solid rgb(88,88,88,222);
                    color: white;
                    font-weight: bold;
                    font-size: 11px;
                    margin-left: 4px;
                    margin-bottom: 9px;
                    padding: 2px"""

def loginButton(**kwargs):
    return '''QPushButton{
                   color:rgb(40,40,40);
                   background-color: transparent;}
                   QPushButton:hover{color:orange;}'''# % _css_color(colors.text)

header_projectButton = """
    QPushButton {
       color: rgb(255,227,7);
    }
    QPushButton:pressed {
       color: rgb(255,227,7);
    }"""

header_toolButton = """
    QPushButton{color:rgb(164,164,164);
        background-color: transparent;}
        QPushButton:hover{color:orange;}"""


greyButton = """
    QPushButton {
            padding-left:    7px;
            padding-right:  10px;
            padding-top:     4px;
            padding-bottom:  4px;
            font-weight: bold;
            /*background: #4479BA;*/
            background: rgb(100,100,100);
            color:  white;
            border: 1px solid rgb(20,20,20);
            border-radius: 4px;
        }
        QPushButton::hover {
            background: rgb(130,130,130);
        }
        QPushButton::disabled {
            background:  rgb(85,85,85);
            color:  rgb(125,125,125);
        }
        QPushButton::menu-indicator {
            subcontrol-origin: padding;
            subcontrol-position: right center;
            left:0px;
            right:4px;
        }"""


#  Stuff moved from dark.config._LOOKDICT
_NO_CHROME_COMBO = False
noChromeCombo = """
    QComboBox {
       background-color: transparent;

    }
    QComboBox::hover {
        background: rgb(68,68,68);
     }

    QAbstractItemView {
         border: 1px solid rgb(28,28,28);
     }""" if _NO_CHROME_COMBO else ''

buttonMenu_noIndicator = """
    QPushButton::menu-indicator {
        image: url(:ice.png);
        subcontrol-origin: padding;
        subcontrol-position: right bottom;
        left: 6px;
    }"""

# fixme: Gradient doesn't seem to work, and should perhaps be removed in any case
viewButtons = \
    """
    QPushButton {{
        border: 1px solid BASE;
        %s
        min-width: 30px;
        min-height: 18px;
        background-color: qlineargradient(
            x1: 0, y1: 0, x2: 0,y2: 1,
            stop: 0 rgb({buttonStop0}),
            stop: 1 rgb({buttonStop1}));
    }}
    QPushButton::menu-indicator {{
        image: url(:ice.png);
        subcontrol-origin: padding;
        subcontrol-position: right bottom;
        left: 6px;
    }}
    QPushButton:checked {{
        background-color: qlineargradient(
            x1: 0,y1: 0, x2: 0, y2: 1,
            stop: 0 rgb({buttonCheckedStop0}),
            stop: 1 rgb({buttonCheckedStop1}));
    }}""".format(
             buttonStop0 = '70, 70, 70',
                buttonStop1 = '60, 60, 60',
                buttonCheckedStop0 = '1, 53, 253',
                buttonCheckedStop1 = '45, 45, 45',
         )

tagListWidget = (
    "QListWidget::item{"
    "     background-color: rgb(77,77,77); "
    "     border: 1px solid rgb(55,55,55);}"
    "QListWidget::item:selected{"
    "     background-color: rgb(57, 81, 114); "
    "     border: 1px solid rgb(55,55,55);}")