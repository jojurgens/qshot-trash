import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qtwidgets2 as qtw
from qshot import constants as c
import qshot.gui.pages.entity_page as entity_page
import qshot.gui.info as info
import qshot.entities.render.page.render_menu as render_menu
import qshot.entities.render.page.scratch as render_scratch
import qshot.entities.render.render_actions as render_actions
import qshot.gui.pages.tabs.tabpanel

class LoadManager(entity_page.LoadManager):
	def gigaLoad(self, filters=None, *args, **kwargs):
		# Need to get filters over again, in order to resolve sequences to shot ids
		filters = self.page.sidebar.getSidebarFilters(resolveShots=True)
		if not filters:
			return
		if filters:
			if self.page.gui.isSubTab():
				qshot.RAISE_HELL('loadSubTab')
				render_scratch.loadSubTab(self, filters)
			else:
				render_scratch.loadMainRenderPage(self, filters)
		else:
			self.clear()

	def managerReload(self, *args, **kwargs):
		self.gigaLoad(*args, **kwargs)


class Page(entity_page.EntityPage):
	page_type = 'Render'
	_loadManagerClass = LoadManager

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': render_menu.ViewContextMenu,
	        'GridContextMenuX_module': render_menu
	    },
	    'pageConfig2017': {
	        'has_sidebar': 290,
	        'has_right_sidebar': True,
		    'has_subtabs': True,
	        'sidebar_width': 290,
	    },
	    'gridConfig2017': {
	        'thumbnailRatio': 1.77777777,
	    }
	}

	def __init__(self, *args, **kwargs):
		super(Page, self).__init__(*args, **kwargs)

	def buildPage(self, subtabNameHack=False):
		super(Page, self).buildPage(subtabNameHack)
		if self.GUI.isSubTab():
			self._buildInfoStrip()

	def reloadGridFromPage(self, *args, **kwargs):
		if self.GUI.isSubTab():
			entities = self._parentPage._pageSelectedEntities()
			if qshot.DEV and hasattr(self, '_currentEntitiesHack'):
				if sorted([x['code'] for x in self._currentEntitiesHack]) != sorted([x['code'] for x in entities]):
					qshot.RAISE_HELL('asldjfsdjkfjsdkjfksjdajfksjdf')
			self.loadSubtab(entities)
		else:
			self.loadManager.gigaLoad(*args, **kwargs)

	def loadSubtab(self, entities, *x, **xx):
		toolbarFilters = self.toolBar.getFilters()

		render_scratch.loadSubTab(self, entities,
		                          arnold_only=toolbarFilters['arnold_only'],
		                          last_7_days=toolbarFilters['last_7_days'],
		                          exclude_preview=toolbarFilters['exclude_preview'],
		                          exclude_failed=toolbarFilters['exclude_failed'],
		                          limit_shots=toolbarFilters['limit_shots_value'] if toolbarFilters['limit_shots'] else 0)
		self._current_filters = entities
		if self.GUI.isSubTab():
			self._updateInfoStrip()

	def _command_delegator(self, what, args):
		entities = self._pageSelectedEntities()
		ids = [x['id'] for x in entities]

		if what==c.qube_open_sourcedir:
			render_actions.open_dir('sourcepath', ids, self.widget)

		elif what==c.qube_open_destdir:
			render_actions.open_dir('destpath', ids, self.widget)

		elif what==c.qube_play:
			render_actions.play(ids, self.widget)

		elif what in (c.qube_assprobe, c.qube_assprobe_copy):
			render_actions.assprobe(ids, copy_files=what==c.qube_assprobe_copy)

		elif what in (c.qube_block_purge, c.qube_block_finish,
		              c.qube_unblock, c.qube_kill):
			import qshot.entities.render.qube.commands as qcmd
			result = qcmd._gui_command(what, ids, self.widget)

			if what==c.qube_block_finish and result.get('success'):
				QtGui.QMessageBox.information(self.widget, 'Qube', result['message'],
					                          QtGui.QMessageBox.Ok)
			if result.get('success') is False:
				QtGui.QMessageBox.warning(self.widget, 'Qube',
					                      'Nothing Happened',
					                      QtGui.QMessageBox.Ok)
			self.reloadGridFromPage(clear=True)

		elif what == c.qube_override_status:
			render_actions.override_status(ids, **args)
			self.reloadGridFromPage(clear=True)

		elif what=='qube_copy_to_clipboard':
			render_actions.copy_to_clipboard(jobs=entities, **args)

		else:
			super(Page, self)._command_delegator(what, args)

		##elif what=='qube_show_info':
		##	# Show dialog w host/agenda info
		##	import qshot.entities.render.qube.arnold_info as arn
		##	info = arn.main(ids[0], print_=False)
		##	text = '%s\n%s' % (info[0][1]['host_table'], info[0][1]['agendas_table'])
		##	import qshot.gui.misc as gmsc
		##	dlg = gmsc.showTextDialog(self.widget, text, 400, 800)
		##	dlg.exec_()

	def cmd_play(self, *x, **xx):
		self._command_delegator(c.qube_play, None)

	def cmd_open_dir(self, *x, **xx):
		self._command_delegator(c.qube_open_destdir, None)

	def _buildInfoStrip(self):
		self.infoStrip = QtGui.QLabel('ksdjskjdskjdksjd')
		self.GUI.page_layout.grid_mainLayout.addWidget(self.infoStrip)

	def _updateInfoStrip(self):
		text = info.StatusBarInfo('Render', self.ENTITY_LIST2, self._pageSelectedEntities())
		text = text.text()
		self.infoStrip.setText(text)

	def afterGridSelectionChangedSlot(self, gridSelectionData):
		if self.GUI.isSubTab():
			try:
				self.content._updateInfoStrip()
			except:
				self._updateInfoStrip()
		super(Page, self).afterGridSelectionChangedSlot(gridSelectionData)


class RenderTab(qshot.gui.pages.tabs.tabpanel.PagePanel):
	_widget_namex = 'RenderTab'

	def loadPanel(self, parentPageData, secretArg=''):
		if secretArg!='strutsetryne':
			qshot.RAISE_HELL('strutsetryne')
		if qshot.DEV:
			# deprecating this
			self.content._currentEntitiesHack = parentPageData
		self.content.loadSubtab(parentPageData)
		self.content._updateInfoStrip()


class VersionRenderPage(Page):
	def reloadGridFromPage(self, *args, **kwargs):
		self.loadSubtab(self._renderDialogHack)


class VersionRendersDialog(QtGui.QDialog):
	def __init__(self, parent, app, project):
		super(VersionRendersDialog, self).__init__(parent)
		lay = qtw.VBoxLayout(self)
		self.page = VersionRenderPage(self, app, project, subTab=True,
		                              objectName2018='VersionRenderPage')
		self.page.buildPage()
		self.page.sidebar

		lay.addWidget(self.page.widget)
		self.setLayout(lay)
		#self.page.CONTROLLER.setGroupingNEW('rendertype', caller='RenderPage.build')
		self.setWindowTitle('Renders')

		import qshot.icons2 as qicons
		self.setWindowIcon(qicons.apps.qube.QIcon)

	def _loadRenderDialog(self, selectedVersions):
		if not selectedVersions:
			self.page.pageGrid._clearGrid()
			self.page._renderDialogHack = []
		else:
			self.page.loadSubtab(selectedVersions)
			self.page._renderDialogHack = selectedVersions
	load = _loadRenderDialog

	def close(self):
		self.hide()