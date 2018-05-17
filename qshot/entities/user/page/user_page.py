from qshot.qt import QtCore, QtGui
import qshot.icons2 as qicons
import qshot.gui.pages.entity_page
import qshot.gui.menus
from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)


##class CustomTabTest(QtGui.QWidget):
##	_widget_namex = 'CustomTabTest'
##	def __init__(self, parent, APPX, **swallow):
##		super(CustomTabTest, self).__init__(parent)
##		self.appx = APPX
##		self._built = False
##
##	def showEvent(self, event):
##		if not self._built:
##			lay = QtGui.QVBoxLayout(self)
##			self.setLayout(lay)
##
##			##from qshot.qt.widgets._testing.imagelabel import ArtLabel
##			##self.content = ArtLabel(self)
##			##self.content.load(r"C:\qvisten_pipeline\qshot\icons\BigBuckBunny_640.png")
##			self.content = QtGui.QPushButton('Button')
##			lay.addWidget(self.content)
##			self._built = True
##		super(CustomTabTest, self).showEvent(event)



class Page(qshot.gui.pages.entity_page.EntityPage): # Refactor Page.__init__ @934034
	page_type = 'User'

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': qshot.gui.menus.ViewContextMenu,
	        'GridContextMenuX_module': qshot.gui.menus
	    },
	    'gridConfig2017': {
	        #'thumbnailRatio': 3.9,
	        #'defaultGrouping': 'seqname',
	        'GRIDCONFIG_HELLO': 3989392,
	        'acceptDropXXX': True
	    },
	    'pageConfig2017': {
	        'has_right_sidebar': False,
	        'auto_load': True,
##	        'side_tabs': [('CustomTabTest', {'class': CustomTabTest,
##	                                         'code': 'CustomTabTest',
##	                                         'name': 'CustomTabTest',
##	                                         'icon': qicons.actions.edit_document.QIcon,
##	                                         'args': {}})]
	    }
	}
	_refactor_page_constructor = True

	def __init__(self, *args,**kwargs):
		super(Page, self).__init__(*args,**kwargs)

	def _init_slots_after_build(self):
		super(Page, self)._init_slots_after_build()

		self.toolBar.flt_search_text.textEditedDelayed.connect(
		    lambda x: self.megaLoadFromPage(caller='toolBar.flt_search_text'))
		self.toolBar.flt_search_text.textEditedUndelayed.connect(
		    lambda x: self.megaLoadFromPage(caller='toolBar.flt_search_text'))

		self.toolBar.flt_active_only.clicked[bool].connect(
		    lambda x: self.megaLoadFromPage(caller='toolBar.flt_active_only'))

		self.toolBar.flt_assign_tasks.clicked[bool].connect(
		    lambda x: self.megaLoadFromPage(caller='toolBar.flt_assign_tasks'))

		self.toolBar.flt_long_gone.clicked[bool].connect(
		    lambda x: self.megaLoadFromPage(caller='toolBar.flt_long_gone'))

		for rb in (self.toolBar.location_all,self.toolBar.location_grini,
		           self.toolBar.location_oslo,self.toolBar.location_animando):
			rb.clicked.connect(
			    lambda x: self.megaLoadFromPage(caller='toolBar.location'))

	def megaLoadFromPage(self, filters=None, caller='', **swallow):
		if filters:
			self.loadManager.megaLoad(filters, caller=caller)
		else:
			self.getUserFilters(_loadMethod=self.loadManager.megaLoad)

	def getUserFilters(self, caller='?', _loadMethod=None):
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

		if self.toolBar.location_grini.isChecked():
			clauses.append(['location','is','grini'])
		elif self.toolBar.location_oslo.isChecked():
			clauses.append(['location','is','oslo'])

		if not self.toolBar.flt_long_gone.isChecked():
			clauses.append(['long_gone','is_not', True])

		conditions = {'conditions': clauses, 'operator': 'all'}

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

if __name__=='__main__':
	import qshot.application
	qshot.application.EntityWindow.user()