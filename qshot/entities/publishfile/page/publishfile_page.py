from qshot.qt import QtGui,QtCore,Qt
import qshot.api as api
import qshot.gui.pages.entity_page
import publishfile_scratch as scratch
from qshot._config._default_projects import DEFAULT_PROJECTS

class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'PublishFile'
	_config_overrides = {
	    'config': {
	        'auto_load': True,
	        'has_toolbar': True,
	        'has_sidebar': False,
	        'has_subtabs': False,
	        'gridConfig': {
	            'thumbnailRatio': 1.77777777
	        }
	    }
	}
	def __init__(self, parent, *args, **kwargs):
		super(Page, self).__init__(parent, *args, **kwargs)

	"""
	SELECT * ProjectFile.code AS ProjectFile_code, ProjectFile.created_by_str ...
	FROM ProjectFile, x_Asset_ProjectFile
	WHERE 1 = x_Asset_ProjectFile.Asset_id
	  AND ProjectFile.id = x_Asset_ProjectFile.ProjectFile_id;
	"""
	def load(self, parentEntity):
		#reload(scratch)
		filters = self.toolBar.getFilters()

		def scratch_load(parent_entity, load_all=False, loadWhat='latest_workFiles'):
			from qshot.sql.model import Asset, ProjectFile
			def get_latest_files(files):
				filedict = {}
				for f in files:
					key = f['name'].split('-v')[0]
					filedict.setdefault(key, [])
					filedict[key].append(f)
				ffiles = [x[-1] for x in filedict.values()]
				return ffiles

			asset = Asset.find(Asset.id==parent_entity['id'])[0]

			all_files = [x.__dict__ for x in asset.project_files]
			all_files = sorted(all_files, key=lambda x: x['name'])

			[x.__setitem__('entity_type', 'ProjectFile') for x in all_files]
			[(x.pop('DATA'), x.pop('ID'), x.pop('_sa_instance_state')) for x in all_files]

			files_by_category = {}
			for f in all_files:
				files_by_category.setdefault(f['category'], [])
				files_by_category[f['category']].append(f)

			if loadWhat ==  'all_workFiles':
				files = [f for f in files_by_category['workfile']]
			elif loadWhat == 'latest_workFiles':
				files = get_latest_files(files_by_category['workfile'])
			return files

		files = scratch_load(parentEntity, **filters)
		for i, f in enumerate(files):
			files[i] = api.Entity(f)


		self.GRID._afterLoad(files, emit_selection_changed=True,
		                     caller='FileStructure Page.load')




def standalone(parent, config_global):
	if not config_global:
		from qshot.gui.main_config import Config
		config_global = Config(parent)

	page = Page(parent,
                app_id = ('qScripts', 'PublishFilePage'),
                project = DEFAULT_PROJECTS['no_project'],
                projectname = DEFAULT_PROJECTS['no_project']['code'],
                config_global = config_global)
	page.build()
##	page.toolBar.view_buttons.hide()
##	page.toolBar.view_buttons.ALWAYS_HIDE_HACK = True
##	page.toolBar.view_buttons_menuButton.hide()
##	page.toolBar.view_buttons_menuButton.ALWAYS_HIDE_HACK = True
	return page


if __name__=='__main__':
	app = QtGui.QApplication([])
	page = standalone(None, None)
	page.GRID.view().show()
	page.widget.show()
	app.exec_()
