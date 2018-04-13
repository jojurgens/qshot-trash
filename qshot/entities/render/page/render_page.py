from qshot.qt import QtGui,QtCore, Qt
import qshot.gui.pages.entity_page
import qshot.gui.pages.entity_tabs
import qshot.entities.render.page.render_menu as render_menu
import qshot.entities.render.page.scratch as render_scratch

class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'Render'
	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': render_menu.ViewContextMenu,
	        'GridContextMenuX_module': render_menu
	    },
		'config': {
	        'sidebar_width': 290,
		    'auto_load': True,
		    'has_toolbar': True,
		    'has_sidebar': True,
		    'has_subtabs': False,
		}
	}
	def __init__(self, *args, **kwargs):
		super(Page, self).__init__(*args, **kwargs)

	def loadSubtab(self, entities, *x, **xx):
		toolbarFilters = self.toolBar.getFilters()

		render_scratch.loadSubTab(self, entities,
		                          arnold_only=toolbarFilters['arnold_only'],
		                          last_7_days=toolbarFilters['last_7_days'],
		                          limit_shots=toolbarFilters['limit_shots_value'] if toolbarFilters['limit_shots'] else 0)
		self._current_filters = entities

	def load(self, filters, *args, **kwargs):
		filters = self.sidebar.get_filters(resolveShots=True)
		if filters:
			render_scratch.loadMainRenderPage(self, filters)
		else:
			self.clear()


	def _command_delegator(self, what, args):
		import qshot.programs.qube.commands as qcmd
		ids = [x['id'] for x in self.selectedEntities()]

		if what=='qube_opendir':
			reload(qcmd)
			found, missing = qcmd.open_outputdir(ids[:10])
			if missing:
				QtGui.QMessageBox.information(self.widget, 'Qube',
					                          'Could not find\n'+'\n'.join(missing),
					                          QtGui.QMessageBox.Ok)
		elif what=='qube_play':
			reload(qcmd)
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




class RenderTab(qshot.gui.pages.entity_tabs.EntityTab):
	_widget_namex = 'RenderTab'

	def __init__(self, parent, config_page, _WIDGETNAMEX2='', **swallow):
		self._WIDGETNAMEX = _WIDGETNAMEX2 or parent._WIDGETNAMEX + '/LinkedTakesTab'
		super(RenderTab, self).__init__(parent, 'Render', config_page,
				                        initialView='gridView',
				                        #grouping_NEW_CONFIG = 'type',
				                        toolbar_module = None,)


	def build(self, *args, **kwargs):
		super(RenderTab, self).build(*args, **kwargs)
		self.content.CONTROLLER.setGroupingNEW('rendertype', caller='RenderPage.build')

##		self.currentlyLoadedShit = None
##
##		fileTabParent = QtGui.QWidget()
##		fileTabParentLayout = QtGui.QVBoxLayout(fileTabParent)
##		self.fileTab = QtGui.QTabWidget(self)
##		self.fileTab.setDocumentMode(False)
##
##		styleshit = """
##        QTabWidget::pane { }
##         QTabBar::tab {}
##         QTabBar::tab:selected, QTabBar::tab:hover {}"""
##
##		self.fileTab.setStyleSheet(styleshit)
##
##		fileTabParentLayout.addWidget(self.fileTab)
##		#self.sub_panel.setRoot(CONFIG.FEA TURE+'solan2/editorial/sequences/q349.8/audio/shots')
##
##		explorerPanel = QtGui.QWidget(self)
##		audioLayout = QtGui.QVBoxLayout(explorerPanel)
##		explorerPanel.setContentsMargins(0,6,6,0)
##		audioLayout.setMargin(0)
##		self.audioFileView = AudioFileView(self)
##		audioLayout.addWidget(self.audioFileView)
##
##		self.fileTab.addTab(explorerPanel, '  Explore  ')
##		self.addWidget(fileTabParent)


	def load(self, entities, *x, **xx):
		self.content.loadSubtab(entities)
		#self.currentlyLoadedShit = assets
		#asses = [{'id':x['id'],'entity_type':x['entity_type'],'code':x['code'],
		#          'projectname': x['projectname']} for x in assets]
		#paths = self.content.load(asses)
		## bug 2015-03-06 show correct projectdir from db
		#if paths:
		#	ppaths = sorted([x['code'] for x in paths])
		#	self.audioFileView.setRoot(ppaths[0])
	#
	def reloadShit(self):
		self.load(self.content._parentPageAssets_hackBang)

class AudioFileView(QtGui.QWidget):
	pass