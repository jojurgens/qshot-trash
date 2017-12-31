import qshot
import qshot.gui.pages.sidebar as sidebar
import qshot.entities.shot.page.shot_sidebar as shot_sidebar
import qshot.config_tasks as config_tasks
from qshot.lib.dicts import odict
import qshot.loggers as loggers

import qshot.config as CONFIG

# Shot
class SideBar(shot_sidebar.SideBar):
	page_type = 'Movie'
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.SideBar(Movie)')


	def _addItems(self, seqlist_height=120):
		self._debug2('')
		ADD = self.gui.accordion_widget.addItem

		#self.boxes = odict()
		#self.boxes.seqlist = ('seqlist', 'Sequence')
		self.gui._add_box('seqlist', 'Sequence')

		steps3 = config_tasks.get_steps3('Shot', self.config_page['projectname'], playable=True)
		if self.config_page['project']['code'] == 'solan2':
			steps3 = [(st.name, st.icon) for st in steps3 if st.code in ('animatic','shoot','comp')]
		else:
			steps3 = [(st.name, st.icon) for st in steps3]

		self.boxes['step'] = Box_Step(self, what = 'step',
		                              objectName = self._WIDGETNAMEX+'/box/step',
		                              values = steps3,
		                              setHeightFromItemCount = True)
		self.accordions['step'] = ADD('step', 'Step', self.boxes['step'], False)



		statuses = config_tasks.get_statuses('Movie', '')
		statuses = [(st.name, st.icon) for st in statuses]

		self.boxes['status'] = Box_Status(self, what = 'status',
		                                objectName = self._WIDGETNAMEX+'/box/status',
		                                values = statuses,
		                                setHeightFromItemCount = True) # height = 90

		self.accordions['status'] = ADD('status', 'Status', self.boxes['status'], False)

##		for name in ('step','status'):#, 'status'):
##			self.boxes[name].listWidget.signal_selection_changed.connect(
##			    self._emit_filters_changed)
##			self.accordions[name].clear_selection.connect(
##			    self.boxes[name].listWidget.clearSelection)


	def getSidebarFilters(self, caller='?'):
		filters = self.get_standard_filters(caller)
		return filters
##		if filters.get('custom_search_filter', None):
##			return filters
##		def make_condition(clauses):
##			if clauses:
##				return {
##				    'operator': 'all',
##				    'uid': 'shutup',
##				    'hello': '30e3j30-'+str(self),
##				    'conditions':  clauses}
##			return {}
##
##		condition_groups = []
##
##		sequences = self.boxes['seqlist'].content.selectedEntities()
##		sequences = [x['code'] for x in sequences]
##		if sequences:
##			condition_groups.append(
##			    make_condition([['seqname', 'is', sequences]]))
##
##		statuses = self.boxes['status'].get_selected()
##		if statuses:
##			condition_groups.append(
##			    make_condition([['status','is',statuses]]))
##
##		steps = self.boxes['step'].get_selected()
##		if steps:
##			condition_groups.append(
##			    make_condition([['step','is',steps]]))
##
##		filters = {}
##		if condition_groups:
##			_project_id = self.config_page['project']['id']
##			cond = make_condition([['project_id','is',[_project_id]]])
##			condition_groups.append(cond)
##			filters['conditions'] = make_condition(condition_groups)
##		return filters



class Box_Status(sidebar.FilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_Status')

	def get_selected(self):
		statuses = self.listWidget.selectedItems()
		statuses = [config_tasks.STATUSES.get(x.text()) for x in statuses]
		statuses = [x.code for x in statuses]
		return statuses



class Box_Step(sidebar.FilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_Step')

	def get_selected(self):
		slected = self.listWidget.selectedItems()
		return  [x.text() for x in slected]

if __name__ == '__main__':
	sidebar._demo(SideBar, {'projectname': 'solan2',
	                        'project': {'code':'solan2','id':409},
	                        'name':'solan2',
	                        'page_type':'Shot'},
	              )