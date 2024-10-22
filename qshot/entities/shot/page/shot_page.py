

import qshot
from qshot import Path
from qshot import constants as c
from qshot.qt import QtGui, Qt
from qshot.lib.qdebug import widgets as qdebug_widgets
if not qshot.DEBUGMODE:
	#import time
	#from warnings import warn
	import qshot.config as CONFIG # might be used by modules that import this
	import qshot.config.tasks as config_tasks # might be used by modules that import this


import qshot.gui.pages.entity_page
import qshot.gui.pages.playback
import qshot.entities.shot.page.shot_menu as shot_menu

from qshot import loggers
from qshot.qsix import basestring


class Page(qshot.gui.pages.entity_page.EntityPage,
           qshot.gui.pages.playback.PlaybackMixin):
	page_type = 'Shot'

	_config_overrides = {
	    c.PAGE_CLASSES: {
	        c.QGRID_MENU: shot_menu.ViewContextMenu
	    },
	    'pageConfig2017': {
	        'sidebar_width': 300
	    },
	    'gridConfig2017': {
	        'thumbnailRatio': 1.77777777,
	        'defaultGrouping': 'seqname'
	    }
	}
	_log = loggers.getLogger(__name__+'.ShotPage')

	def __init__(self, *args, **kwargs):
		self._log.info('Init %s page' % self.page_type)
		self.step = None
		self.pageType = self.page_type
		super(Page, self).__init__(*args, **kwargs)

	def __build(self): pass

	def _init_slots_after_build(self):
		super(Page, self)._init_slots_after_build()
		if self.toolBar:
			self.toolBar.toolbar_step_selected.connect(self.set_step)

	def _afterBuild(self):
		# GET SEQS *AFTER* BUILDING, SO THAT COMBO IS FILLED
		self._log.debug('')
		super(Page, self)._afterBuild()

		page_settings = (
			self.config_global.savedQsettings['pages']
			.get('Shot', {}).get(self.projectname)
		)

		if not page_settings:
			self._log.warn('Page has no saved settings')
			step = ''
		else:
			step = page_settings['step']

		if page_settings:
			self.set_step(step)
		else:
			self.set_step()

	#---------------------------------------------------------------------------

	def __misc(self): pass

	def receivedDrop(self, view, receivingRow, dropped):
		if dropped['entity_type']=='Asset':
			import qshot.entities.shot.page.shot_actions as shot_actions
			shot_actions.addAssets(self, receivingRow,
								   self.selectedEntities(), dropped['droppedEntities'])

	def set_step(self, step='date'):
		self._log.debug(step)
		if not step:
			step = 'date'
		if '{' in step:
			# some strange bug that suddenly appeared 2014-05-06
			raise RuntimeError('eval step')

		if not isinstance(step, basestring):
			qshot.RAISE_HELL('Step isnt string: %s/%s' % (step, type(step)))
			step = 'date'
		if step != str(step).lower().replace(' ','_'):
			qshot.RAISE_HELL('step name mismatch')
		step = str(step).lower().replace(' ','_')# just to be on the safe side

		if step != self.step:
			self.step = step

		if self.toolBar:
			self.toolBar.set_step(step, blockSignals=True)

			if not self.ENTITY_LIST2:
				self._log.debug('no shotlist; abort')
			else:
				self.pageGrid.LOADER.reload17('set_step')

	def _on_hotkey_pressed(self, hotkey):
		if hotkey=='F':
			from qshot.entities.shot.page.shot_menu import FolderMenu
			menu = FolderMenu(self.widget)
			menu.setupActions(self.selectedEntities())
			menu.exec_(QtGui.QCursor.pos())

		if hotkey=='E':
			from qshot.gui.menus import ExportMenuController
			menu = ExportMenuController(self.widget, self.page_type, 'standaloneMenu')
			menu.signal_command.connect(
				lambda *x: self._command_delegator(*x))
			menu.menu.exec_(QtGui.QCursor.pos())

		elif hotkey=='N':
			from qshot.entities.shot.page.nuke_menu import buildNukeMenu
			menu = buildNukeMenu(self.widget, self.selectedEntities())
			menu.exec_(QtGui.QCursor.pos())

		elif hotkey=='U':
			from qshot.entities.shot.page.shot_menu import UsdMenu
			menu = UsdMenu(self.widget, self.selectedEntities())
			menu.exec_(QtGui.QCursor.pos())

		elif hotkey=='Ctrl+K':
			self.submitCache()

		elif hotkey in ('Ctrl+Left', 'Ctrl+Right') and self.gui.detailsTabActive():
			self.detailsTab()._on_hotkey_pressed(hotkey)

		else:
			super(Page, self)._on_hotkey_pressed(hotkey)

	def __commands(self): pass

	def submitCache(self, entities=None, **args):
		entities = entities or self._pageSelectedEntities()
		try:
			import qshot.apps.submit_cache as sub
			sub.submit_cache(entities, widget=self.widget, **args)
		except Exception as err:
			self._mainWindow.showTraceback(err, raise_exception=True)


	def _command_delegator(self, what, args):
		if what == c.SUBMIT_CACHE:
			self.submitCache(**args)

		elif what == c.EXPORT_EDL:
			entities = args.pop('entities', self._pageSelectedEntities())
			try:
				import qshot.commands
				edlpath = qshot.commands.export_edl(entities)
				self.showAppMessage('popup', '',
				    ' Exported EDL of currently displayed shots to\n%s ' % edlpath)
			except Exception as err:
				qdebug_widgets.showTracebackDialog(self.widget)

		elif what == c.WRITE_QSD_META:
			self.widget.setCursor(Qt.BusyCursor)
			QtGui.QApplication.processEvents()
			try:
				from qshot.programs.houdini.qsd import write_qshot_metadata
				outfiles = write_qshot_metadata(self._pageSelectedEntities())
			except:
				qdebug_widgets.showTracebackDialog(self.widget)
			self.widget.setCursor(Qt.ArrowCursor)

			if outfiles:
				from qshot.qt.widgets.dialogs import fileSavedDialog
				fileSavedDialog(
					self.widget,
					filepath = outfiles[0],
					message = 'Saved %s' % '\n'.join(outfiles),
					openFile = False
				)
			else:
				self.showAppMessage('warn', 'Nothing happened', ' No files saved ')

		else:
			super(Page, self)._command_delegator(what, args)

	def _qtTest(self):
		import qshot.gui.tests.test_pages
		QTest = qshot.qt._import_qtest()

		dlg = self._mainWindow.create.showCreateShot()
		dlg.close()
		"""
		seqlist = self.gui.sidebar.boxes['seqlist'].content
		seq = seqlist.sequences[0]
		seqlist.selectByValue2023([seq])
		QtGui.qApp.processEvents()
		"""
		if qshot.gui.tests.test_pages.TEST_CONTEXTMENUS:
			# Display contextMenu by right clicking
			view = self.pageGrid.VIEW
			index = view.model().index(0, 0)
			rect = view.visualRect(index)
			QTest.mouseClick(view.viewport(), Qt.RightButton, Qt.NoModifier, rect.center())


		# Actually clicking on items in the menu seems to be a bit complicated,
		# since view is exec'ing it and not actually returning anything. Doesn't
		# matter - we'll build the menu here and activate some submenus where applicable
		self.reloadGridFromPage()

		if qshot.gui.tests.test_pages.TEST_CONTEXTMENUS:
			try:
				menuClass = self._config_overrides.get(c.PAGE_CLASSES, {}).get(c.QGRID_MENU)
				menu = menuClass(view)
				menu.show()
				QtGui.qApp.processEvents()

				if hasattr(menu, '_qtTest'):
					if qshot._NAVIGATION_HELPER:
						from qshot.entities.shot.page.shot_menu import ViewContextMenu
						ViewContextMenu._qtTest
					menu._qtTest()
					menu.close()
					menu.deleteLater()
			except AttributeError:
				# Life's too short
				pass

