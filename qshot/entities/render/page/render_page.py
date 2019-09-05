from qshot.qt import QtGui,QtCore, Qt
from qshot import constants as c
import qshot.gui.pages.entity_page
import qshot.gui.pages.entity_tabs
import qshot.entities.render.page.render_menu as render_menu
#import qshot.entities.render.page.scratch as render_scratch
#import qshot.entities.render.render_actions as render_actions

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
		    'has_subtabs': True,
		}
	}
	def __init__(self, *args, **kwargs):
		super(Page, self).__init__(*args, **kwargs)

	def loadSubtab(self, entities, *x, **xx):
		return
		toolbarFilters = self.toolBar.getFilters()

		render_scratch.loadSubTab(self, entities,
		                          arnold_only=toolbarFilters['arnold_only'],
		                          last_7_days=toolbarFilters['last_7_days'],
		                          limit_shots=toolbarFilters['limit_shots_value'] if toolbarFilters['limit_shots'] else 0)
		self._current_filters = entities

	def load(self, filters, *args, **kwargs):
		return
		filters = self.sidebar.get_filters(resolveShots=True)
		if filters:
			render_scratch.loadMainRenderPage(self, filters)
		else:
			self.clear()

	def reloadGrid(self, **kwargs):
		return
		if self.isSubTab():
			self.loadSubtab(self._currentEntitiesHack)
		else:
			self.load(self._current_filters, force=True, **kwargs)


	def _command_delegator(self, what, args):
		return
		import qshot.programs.qube.commands as qcmd
		entities = self.selectedEntities()
		ids = [x['id'] for x in entities]

		if what==c.qube_open_sourcedir:
			render_actions.open_dir('sourcepath', ids[0], self.widget)

		elif what==c.qube_open_destdir:
			render_actions.open_dir('destpath', ids[0], self.widget)

		elif what==c.qube_play:
			render_actions.play(ids, self.widget)

		elif what in (c.qube_assprobe, c.qube_assprobe_copy):
			render_actions.assprobe(ids, copy_files=what==c.qube_assprobe_copy)

		elif what in (c.qube_block_purge, c.qube_block_finish,
		              c.qube_unblock, c.qube_kill):
			result = qcmd._gui_command(what, ids, self.widget)

			if what==c.qube_block_finish and result.get('success'):
				QtGui.QMessageBox.information(self.widget, 'Qube', result['message'],
					                          QtGui.QMessageBox.Ok)
			if result.get('success') is False:
				QtGui.QMessageBox.warning(self.widget, 'Qube',
					                      'Nothing Happened',
					                      QtGui.QMessageBox.Ok)
			self.reloadGrid(clear=True)

		elif what == c.qube_override_status:
			render_actions.override_status(ids, **args)
			self.reloadGrid(clear=True)

		elif what=='qube_copy_to_clipboard':
			render_actions.copy_to_clipboard(jobs=entities, **args)

		else:
			super(Page, self)._command_delegator(what, args)

		##elif what=='qube_show_info':
		##	# Show dialog w host/agenda info
		##	import qshot.programs.qube.arnold_info as arn
		##	info = arn.main(ids[0], print_=False)
		##	text = '%s\n%s' % (info[0][1]['host_table'], info[0][1]['agendas_table'])
		##	import qshot.gui.misc as gmsc
		##	dlg = gmsc.showTextDialog(self.widget, text, 400, 800)
		##	dlg.exec_()

	def cmd_play(self, *x, **xx):
		self._command_delegator(c.qube_play, None)

	def cmd_open_dir(self, *x, **xx):
		self._command_delegator(c.qube_open_destdir, None)



class RenderTab(qshot.gui.pages.entity_tabs.EntityTab):
	_widget_namex = 'RenderTab'

	def __init__(self, parent, config_page, _WIDGETNAMEX2='', **swallow):
		self._WIDGETNAMEX = _WIDGETNAMEX2 or parent._WIDGETNAMEX + '/LinkedTakesTab'
		super(RenderTab, self).__init__(parent, 'Render', config_page,
				                        initialView='gridView',
				                        #grouping_NEW_CONFIG = 'type',
				                        toolbar_module = None,)

##	def build(self, *args, **kwargs):
##		super(RenderTab, self).build(*args, **kwargs)
##		self.content.CONTROLLER.setGroupingNEW('rendertype', caller='RenderPage.build')


	def load(self, entities, *x, **xx):
		return
		self.content._currentEntitiesHack = entities
		self.content.loadSubtab(entities)
		#self.currentlyLoadedShit = assets
		#asses = [{'id':x['id'],'entity_type':x['entity_type'],'code':x['code'],
		#          'projectname': x['projectname']} for x in assets]
		#paths = self.content.load(asses)
		## bug 2015-03-06 show correct projectdir from db
		#if paths:
		#	ppaths = sorted([x['code'] for x in paths])
		#	self.audioFileView.setRoot(ppaths[0])

class AudioFileView(QtGui.QWidget):
	pass