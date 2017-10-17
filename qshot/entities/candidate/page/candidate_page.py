import time
from qshot.qt import QtCore
import qshot.gui.pages.entity_page
import qshot.sql.helpers as sqh
##import qshot.gui.pages.version.version_columnconfig as columnconfig
##import qshot.gui.pages.version.version_toolbar as version_toolbar
import qshot.loggers as loggers
from qshot.qgrid.columns import Column

from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)
_debug = register_logger(_LOGNAME).debug

class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'Candidate'
	_config_overrides = {
	    'config': {
	        'auto_load': True,
	        'has_sidebar': True,
	        'has_subtabs': False,
	        'viewLayout_box': False,
	        'viewLayout_card': False,
	        ##'gridConfig': {
	        ##    'defaultGrouping': 'location'
	       },
	}
	def __init__(self, *args,**kwargs):
		super(Page, self).__init__(*args,**kwargs)

	def _init_slots_after_build(self):
		# todo: mega clean where filters from ToolBar, Left and Right panels are set up
		# yeah man, only do here?
		super(Page, self)._init_slots_after_build()
		self.toolBar.filtersChanged.connect(self.load)

	def load(self, *x, **xx):
		filters = self.toolBar.getFilters()
		super(Page, self).load(filters)


	def get_filters(self, caller='?'):
		filters = {
		    'search_text': "self.toolBar.fil.text()",
##		    ##'active': self.toolBar.flt_active_only.isChecked(),
##		    ##'assign_tasks': self.toolBar.flt_assign_tasks.isChecked(),
##		    ##'long_gone': self.toolBar.flt_long_gone.isChecked()
		}
		return filters

	def _on_grid_selection_changed_DATA(self, view, rows):
		self.form.load(view.columns(),
		               [x['sourcedata'] for x in rows])

	def _on_selection_changed(self, rows):
		if self.sub_tabs:
			self.sub_tabs.load([r.sourcedata for r in rows]) # same as super