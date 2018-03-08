import os
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.QtWebKit import QWebView
import qshot.gui.pages.tabs as tabs
from qshot.qt.widgets.misc import FlatHoverButt
import qshot.icons2 as qicons
import shotcard


class ShotcardToolbar(QtGui.QFrame):
	signal_tear_off = QtCore.pyqtSignal()
	signal_open_in_browser = QtCore.pyqtSignal()

	def __init__(self, parent):
		super(ShotcardToolbar, self).__init__(parent)
		lay = QtGui.QVBoxLayout(self)
		self.setLayout(lay)
		lay.setMargin(0)
		self.setContentsMargins(0,0,0,0)
		self.setMaximumWidth(30)

		butt3 = FlatHoverButt(self, width=25)
		butt3.clicked[bool].connect(lambda x: self.signal_open_in_browser.emit())
		butt3.setIcon(qicons.apps.chrome.getQIcon())
		lay.addWidget(butt3)

		butt2 = FlatHoverButt(self, width=25)
		butt2.setIcon(qicons.gui.open_in_new_window.getQIcon())
		lay.addWidget(butt2)
		butt2.hide()

		lay.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Minimum,
                                      QtGui.QSizePolicy.Expanding))

class ShotCardWidget(tabs.PagePanel):
##	_widget_namex = 'ShotCardTab'
##	def __init__(self, parent, APPX, config_page):
##		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/ShotCardTab'
##		super(ShotCardWidget, self).__init__(parent, APPX, 'ShotCard', config_page,
##		                                     initialView = None,
##		                                     toolbar_module = None)

	def build(self):

		mainLayout = QtGui.QVBoxLayout(self)
		self.setLayout(mainLayout)
		widget = QtGui.QWidget(self)
		mainLayout.addWidget(widget)
		layout = QtGui.QHBoxLayout()
		widget.setLayout(layout)

		self.content = QWebView(self)
		self.toolbar = ShotcardToolbar(self)
		layout.addWidget(self.content)
		layout.addWidget(self.toolbar)

		self.toolbar.signal_tear_off.connect(self.tear_off)
		self.toolbar.signal_open_in_browser.connect(self.open_in_browser)

	def load(self, data, dark_background=True):
		self.data = data
		html = self.get_html(self.data)
		self.content.setHtml(html)
		self.toolbar.show()

	def get_html(self, data, dark_background=True):
		html = shotcard.write(data)

		css_url = ('file:///' +  os.path.dirname(shotcard.__file__).replace('\\','/') +\
				   '/shotcard.css')
		html = html.replace('shotcard.css', css_url)

		if dark_background:
			html = html.replace(
				'<body style="font-family: Arial, Verdana, sans-serif; background-color:white">',
				'<body style="font-family: Arial, Verdana, sans-serif; background-color:rgb(88,88,88)">')
		return html

	def clear(self):
		self.content.setHtml('')

	def tear_off(self, *x):
		pass

	def open_in_browser(self):
		html = self.get_html(self.data, dark_background=False)
		page = Path().tempfile(suffix='.html')
		page.write(html)
		import webbrowser
		webbrowser.open_new_tab(page)