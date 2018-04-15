import qshot
from qshot.qt import QtGui,QtCore, Qt
import qshot.gui.pages.entity_page as entity_page
import qshot.entities.render.page.render_menu as render_menu
import qshot.entities.render.page.scratch as render_scratch

from qshot.gui import getTabModule
tabmodule = getTabModule()


class LoadManager(qshot.gui.pages.entity_page.LoadManager):

	def loadManagerLoad(self, filters, *args, **kwargs):
		#filters = self.sidebar.get_filters(resolveShots=True)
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


class Page(entity_page.EntityPage):
	page_type = 'Render'
	_loadManagerClass = LoadManager
	_refactor_page_constructor = True
	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': render_menu.ViewContextMenu,
	        'GridContextMenuX_module': render_menu
	    },
	    'pageConfig2017': {
	        'has_sidebar': 290,
	        'sidebar_width': 290,
	    }
	}

	def __init__(self, *args, **kwargs):
		super(Page, self).__init__(*args, **kwargs)


	def reloadGridFromPage(self, *args, **kwargs):
		if self.gui.isSubTab():
			entities = self._parentPage.selectedEntities()
			self.loadSubtab(entities)
		else:
			self.loadManager.managerReload(*args, **kwargs)

	def loadSubtab(self, entities, *x, **xx):
		toolbarFilters = self.toolBar.getFilters()

		render_scratch.loadSubTab(self, entities,
		                          arnold_only=toolbarFilters['arnold_only'],
		                          last_7_days=toolbarFilters['last_7_days'],
		                          limit_shots=toolbarFilters['limit_shots_value'] if toolbarFilters['limit_shots'] else 0)
		self._current_filters = entities

	def _command_delegator(self, what, args):
		import qshot.programs.qube.commands as qcmd
		ids = [x['id'] for x in self.selectedEntities()]

		if what=='qube_opendir':
			found, missing = qcmd.open_outputdir(ids[:10])
			if missing:
				QtGui.QMessageBox.information(self.widget, 'Qube',
					                          'Could not find\n'+'\n'.join(missing),
					                          QtGui.QMessageBox.Ok)
		elif what=='qube_play':
			exists, missing = qcmd.play(ids)
			if missing:
				QtGui.QMessageBox.information(self.widget, 'Qube',
					                          'Could not find\n' + '\n'.join(missing),
					                          QtGui.QMessageBox.Ok)

		elif what=='qube_show_info':
			# Show dialog w host/agenda info
			import qshot.programs.qube.arnold_info as arn
			info = arn.main(ids[0], print_=False)
			text = '%s\n%s' % (info[0][1]['host_table'], info[0][1]['agendas_table'])
			import qshot.gui.misc as gmsc
			dlg = gmsc.showTextDialog(self.widget, text, 400, 800)
			dlg.exec_()

		else:
			super(Page, self)._command_delegator(what, args)


class RenderTab(qshot.gui.pages.tabs.tabpanel.PagePanel):
	_widget_namex = 'RenderTab'

	def build(self, *args, **kwargs):
		super(RenderTab, self).build(*args, **kwargs)
		self.content.CONTROLLER.setGroupingNEW('rendertype', caller='RenderPage.build')

	def loadPanel(self, entities, *x, **xx):
		self.content.loadSubtab(entities)

class AudioFileView(QtGui.QWidget):
	pass