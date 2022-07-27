from __future__ import print_function
from __future__ import absolute_import
from qshot.qt.qtwidgets2 import PushButton
from qshot.qt.widgets.splitTabWidget import SplitTabWidget, _TabWidget, QtGui, QtCore

class SplitTabManager(object):
	def __init__(self, parent):
		self._placeholderWidget = SplitTabWidget(parent, 'placeholderWidget')
		self.parent = parent
		self._widgets = {}
		self.tabs = {}
		self._defaultState = {}
		self._savedState = None

	def createTabs(self, names):
		for splitWidgetName, tabName in names:
			self.tabs[tabName] = _TabWidget(self._placeholderWidget)

	def createSplitTabWidget(self, name, parent, layout, orientation):
		w = QtGui.QGroupBox(parent)
		w.setTitle(name)
		l = QtGui.QVBoxLayout(w)
		w.setLayout(l)
		layout.addWidget(w)

		splitWidget = SplitTabWidget(parent, name)
		if orientation:
			splitWidget.setOrientation(orientation)
		l.addWidget(splitWidget)
		self._widgets[name] = {
		    'parentWidget': w,
		    'parentLayout': l,
		    'orientation': orientation,
		    'name': name,
		    'splitWidget': splitWidget,
		}
		return splitWidget

	def setDefaultState(self, data):
		for widgetName, tabs in data.items():
			self._defaultState[widgetName] = (None,[(0, tabs)])

	def saveState(self):
		states = {}
		for name, widgets in self._widgets.items():
			states[name] = widgets['splitWidget'].saveState()
		#rightTabs.STATE = rightTabs.saveState()
		#states = {'bottomTabs': bottomTabs.STATE, 'rightTabs': rightTabs.STATE}
		import pprint
		pprint.pprint(states)
		self._savedState = states

	def _restoreStateFactory(self, name, title):
		return self.tabs[title]

	def setState(self, widgetName, state):
		self._widgets[widgetName]['splitWidget'].restoreState(state, self._restoreStateFactory)

	def restoreState(self):
		if self._savedState:
			state = self._savedState
		else:
			state = self._defaultState
		for name, data in state.items():
			w = self._widgets[name]['splitWidget']
			w.restoreState(data, self._restoreStateFactory)

	def _deleteSplitWidgets(self):
		for tabName, tab in self.tabs.items():
			self._placeholderWidget.addTab(tab, tabName)

		self.tabs[tabName]
		for name, widgets in self._widgets.items():
			w =  widgets['splitWidget']
			#for i in range(w.count()):
			#	tab = w.widget(i)

			w.removeTabWidgets(delete=False)
			widgets['splitWidget'] = None
			w.deleteLater()

	def _recreateSplitWidgets(self):
		for name, widgets in self._widgets.items():
			w = widgets['splitWidget'] = SplitTabWidget( widgets['parentWidget'],
			                                             widgets['name'])
			if widgets['orientation']:
				w.setOrientation(widgets['orientation'])
			widgets['parentLayout'].addWidget(w)

	def _doWholeThing(self):
		self.saveState()
		self._deleteSplitWidgets()
		self._recreateSplitWidgets()
		self.restoreState()

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	viggo = QtGui.QWidget(None)

	tabm = SplitTabManager(viggo)
	tabm.setDefaultState({'right': [(u'booger', u'AutoMoved'),
	                                (u'notes', u'Notes'),
	                                (u'details', u'Details'),
	                                (u'movie', u'Movie')],
	                      'bottom': [(u'', u'Assets'),
	                                 (u'', u'Tasks'),
	                                 (u'', u'Gallery')]})

	main_and_right = QtGui.QHBoxLayout(viggo)
	viggo.setLayout(main_and_right)
	main_and_right.addWidget(tabm._placeholderWidget)
	#
	#main_and_right.addWidget(
	main_and_bottomTabs = QtGui.QVBoxLayout()
	main_and_right.addLayout(main_and_bottomTabs)

	from qshot.qt.style import STYLESHEET
	buttonArgs = {'styleSheet': STYLESHEET.BUTTON_CSS['greyButton2'],
	              'parentLayout': main_and_bottomTabs}
	buttons = [
	    PushButton('Save', clicked=tabm.saveState, **buttonArgs),
	    PushButton('Destroy', clicked=tabm._deleteSplitWidgets, **buttonArgs),
	    PushButton('Recreate', clicked=tabm._recreateSplitWidgets, **buttonArgs),
	    PushButton('Restore', clicked=tabm.restoreState, **buttonArgs),
	    PushButton('BingBangBoing', clicked=tabm._doWholeThing, **buttonArgs),
	    ]

	bottomSplitWidget = tabm.createSplitTabWidget(
	    'bottom', viggo, main_and_bottomTabs, QtCore.Qt.Horizontal)
	rightSplitWidget = tabm.createSplitTabWidget(
	    'right', viggo, main_and_right, None)


	tabm._placeholderWidget.setStyleSheet('background:green')
	bottomSplitWidget.setStyleSheet('background:blue')
	rightSplitWidget.setStyleSheet('background:orange')

	# -------------------------------------------------------------------------
	# Hacky state saving

	tabm.createTabs([['bottom', 'Tasks'],
	                 ['bottom', 'Assets'],
	                 ['bottom', 'Orphan'],
	                 ['bottom', 'Movie'],
	                 ['bottom', 'Notes'],
	                 ['bottom', 'AutoMoved'],
	                 ['bottom', 'Gallery'],
	                 ['bottom', 'Details']])
	tabm.restoreState()

	# Show the widget
	import qshot.qt.darkscheme as schm
	schm.applyScheme(viggo)
	#saveButton.setStyleSheet(BUTTON_CSS['greyButton2'])
	#restoreButton.setStyleSheet(BUTTON_CSS['greyButton2'])
	viggo.resize(800, 600)
	viggo.show()
	qapp.exec_()