from qshot import constants as c
from qshot.lib.qpath import pathstr
import qshot.gui.pages.entity_page as entity_page
import qshot.gui.pages.playback
from qshot import loggers
#import qshot.entities.deadline.page.form.deadline_form
import qshot.entities.deadline.page.deadline_menu
import qshot.lib.qdead.api.readers as deadread



class DeadlineLoadManager(entity_page.LoadManager):
	_log    = loggers.getLogger(__name__+'.LoadManager')
	_logload = loggers.getLogger(loggers.EXTRA_LOGGERS_NAMES['load']+'.LoadManager')


	def gigaLoad(self, filters=None, clear=True, force=False, inject=None,
	             caller='', injectRows2018=False, **swallow):
		jobs = deadread.get_jobs(projectname=self.page.project['code'])
		jobs
		#self.page.pageGrid.LOADER.fillGrid(jobs)


class Page(entity_page.EntityPage, qshot.gui.pages.playback.PlaybackMixin):
	page_type = 'Deadline'
	#_loadManagerClass = DeadlineLoadManager

	_config_overrides = {
	    c.PAGE_CLASSES: {
	        c.QGRID_MENU: qshot.entities.deadline.page.deadline_menu.ViewContextMenu
	    },
	    'pageConfig2017': {
	        'sidebar_width': 300,
	        #'side_tabs': [
	        #    ('Form', {'class': qshot.entities.deadline.page.form.deadline_form.Form,
	        #              'trf_pageType': 'Deadline',
	        #              'trf_hello': 'f3fqf',
	        #              'code': 'version',
	        #              'name': 'Deadline Data',
	        #              'icon': 'qicons.actions.edit_document'
			#			  })]
	    },
	    'gridConfig2017': {
	        'thumbnailRatio': 1.77777777,
	        'defaultGrouping': 'Batch',
	        'gridConfig (page) hello': 989711
	    }
	}
	_log = loggers.getLogger(__name__+'.Page')

	def __init__(self, *args, **kwargs):
		super(Page, self).__init__(*args, **kwargs)
		self._renderPageDialog = None

	def runCommand(self, name, args=None):
		# New Command thing that includes entities and stuff with args and
		# auto discovers what action to run
		if name=='allVersionsToolbar':
			dateBox = self.sidebar.boxes['dates']
			dateBox.setDateRange('today')
			self.sidebar.accordions['dates'].setCollapsed(False)
		else:
			super(Page, self).runCommand(name, args)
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
		from . import scratch
		toolbarFilters = self.toolBar.getFilters()

		scratch.loadSubTab(self, entities,
						   arnold_only=toolbarFilters['arnold_only'],
						   last_7_days=toolbarFilters['last_7_days'],
						   exclude_preview=toolbarFilters['exclude_preview'],
						   exclude_failed=toolbarFilters['exclude_failed'],
						   limit_shots=toolbarFilters['limit_shots_value'] if toolbarFilters['limit_shots'] else 0)
		self._current_filters = entities
		if self.GUI.isSubTab():
			self._updateInfoStrip()

	def _command_delegator(self, what, args):
		from .. import deadline_actions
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
			#import render_page.qube.commands as qcmd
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
		##	import render_page.qube.arnold_info as arn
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

"""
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


from qshot.qt import QtGui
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
"""