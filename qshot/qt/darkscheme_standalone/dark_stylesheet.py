import os
from PySide import QtGui

def read(filename):
	f = os.path.dirname(__file__)
	with open(f+'/qss/'+filename, 'r') as ff:
		return ff.read()

CHECKBOX       = read('QCheckBox.qss')
DARK_SCROLLBAR = read('QScrollBar.qss')
DARK_COMBO     = read('QComboBox.qss')
TREEVIEW       = read('QTreeView.qss')
QHEADER        = read('QHeaderView.qss')
DARK_TABS      = read('QTabWidget.qss')
SHOTGUN        = ''#(qss / 'shotgun.qss')
QSPLITTER      = '' # trash.qss > pyqt5 ugly qsplitter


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
"""

# Used in delegate editors
DARK_SCROLLBAR_MINIMAL = """
QScrollBar:vertical
{
    width: 10px;
    margin: 0px 0px 0px 0px;
}

#QScrollBar::sub-line,QScrollBar::add-line{
#    background-color: rgb(1, 222, 123);}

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
	from dark import look, css_color
	styles = {'topHeader':        look['stylesheets']['header'],
	          'subHeader':        look['stylesheets']['header_subBar'],
	          'subHeaderButtons': look['stylesheets']['subheader_buttons'],
	          'topHeaderButtons': look['stylesheets']['header_buttons']}
	return styles[what]