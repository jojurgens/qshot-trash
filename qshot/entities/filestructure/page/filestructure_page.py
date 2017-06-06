import qshot.gui.pages.entity_page

class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'FileStructure'
	_config_overrides = {
	    'config': {
	        'auto_load': True,
	        'has_toolbar': True,
	        'has_sidebar': False,
	        'has_subtabs': False,
	    }
	}
##	def __init__(self, parent, *args, **kwargs):
##		self.parentPage = parentPage
##		super(Page, self).__init__(parent, *args, **kwargs)

	def selectedEntities(self):
		return self._parentPageAssets_hackBang

	def entities(self):
		return self.parentPage.ENTITY_LIST2

	def load(self, assets):
		self._parentPageAssets_hackBang = assets
		import qshot.projectpaths.assetpath as assetpath
		reload(assetpath)
		paths = assetpath.get_all(assets[0]['projectname'], assets[0]['code'],
		                          flatten=True, qshot_gui_hack=True)

		pp = dict((x['code'][18:],x) for x in paths)
		# hack this daddy
		for p in paths:
			p['_entity'] = assets[0]
		self.GRID._afterLoad(paths, emit_selection_changed=True,
		                     caller='FileStructure Page.load')
		return paths

	def reloadGridFromPage(self, *args, **kwargs):
		self.load(self._parentPageAssets_hackBang)