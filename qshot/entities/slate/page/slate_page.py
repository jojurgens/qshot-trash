from __future__ import print_function

import os
import weakref
from qshot.qt import QtGui
import qshot.constants as c
import qshot.entities.shot.page.shot_page as shot_page
import qshot.entities.slate.page.slate_menu as slate_menu
import qshot.entities.slate.form.slate_form as form
import qshot.entities.slate.page.slate_actions as ac


from qshot import loggers

class Page(shot_page.Page):# EntityPage
	page_type = 'Slate'

	_config_overrides = {
	    c.PAGE_CLASSES: {
	        c.QGRID_MENU: slate_menu.ViewContextMenu
	    },
	    'pageConfig2017': {
	        'has_right_sidebar': True,
	        'has_sidebar': True,
	        'sidebar_width': 300,
	        'side_tabs': [
	            ('Form', {'class': form.Form, # + notes, activity added elsewhere
	                      'trf_pageType': 'Booooooo',
	                      'trf_hello': '3disw-s',
	                      'code': 'slate',
	                      'name': 'Slate Info',
	                      'icon': 'shotgun.User'}),
			]
	    },
	    'gridConfig2017': {
	        'thumbnailRatio': 1.77777777,
	        'defaultGrouping': 'seqname'
	    }
	}

	__log = loggers.getLogger(__name__+'.Page')

	def receivedDrop(self, view, receivingRow, dropped):
		if not receivingRow:
			return
		if dropped['entity_type'] in ('Shot', 'Sequence', 'Take', 'Version', 'Note'):
			import qshot.entities.shot.page.shot_actions as shot_actions
			shot_actions.addAssets(self, receivingRow,
								   self.selectedEntities(), dropped['droppedEntities'])

		elif dropped['entity_type'] == 'Slate':
			source = [sl['code'] for sl in dropped['droppedEntities']]
			msg = ('Do you want to merge these %i slates: %s, %s'
				   % (len(source)+1, receivingRow['code'], ', '.join(source)))

			reply = QtGui.QMessageBox.question(self.parent(),
											   'Merge Slates', msg,
											   QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
											   QtGui.QMessageBox.Yes)
			if reply==QtGui.QMessageBox.Yes:
				merged = ac.merge_slates(self.widget,  [receivingRow] + dropped['droppedEntities'])
				if merged:
					self.reloadGridFromPage(include_ids = [merged['id']],
											select_rows = [merged['id']])

	def showQTake(self):
		self.__dict__.setdefault('_qtakeDialogs', [])
		import qshot.entities.take.page.take_actions as take_actions
		selection = self.selectedEntities()
		if not selection:
			self._mainWindow.showWarning('Nothing selected')
			return
		gui = take_actions.show_qtake2(self.widget, selection[0])
		gui.slateUpdatedSignal.connect(self.slateUpdated)
		gui.takesUpdatedSignal.connect(self.takeUpdated)
		gui.takeCreatedSignal.connect(self.takeCreated)
		self._mainWindow._dialogs[c.DLG_QTAKE].append(weakref.proxy(gui))
		return gui

	def slateUpdated(self, data):
		assert c.QGRID_UPDATEROWS
		self.pageGrid._gridUpdateRows(data, highlight=True,
									  caller='slate.Page.slateUpdated')# reloadRefactor

	def rotateSlates(self, direction):
		from qshot.api import slate
		for sl in self.selectedEntities():
			slate.rotate_slate(sl, direction)
		self.gui.guiGrid.VIEW.delegates['thumbnail']._loadedPixmaps.clear()
		self.reloadGridFromPage(include_ids=[x['id'] for x in self.selectedEntities()])

	def takeUpdated(self, data):
		takeTab = self.PANELS._bottomPane().tabs['slatePage_takes']
		if 'LazyWidget' not in str(takeTab):
			assert c.QGRID_UPDATEROWS
			takeTab.content.pageGrid._gridUpdateRows(data, highlight=True,
													 caller='slate.Page.takeUpdated')# reloadRefactor

	def takeCreated(self, data):
		"""
		Update take tab if visible after take has been changed by QTake.
		Should also update takecount/takenames in Slate grid, but deal with that later
		"""
		takeSubPage = self.PANELS._bottomPane().tabs['slatePage_takes'].content
		if isinstance(takeSubPage, shot_page.Page):
			takeSubPage.reloadGridFromPage()

	def submitSlate(self):
		#from qshot.core.support import Environment2
		#with Environment2('houdini', 'kardemommeby'):
		cmd = (r'start python s:\pipeline\qscripts\qcache\qcache-1.8.0\qcache'
			   r'\submit\submiters\submitSlateConvert.py %s -echo -sleep 10') % self.selectedEntities()[0]['code']
		print(cmd)
		os.system(cmd)

	def _command_delegator(self, what, args):
		self._log.debug2(what)
		if what=='rotateGoddamnSlate':
			self.rotateSlates(**args)
		if what=='submitSlate':
			self.submitSlate()
		elif what == c.CMD_SHOW_QTAKE2:
			self.showQTake()
		elif what == 'mergeSlates':
			self.mergeSlates()
		elif what == 'renameSlate':
			self.renameSlate()
		else:
			super(Page, self)._command_delegator(what, args)

	def mergeSlates(self):
		selected = self.selectedEntities()
		merged = ac.merge_slates(self.widget, selected)
		if merged:
			forceLoad = [merged['id']] + [x['id'] for x in selected]
			self.reloadGridFromPage(include_ids = forceLoad,
									select_rows =  [merged['id']])

	def renameSlate(self):
		import qshot.entities.slate.page.slate_actions as slate_actions
		selected = self.selectedEntities()
		def callback(*x):
			self.reloadGridFromPage(include_ids=[selected[0]['id']])

		slate_actions.rename_slate_dialog(parent = self.widget,
										  slate = selected[0],
										  callback = callback)

