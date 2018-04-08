import qshot.gui.pages.entity_page as entity_page

class LoadManager(entity_page.LoadManager):

	def load(self, projectname, seqname):
		import qshot.programs.dragon.cuts as cuts
		cutlist = cuts.get_cutlist(projectname, seqname)
		self.page.pageGrid.LOADER.fillGrid(cutlist, emit_selection_changed=True, caller='SmCuts Page.load')

class Page(entity_page.EntityPage):
	page_type = 'Smcuts'
	_refactor_page_constructor = True
	_loadManagerClass = LoadManager

	_config_overrides = {
	    'pageConfig2017': {
	        'auto_load': True,
	        'has_subtabs': False,
	    }
	}

	def load(self, projectname, seqname):
		import qshot.programs.dragon.cuts as cuts
		cutlist = cuts.get_cutlist(projectname, seqname, use_path_cache=False)
		for cut in cutlist:
			cut.update(cut.pop('all_data'))
		self.pageGrid.LOADER.fillGrid(cutlist, emit_selection_changed=True, caller='SmCuts Page.load')
