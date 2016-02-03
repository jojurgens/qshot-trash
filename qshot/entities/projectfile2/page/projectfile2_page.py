import qshot.entities.publishfile.page.publishfile_page as page


class Page(page.Page):
	page_type = 'ProjectFile2'
	_config_overrides = {
	    'config': {
	        'auto_load': True,
	        'has_toolbar': True,
	        'has_sidebar': False,
	        'has_subtabs': False,
	        'gridConfig': {
	            'thumbnailRatio': 1.77777777,
	            'hello_0': 'KAKAKAK'
	        }
	    }
	}
	def __init__(self, parent, *args, **kwargs):
		super(Page, self).__init__(parent, *args, **kwargs)

	def build(self):
		super(Page, self).build()
		self.toolBar.hide()

	def load(self, parentEntity):
		return
		reload(scratch)
		filters = self.toolBar.getFilters()
		files = scratch.load(parentEntity, **filters)
		self.GRID._afterLoad(files, emit_selection_changed=True,
		                     caller='FileStructure Page.load')