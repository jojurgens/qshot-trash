from qshot import loggers
from qshot.qt import QtCore, QtGui
from qshot import constants as c
import qshot.icons2 as qicons
import qshot.gui.pages.entity_page
import qshot.gui.menus
import qshot.entities.user.form.user_form as form

class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'User'
	_log = loggers.getLogger(__name__)

	_config_overrides = {
	    c.PAGE_CLASSES: {c.QGRID_DEFAULT_MENU: qshot.gui.menus.ViewContextMenu},
	    'pageConfig2017': {
	        'has_right_sidebar': False,
	        'auto_load': True,
	        'side_tabs': [
	            ('Form', {'class': form.Form,
	                      'trf_pageType': 'Booooooo',
	                      'trf_hello': '3disw',
	                      'code': 'user',
	                      'name': 'User Info',
	                      'icon': 'shotgun.User'})]
	    }
	}

	def __init__(self, *args,**kwargs):
		super(Page, self).__init__(*args,**kwargs)

	def _init_slots_after_build(self):
		super(Page, self)._init_slots_after_build()

		self.toolBar.flt_search_text.funkyTextEditDone.connect(
		    lambda x: self.loadManager.gigaLoad(caller='toolBar.flt_search_text'))

		self.toolBar.flt_active_only.clicked[bool].connect(
		    lambda x: self.loadManager.gigaLoad(caller='toolBar.flt_active_only'))

		self.toolBar.flt_assign_tasks.clicked[bool].connect(
		    lambda x: self.loadManager.gigaLoad(caller='toolBar.flt_assign_tasks'))

		self.toolBar.flt_long_gone.clicked[bool].connect(
		    lambda x: self.loadManager.gigaLoad(caller='toolBar.flt_long_gone'))

		if hasattr(self.toolBar, 'location_all'):
			for rb in (self.toolBar.location_all,self.toolBar.location_grini,
					   self.toolBar.location_oslo,self.toolBar.location_animando):
				rb.clicked.connect(
					lambda x: self.loadManager.gigaLoad(caller='toolBar.location'))

	def getPageFilters(self, caller='?', _loadMethod=None):
		clauses = []
		text = self.toolBar.flt_search_text.text()
		if text:
			textclauses = []
			for k in ('firstname', 'lastname', 'name', 'email'):
				textclauses.append([k, 'contains', text])
			clauses.append({'conditions': textclauses, 'operator': 'any'})

		if self.toolBar.flt_active_only.isChecked():
			clauses.append(['active','is',True])

		if self.toolBar.flt_assign_tasks.isChecked():
			clauses.append(['assign_tasks','is',True])

		if hasattr(self.toolBar, 'location_grini'):
			if self.toolBar.location_grini.isChecked():
				clauses.append(['location','is','grini'])
			elif self.toolBar.location_oslo.isChecked():
				clauses.append(['location','is','oslo'])

		if not self.toolBar.flt_long_gone.isChecked():
			clauses.append(['long_gone','is_not', True])

		conditions = {'conditions': clauses, 'operator': 'all'}
		if conditions=={'conditions': [], 'operator': 'all'}:
			conditions = {}

		# Just an experiment: Don't return filters to load method. Instead pass
		# the filters on to the loadManager. This makes it possible to debug
		# the filters as part of the load method's stack. Clunky, I know, but
		# maks life easier
		if _loadMethod:
			_loadMethod(conditions, caller)
		else:
			return conditions

	def _on_selection_changed(self, rows):
		if self.sub_tabs:
			self.sub_tabs.loadVisibleTabs([r.sourcedata for r in rows]) # same as super

	def _qtTest(self):
		self._qtTest_createButton()

if __name__=='__main__':
	import qshot.application
	qshot.application.EntityWindow.user()