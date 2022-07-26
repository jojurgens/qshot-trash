import os, sys, datetime
from qshot.qsix import reload
if __name__ == '__main__':
	_here = os.path.dirname(__file__)
	if _here == '': _here = os.getcwd()
	import imp as _imp; _x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
	_imp.load_module('startup', *_imp.find_module('startup', [_x])).startup()

from qshot.qt import QtGui, QtCore, Qt
from qshot import constants as c
import qshot.gui.menus
import qshot.gui.pages.entity_page as entity_page
import qshot.gui.pages.entity_grid as entity_grid
import qshot.qgrid.view as qgrid_view
import qshot.entities.skattefunn.page.skattefunn_actions as ac
import qshot.entities.skattefunn.page.skattefunn_config as conf
import qshot.entities.skattefunn.page.skattefunn_menu as menu
from qshot import loggers

class PageGrid(entity_grid.PageGrid):
	def __init__(self, *args, **kwargs):
		super(PageGrid, self).__init__(*args, **kwargs)

	def keyPressEvent(self, event):
		"""http://doc.qt.io/qt-4.8/qwidget.html#keyPressEvent"""
		self._log.debug('')
		if event.type() == QtCore.QEvent.KeyPress:
			if event.key() in (Qt.Key_F2, Qt.Key_Enter, Qt.Key_Return):
				self.signal_command_view.emit('KeyPress', {'key': 'Enter'})
				return
		super(TreeView, self).keyPressEvent(event)

class OhManThisIsConfusing(qgrid_view.TreeView):
	def __init__(self, *args, **kwargs):
		super(OhManThisIsConfusing, self).__init__(*args, **kwargs)

	def keyPressEvent(self, event):
		hotkeys = [key.lower() for code, (modifier, key) in conf.HOTKEYS.items()]

		if event.type() == QtCore.QEvent.KeyPress:
			eventData = {
				'control': True if QtGui.QApplication.keyboardModifiers() & Qt.ControlModifier else False,
				'alt':     True if QtGui.QApplication.keyboardModifiers() & Qt.AltModifier else False,
			    'key': None
			}
			if event.key() in (Qt.Key_Enter, Qt.Key_Return):
				eventData['key'] = 'Enter'
			elif event.key() in (Qt.Key_Backspace, Qt.Key_Delete):
				eventData['key'] = 'Delete'
			else:
				char = QtGui.QKeySequence(event.key()).toString().lower()
				if char in hotkeys:
					eventData['key'] = char
			if eventData['key']:
				self.signal_command_view.emit('KeyPress', eventData)
				return
		super(OhManThisIsConfusing, self).keyPressEvent(event)

class Page(entity_page.EntityPage):
	page_type = 'Skattefunn'
	_log = loggers.getLogger(__name__+'.Page')

	_config_overrides = {
	    'pageConfig2017': {
	        'has_sidebar': True,
	        'sidebar_width': 300
	    },

	    c.PAGE_CLASSES_WITH_OVERRIDES: {
			c.QGRID_VIEW: OhManThisIsConfusing, # picked up by EntityPage_Gui
			c.PAGE_GRID: PageGrid, # picked up by EntityPage_Gui
	        c.QGRID_MENU: menu.ViewContextMenu
	    },
	}
	def _init_slots_after_build(self):
		super(Page, self)._init_slots_after_build()
		self.pageGrid.signal_dataLoaded.connect(
				lambda *x: self.pageGrid.VIEW.setFocus())

	def gridSaved(self, grid, args):
		if args['column'] in ('skattehours', 'skatteactivity'):
			ac.makeFunny(self)

	def _command_delegator(self, what, args):
		if what=='KeyPress':
			reload(ac)
			ac.onKeyPress(self, args)
		elif what=='clickaButt':
			ac.setActivity(self, colname='skatteactivity',
						   ids = [x['id'] for x in self.selectedEntities()],
						   value = args['value'])
		elif what == 'save_multiple':
			ac.setActivity(self, **args)
		elif what == 'youFuckingMoron':
			super(Page, self)._command_delegator('save_multiple', args)
		else:
			super(Page, self)._command_delegator(what, args)


if __name__=='__main__':
	# FixMe: Dies if you press Esc
	import qshot.application
	qshot.application.EntityWindow.launch(
		Page,
	    auto_load=True,
		windowTitle = 'ShittyFun'
	)