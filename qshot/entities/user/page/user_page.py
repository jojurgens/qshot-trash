import time
import qshot
import qshot.api as api
from qshot.qt import QtCore, QtGui
import qshot.icons2 as qicons
import qshot.gui.pages.entity_page
import qshot.sql.helpers as sqh
import qshot.api as api
import qshot.sql.model as m
import qshot.loggers as loggers
if qshot.QGRID1:
	import qshot.qgrid.columns as qgrid_columns
else:
	import qshot.qgrid2.columns as qgrid_columns

from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)
_debug = register_logger(_LOGNAME).debug



class LoadManager(qshot.gui.pages.entity_page.LoadManager):
	def load(self, filters=None, clear=True, force=False, inject=None,
	         caller='', LOAD_ID=None, MEGALOAD=None, SECRET_ARGUMENT='', **swallow):
		self._loadlog2("User>LoadManager.load() - caller: %s" % caller)
		query = api.find('User', query_name='q::user.LoadManager.load')
		assert query._raw is None
		# todo 2015-07-05: make sure this is lazy executed

		filters = filters or self.page.getUserFilters()
		if filters.get('conditions'):
			# HACKY SCHMACKY
			query._queryset.add_filter(m.User.id.in_(filters['conditions']['conditions'][0][2]))# 898989871
			#query = query.filter(m.User.id.in_(filters['conditions']['conditions'][0][2]))

		else:
			if filters.get('search_text'):# and len(filters['search_text'])>2:
				clauses, text = [], filters['search_text'].replace('*', '%')
				if len(text)<3:
					for k in ('firstname', 'lastname'):
						clauses.append(getattr(m.User, k).like('{0}%'.format(text)))
				else:
					clauses.append(m.User.name.like('%{0}%'.format(text)))
				query._queryset.add_filter(m.or_(*clauses))# 898989871

			if filters.get('active'):
				query._queryset.add_filter(m.User.active==True)# 898989871
			if filters.get('location'):
				query._queryset.add_filter(m.User.location==filters['location'])# 898989871
			if not filters.get('long_gone') and not filters.get('active'):
				query._queryset.add_filter(m.User.long_gone==False)# 898989871

		assert query._raw is None
		#query.execute(True)

		self.page.pageGrid.LOADER.fillGrid(query)


class PissPanel(QtGui.QWidget):
	_widget_namex = 'PissPanel'
	def __init__(self, parent, APPX, **swallow):
		super(PissPanel, self).__init__(parent)
		self.appx = APPX
		self._built = False

	def showEvent(self, event):
		if not self._built:
			lay = QtGui.QVBoxLayout(self)
			self.setLayout(lay)

			from qshot.qt import QtWebKit
			self.content =  QtWebKit.QWebView(self)
			self.content.setUrl(QtCore.QUrl('http://heaven.internetarchaeology.org/heaven.html#bottom'))
			lay.addWidget(self.content)
			self._built = True
		super(PissPanel, self).showEvent(event)



class Page(qshot.gui.pages.entity_page.EntityPage2): # Refactor Page.__init__ @934034
	page_type = 'User'
	_loadManagerClass = LoadManager
	_config_overrides = {
	    'pageConfig2017': {
	        'has_right_sidebar': False,
	        ##'side_tabs': [('FishFuck', {'class': PissPanel,
	        ##                            'code': 't*fishfuck',
	        ##                            'name': '^&^)_$*)(@)#',
	        ##                            'icon': qicons.actions.edit_document.QIcon,
	        ##                            'tip': 'Go fuck a duck',
	        ##                            'args': {}})]
	    },
	    'gridConfig2017': {
	        'defaultGrouping': 'location'
	    }
	}
	_refactor_page_constructor = True

	def __init__(self, *args,**kwargs):
		super(Page, self).__init__(*args,**kwargs)

	def _init_slots_after_build(self):
		# todo: mega clean where filters from ToolBar, Left and Right panels are set up
		# yeah man, only do here?
		super(Page, self)._init_slots_after_build()
		load = self.loadManager.megaLoad
		self.toolBar.flt_search_text.textEditedDelayed.connect(
		    lambda x: load(caller='toolBar.flt_search_text', load_secret='asd2d1'))
		self.toolBar.flt_search_text.textEditedUndelayed.connect(
		    lambda x: load(caller='toolBar.flt_search_text', load_secret='asd2d2'))

		self.toolBar.flt_active_only.clicked[bool].connect(
		    lambda x: load(caller='toolBar.flt_active_only', load_secret='asd2d3'))

		self.toolBar.flt_assign_tasks.clicked[bool].connect(
		    lambda x: load(caller='toolBar.flt_assign_tasks'))

		self.toolBar.flt_long_gone.clicked[bool].connect(
		    lambda x: load(caller='toolBar.flt_long_gone', load_secret='asd2d4'))

		for rb in (self.toolBar.location_all,self.toolBar.location_grini,
		           self.toolBar.location_oslo,self.toolBar.location_animando):
			rb.clicked.connect(
		    lambda x: load(caller='toolBar.location', load_secret='asd2d5'))

	def _initialLoad(self, force=False):
		# ugly, make this whole loadManager subclassing better
		return self.megaload('_initialLoad', load_secret='asd2d0')

	def megaload(self, caller, load_secret):
		filters = self.getUserFilters()
		self.loadManager.megaLoad(filters, caller=caller, load_secret=load_secret)


	def getUserFilters(self, caller='?'):
		filters = {
		    'search_text': self.toolBar.flt_search_text.text(),
		    'active': self.toolBar.flt_active_only.isChecked(),
		    'assign_tasks': self.toolBar.flt_assign_tasks.isChecked(),
		    'long_gone': (self.toolBar.flt_long_gone.isChecked()
		                  and self.toolBar.flt_long_gone.isEnabled())
		}
		if self.toolBar.location_oslo.isChecked():
			filters['location'] = 'oslo'
		elif self.toolBar.location_grini.isChecked():
			filters['location'] = 'grini'
		elif self.toolBar.location_animando.isChecked():
			filters['location'] = 'animando'
		return filters

	def _on_selection_changed(self, rows):
		if self.sub_tabs:
			self.sub_tabs.load([r.sourcedata for r in rows]) # same as super

if __name__=='__main__':
	import qshot.application
	qshot.application.EntityWindow.user()