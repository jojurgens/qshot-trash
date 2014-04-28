# -*- coding: utf-8 -*-
import os
# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

from qshot.qt import QtCore, QtGui, Qt
import qshot.gui.settings

import qshot.entities.version.tab


class TabWidget_menu_mixin(object):

	def _clickAreaRect( self ):
		rect = self.rect()
		return QtCore.QRect(rect.width() - 20, rect.y(), rect.width(), rect.height())

	def paintEvent( self, event):
		painter = QtGui.QPainter()
		painter.begin(self)

		self._icon = QtGui.QPixmap(r"S:\pipeline\qscripts\qscripts_jj2\qscripts\packages\gui\resources\gui\panel_menu.png")

		clickArea = self._clickAreaRect()
		painter.drawPixmap(clickArea.x(), clickArea.y()+4, self._icon)
		painter.end()

		super(self.__class__, self).paintEvent(event)

	def mouseReleaseEvent(self, event):
		if self._clickAreaRect().contains(event.pos()):
			print event.pos()
			self.showMenu(event.pos())
			event.accept()
		else:
			event.ignore()

	def showMenu(self, position):
		menu = QtGui.QMenu(self)
		menu.addAction('Move panel to right')
		menu.addAction('Tear off panel')
		menu.addSeparator()
		menu.addAction('Move Versions tab to right')
		menu.addAction('Tear off Versions tab')

		quitAction = menu.addAction("Quit")

		action = menu.exec_(self.mapToGlobal(position))
		if action == quitAction:
			QtGui.QApplication.quit()



class EntityTabWidget(qshot.gui.settings.StatefulTabWidget, TabWidget_menu_mixin):
	_name_ = 'SubTabs'

	def __init__(self, parent, projectname, app_id, globalGridConfig):
		#TabWidgetWithMenu.__init__(self, parent)
		#qshot.gui.settings.StatefulWidget.__init__(self, None, name)
		super(EntityTabWidget, self).__init__(parent)

		self.tabs = {}

		# todo: only import/load entity tabs when tab first shown
		self.tabs['Version'] = qshot.entities.version.tab.VersionTab(
		    self, projectname, app_id, globalGridConfig)

		self.tabs['Explore'] = ExploreTab(self, projectname, app_id, globalGridConfig)
		#Adding Tabs to Tab Widget
		self.addTab(QtGui.QWidget(), "Assets")

		self.addTab(self.tabs['Version'], "Versions")

		self.addTab(QtGui.QWidget(), "Tasks")
		self.addTab(QtGui.QWidget(), "Notes")
		self.addTab(self.tabs['Explore'], "Explore")
		self.addTab(QtGui.QWidget(), "History")

		self.setCurrentIndex(4)

	def get_visible_tab(self):
		return [t for t in self.tabs.values() if t.isVisible()][0]

	def load(self, data, projectname='', seqname='', shotname='', what=''):
		visible_tab = self.get_visible_tab()
		if visible_tab.name=='Explore':
			if not data:
				# when a sequence is selcted in gui, this is called from
				# ShotPage.set_sequence with just project and seq names
				self.tabs['Explore'].content.set_shot(
			        projectname, seqname, shotname, what)
			else:
				seqname  = data[0]['seqname']
				shotname = data[0]['code']
				self.tabs['Explore'].content.set_shot(
			        data[0]['projectname'], data[0]['seqname'], data[0]['code'], what)
		else:
			visible_tab.content.load(data)


class ExploreTab(qshot.gui.settings.StatefulFrame):
	name = 'Explore'
	def __init__(self, parent, projectname, app_id, globalGridConfig):
		#QtGui.QFrame.__init__(self, parent)
		#qshot.gui.settings.StatefulWidget.__init__(self, None, widgetname)
		super(ExploreTab, self).__init__(parent)

		from qshot.gui.explorer_widget import ExplorerWidget
		layout = QtGui.QVBoxLayout(self)
		layout.setMargin(0)
		self.setLayout(layout)
		self.content = ExplorerWidget(self)
		layout.addWidget(self.content)








if __name__=='__main__':
	#from qshot.qgrid._dependencies.window2 import launch
	#launch(EntityTabWidget, None, None, None, {})
	app = QtGui.QApplication([])
	gui = EntityTabWidget(None, None, ('x','y'), {'a':1})
	from qshot.qgrid._dependencies.window2 import applyScheme
	applyScheme(gui)
	gui.show()
	app.exec_()