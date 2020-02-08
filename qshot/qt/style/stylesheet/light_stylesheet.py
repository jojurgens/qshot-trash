# All the color config and stylesheet classes are an absolute mess, but
# cleaning this up is a lot of work as long as we need to support Qshot 2, so
# leave it for now.

from qshot.qt import QtGui
from qshot.config._stupid_gui_config import look, css_color
colors = look['colors']

from qshot import Path
qss = Path(__file__).parent / 'qss'

CHECKBOX       = (qss / 'QCheckBox.qss').read()
DARK_SCROLLBAR = (qss / 'QScrollBar.qss').read()
DARK_COMBO     = (qss / 'QComboBox.qss').read()
TREEVIEW       = (qss / 'QTreeView.qss').read()
QHEADER        = (qss / 'QHeaderView.qss').read()
DARK_TABS      = (qss / 'QTabWidget.qss').read()
SHOTGUN        = ''#(qss / 'shotgun.qss').read()
QSPLITTER      = '' # trash.qss > pyqt5 ugly qsplitter

DARK_COMBO = (qss / 'QComboBox_light.qss').read()

class ScrollBar(QtGui.QScrollBar):
	def sliderChange(self, *x):
		style = self.styleSheet()
		if self.maximum() == 0:
			style = DARK_SCROLLBAR.replace('background-color: rgb(78,78,178);/*dritten*/',
			                               'background-color: rgb(65,65,165);/*dritten*/')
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