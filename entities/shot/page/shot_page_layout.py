from qshot.qt import QtCore, QtGui
import qshot.qt.widgets.stateful
from qshot.lib.qpath import Path

import qshot.gui.pages.page_layout as page_layout

class PageLayout(page_layout.PageLayout):
	page_type = 'Shot'
	pass

class DetailsPane(qshot.qt.widgets.stateful.StatefulTabWidget):
	page_type = 'Shot'
	_name_ = 'ShotDetailsPane'
	_WIDGET_NAME = 'ShotDetailsPane'

	def __init__(self, parent):
		super(DetailsPane, self).__init__(parent)
		self.setTabPosition(QtGui.QTabWidget.East)
		self.setDocumentMode(True)
		self.setContentsMargins(10,7,0,0) # ltrb

		from qshot.qt import QtWebKit
		self.webview = QtWebKit.QWebView(self)
##		self.webview.setUrl(QtCore.QUrl(
##		        ('https://electricputty.shotgunstudio.com/page/4908')))

		if Path('C:/Users/joju/SkyDrive/').exists():
			self.webview.setUrl(QtCore.QUrl(
		        ('file:///C:/Users/joju/SkyDrive/pipeline/qscripts/qscripts_jj2/'
			     'qscripts/packages/qshot/web/notes.html')))
		else:
			self.webview.setUrl(QtCore.QUrl(
		        ('file:///C:/Users/joju/SkyDrive/pipeline/qscripts/'
		         'qscripts_jj2/qscripts/packages/qshot/web/notes.html')))

		self.addTab(self.webview, 'Notes')
		self.addTab(QtGui.QWidget(), 'Version Info')
		self.addTab(QtGui.QWidget(), 'File Info')




##class WEBTEST(EntityPage):
##	def build(self):
##		from PyQt4 import QtWebKit
##
##		#super(WEBTEST,self).__init__(parent)
##		#self.widget = self
##		#self.setUrl(QtCore.QUrl('http://www.mrdoob.com/#/137/voxels_liquid'))
##		layout = QtGui.QVBoxLayout(self.widget)
##		self.widget.setLayout(layout)
##		self.webview = QtWebKit.QWebView(self.widget)
##		layout.addWidget(self.webview)
##		self.load('build')
##
##	def load(self, caller):
##		if Path('S:/pipeline/').exists():
##			self.webview.setUrl(QtCore.QUrl('file:///S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/qshot/web/solan_takes_example.htm'))
##		else:
##			self.webview.setUrl(QtCore.QUrl('file:///C:/Users/joju/SkyDrive/pipeline/qscripts/qscripts_jj2/qscripts/packages/qshot/web/solan_takes_example.htm'))
##
##
##	def get_info(self, *x):
##		return ''



##class PageLayout(object):
##	def __init__(self, parent, view_controller):
##		self.parent = parent
##		self.view_controller = view_controller
##
##		self.main_layoutX = qHBoxLayout(parent.widget)
##from qshot.gui.widgets import RotatedLabel
##
##
###	def add_main_tabs(self):
##
##
####		self.toolBar = self.parent._set_toolbar()
####		if self.toolBar:
####			self.toolBar.setContentsMargins(0,7,0,0) # ltrb
####			self.view_mainLayout.insertWidget(0, self.toolBar)
####		frame.setLayout(self.view_mainLayout)

