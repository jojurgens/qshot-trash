from qshot.qt import QtGui,QtCore,Qt
import qshot.api as api
import qshot.gui.pages.entity_page
import projectfile_scratch as scratch
from qshot.config import default_projects

import qshot.apps.published.load as load
import projectfile_columns
import projectfile_entity_tabs
import projectfile_menu
import projectfile_toolbar
import projectfile_scratch
import qshot.apps.published.load as load

class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'PublishFile'
	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': projectfile_menu.ViewContextMenu,
	        'GridContextMenuX_module': projectfile_menu,
	        'columns': projectfile_columns,
	        'entity_tabs': projectfile_entity_tabs,
	        'toolbar': projectfile_toolbar,
	    },
	    'config': {
	        'auto_load': True,
	        'has_toolbar': True,
	        'has_sidebar': False,
	        'has_right_sidebar': True,
	        'has_notes': False,
	        'has_subtabs': True,
	        'gridConfig': {
	            'enableDragXXX': 123,
	            'acceptDropXXX': 123,
	            'thumbnailRatio': 1.77777777,
	            'hello_0': 'Page._config_overrides'

	        }
	    }
	}
	def __init__(self, parent, APPX, *args, **kwargs):
		super(Page, self).__init__(parent, APPX, *args, **kwargs)

	def load(self, parentEntities, context, selectFirstRow=True,
	         emit_selection_changed=True):
		self._loadArguments_hack = (parentEntities, context)

		filters = self.toolBar.getFilters()
		# filter hack @9e4901
		# Simplify entity data so that it only contains what is needed.
		# Not really necessary, but makes debugging easier
		data = []
		for ent in parentEntities:
			entry = {}
			data.append(entry)
			for k in ('id','code','type','type','entity_type',
			          'project', 'path_root', 'path_ref'):
				entry[k] = ent.get(k)
			print entry

		files = load.load_filelist(self, data, context,
		                           filters=filters)

		#self.GRID.LOADER._beforeLoad(maintain_selection=True)
		self.GRID.LOADER._afterLoad(files,
		                            emit_selection_changed = not selectFirstRow,
		                            caller = 'publishfile_page.Page.load')


		# Select first, unless a previously saved selection has already been applied
		if selectFirstRow and not self.GRID.CONTROLLER.selectedItems():
			v = self.GRID.view()
			v.selectRows(0)

	def reloadGridFromPage(self, highlight=None, caller='', busyCursor='NOT IMPLEMENTED'):
		if not isinstance(caller, basestring):
			raise TypeError('caller')
		if highlight and not isinstance(highlight, int):
			raise TypeError('highlight')
		selectedCodes = [x['code'] for x in self.selectedEntities()]
		parentEntity, context = self._loadArguments_hack
		self.load(parentEntity, context, selectFirstRow=False)
		self.CONTROLLER.viewManager\
	        .selectRowsByKey('code', selectedCodes,
	                         blockSignals=False, highlight=highlight)

	def signal_from_subtab_2019(self, what, args):
		print what, args
		self._command_delegator(what, args)

	def _command_delegator(self, operation, args):
		# cheap hack, should use signals and fanciness
		if 'entities' not in args:
			args['entities'] = self.selectedEntities()
		args['page'] = self
		self.appx.execute_command(operation, args)


	def _on_received_drop(self, view, cell, dropped):
		if cell is None:
			self
		rowdata = cell._rowSourceData
		ctx = self.appx.context
		ctx.entity['id'] == rowdata['id']
		if ctx.step != rowdata['step']:
			self.GRID.CONTROLLER.viewManager.currentView.clearSelection(blockSignals=True)
			self.appx.set_context(rowdata)
		if dropped[0].startswith('qshot_drag'):
			# Hack: drop from ExplorerWidget contains custom text to facilitate dropping to Maya
			x, entity_type, operation, args, entries = dropped[0].split('|')
			entries = eval(entries)
			dropped = [x['path'] for x in entries]
		#self.appx.cmd.register_custom_file(files=dropped)

		self.appx.execute_command('register_custom_file', {'files':dropped})



##	def _command_dele gator2(self, what, args=None):
##		self.appx.execute_command(what, args)




def standalone(parent, config_global, config_page=None, gridConfig=None, app_id=None):
	if not config_global:
		from qshot.gui.main_config import Config
		config_global = Config(parent)

	page = Page(parent,
                app_id = app_id or ('qScripts', 'PublishFilePage'),
                project = default_projects['no_project'],
                projectname = default_projects['no_project']['code'],
	            #config_page = {'hello': 'publishfile_page.standalone()'},
                config_global = config_global,
                gridConfig = {'tiss': 'promp'})
	page.build()
##	page.toolBar.view_buttons.hide()
##	page.toolBar.view_buttons.ALWAYS_HIDE_HACK = True
##	page.toolBar.view_buttons_menuButton.hide()
##	page.toolBar.view_buttons_menuButton.ALWAYS_HIDE_HACK = True
	return page


if __name__=='__main__':
	qapp = QtGui.QApplication([])
	page = standalone(None, None)
	import qshot.qt.darkscheme as scheme
	scheme.applyScheme(page.widget)
	page.GRID.view().show()
	page.widget.show()
	page.widget.resize(900, 600)
	qapp.exec_()
