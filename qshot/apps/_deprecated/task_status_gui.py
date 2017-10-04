from qshot.qt import QtGui, QtCore, Qt, set_windows_app_id
from qshot.qt.window import MainWindow


class StatusWindowGui(MainWindow):
	def __init__(self, parent, app_id):
		super(StatusWindowGui, self).__init__(parent, app_id=app_id)
		w = QtGui.QWidget(self)
		self.setCentralWidget(w)
		l = QtGui.QHBoxLayout(w)
		w.setContentsMargins(0,10,0,5) # ltrb
		w.setContentsMargins(0,0,0,0)

		self.tabWidget = QtGui.QTabWidget(self)
		self.tabWidget.setStyleSheet(_TABWIDGET_STYLESHIT)

		l.addWidget(self.tabWidget)


_TABWIDGET_STYLESHIT = """
        QTabWidget::pane { /* The tab widget frame */
            border-top: 1px solid rgb(KAKKA);
            margin: 0px,0px,0px,10px;
            border: 3px;
            border-top: 1px solid rgb(KAKKA);
         }
        QTabBar::tab {
            background: rgb(60,60,60);
            border: 1px solid transparent;
            border-bottom: 0px;
            border-top-left-radius: 5px;
            border-top-right-radius: 5px;
            min-width: 50px;
            font-size: 11px;

            padding: 2px;
            padding-left: 10px;
            padding-right: 10px;
            padding-top: 2px;
            margin-top: 1px;
         }
         QTabBar::tab:hover {background-color: rgb(40,40,40);}
         QTabBar::tab:!selected {color: rgb(TEXT_NOT_SELECTED);}
         QTabBar::tab:selected {
             /*font-weight: bold;*/
             color: orange;
             border-bottom: 2px solid grey;
        }
"""
TABWIDGET_STYLESHIT = _TABWIDGET_STYLESHIT.replace('KAKKA','55,55,55')\
    .replace('TAB_HOVER','155,55,55')\
    .replace('TEXT_NOT_SELECTED','222,222,222')\
    .replace('TEXT_SELECTED', '250,250,250')