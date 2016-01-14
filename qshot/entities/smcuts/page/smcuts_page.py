import qshot.gui.pages.entity_page

class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'Smcuts'
	_config_overrides = {
	    'config': {
	        'auto_load': True,
	        'has_toolbar': True,
	        'has_sidebar': False,
	        'has_subtabs': False,
	    }
	}

	def load(self, projectname, seqname):
		import qshot.programs.dragon.cuts as cuts
		reload(cuts)
		print 'reload cuts:',cuts
		cutlist = cuts.get_cutlist(projectname, seqname)
		for cut in cutlist:
			cut.update(cut.pop('all_data'))
		self.GRID._afterLoad(cutlist, emit_selection_changed=True, caller='SmCuts Page.load')