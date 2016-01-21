import qshot.gui.pages.entity_page

class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'ProjectFiles'
	_config_overrides = {
	    'config': {
	        'auto_load': True,
	        'has_toolbar': True,
	        'has_sidebar': False,
	        'has_subtabs': False,
	    }
	}

	def load(self, assets):
		import qshot.projectpaths.assetpath as assetpath
		reload(assetpath)
		paths = assetpath.get_all(assets[0]['projectname'], assets[0]['code'],
		                          flatten=True, qshot_gui_hack=True)
		self.GRID._afterLoad(paths, emit_selection_changed=True,
		                     caller='ProjectFiles Page.load')
		return paths