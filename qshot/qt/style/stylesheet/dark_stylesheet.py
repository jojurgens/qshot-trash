# All the color config and stylesheet classes are an absolute mess, but
# cleaning this up is a lot of work as long as we need to support Qshot 2, so
# leave it for now.

import qshot
from qshot.qt import QtGui
from qshot.config._stupid_gui_config import look, css_color
colors = look['colors']

from qshot import Path
qss = Path(__file__).parent + '/qss'

CHECKBOX       = Path(qss, 'QCheckBox.qss').read()
RADIOBUTTON    = Path(qss, 'QRadioButton.qss').read()
DARK_SCROLLBAR = Path(qss, 'QScrollBar.qss').read()
DARK_COMBO     = Path(qss, 'QComboBox.qss').read()
TREEVIEW       = Path(qss, 'QTreeView.qss').read()
QHEADER        = Path(qss, 'QHeaderView.qss').read()
DARK_TABS      = Path(qss, 'QTabWidget.qss').read()
#PUSHBUTTON     = Path(qss, 'QPushButton.qss').read()
#LIGHT_TABS     = Path(qss, 'QTabWidget-light.qss').read()
SHOTGUN        = ''#Path(qss, 'shotgun.qss').read()
QSPLITTER      = '' #Path(qss, 'trash.qss').read() > pyqt5 ugly qsplitter


class ScrollBar(QtGui.QScrollBar):
	def sliderChange(self, *x):
		style = self.styleSheet()
		if self.maximum() == 0:
			style = DARK_SCROLLBAR.replace('background-color: rgb(78,78,78);/*dritten*/',
			                               'background-color: rgb(65,65,65);/*dritten*/')
		else:
			style = DARK_SCROLLBAR#.replace('background-color: rgb(78,78,78);/*dritten*/',
			#                               'background-color: rgb(78,78,78);/*dritten*/')
		self.setStyleSheet(style)


APPLICATION_STYLESHEET = """
         QStatusBar::item {
             border: 0px solid black; }
         /*QMenu{
             background-color: yellow;
             color: black;
         }
         QMenu::tearoff{
             background-color: green;
         }*/
		 QMenu::separator{
                   height:1px;
                   background:rgb(80,80,80);
                   margin-left:5px;
                   margin-right:5px;
                   margin-top:3px;
                   margin-bottom:3px;
                   }"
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
}"""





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
                   QPushButton:hover{color:orange;}'''# % css_color(colors.text)

header_projectButton = """
    QPushButton {
       color: rgb(255,227,7);}
    QPushButton:pressed {
        background-color: transparent;
    }"""

header_toolButton = """
    QPushButton{color:rgb(164,164,164);
        background-color: transparent;}
        QPushButton:hover{color:orange;}"""

def headerStyle(what=''):
	styles = {'topHeader':        look['stylesheets']['header'],
	          'subHeader':        look['stylesheets']['header_subBar'],
	          'subHeaderButtons': look['stylesheets']['subheader_buttons'],
	          'topHeaderButtons': look['stylesheets']['header_buttons']}
	return styles[what]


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
##buttonMenuStyle = _buttonStyleSheet.replace('padding-right:  10px;',
##	                                             'padding-right:  7px;')\
##	                                    .replace('left:    7px;',
##	                                             'left:    3px;')