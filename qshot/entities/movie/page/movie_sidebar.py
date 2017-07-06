import qshot
import qshot.gui.pages.sidebar as sidebar
from qshot.entities.shot.page.shot_sidebar import *
import qshot.config_tasks as config_tasks

import qshot.config as CONFIG
import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)

# Shot
class SideBar(SideBar):
	page_type = 'Movie'

	__debug = loggers.register_logger(_LOGNAME+'SideBar').debug
	__debug2 = (loggers.register_logger(_LOGNAME+'.SideBar').info \
	            if loggers.annoying_logging['SideBar'] else lambda *x: x)
	__critical = loggers.register_logger(_LOGNAME+'SideBar').critical
	__signal = loggers.register_logger(_LOGNAME+'SideBar.signals').warn


	def add_items(self, seqlist_height=120):
		self.__debug2('')
		ADD = self.accordion_widget.addItem

		self._settings = self.get_saved_settings()

		from qshot.lib.dicts import odict
		self.boxes = odict()

		self.boxes.seqlist = ('seqlist', 'Sequence')
		self._add_box('seqlist', 'Sequence')

		steps3 = config_tasks.get_steps3('Shot', self.config_page['projectname'], playable=True)
		if self.config_page['project']['code'] == 'solan2':
			steps3 = [(st.name, st.icon) for st in steps3 if st.code in ('animatic','shoot','comp')]
		else:
			steps3 = [(st.name, st.icon) for st in steps3]

		self.boxes['step'] = Box_Step(self, 'step',
		                              self._WIDGETNAMEX+'/box/step',
		                              steps3, 24*len(steps3))
		self.accordions['step'] = ADD('step', 'Step', self.boxes['step'], False)



		statuses = config_tasks.get_statuses('Movie', '')
		statuses = [(st.name, st.icon) for st in statuses]

		self.boxes['status'] = Box_Status(self, 'status',
		                                  self._WIDGETNAMEX+'/box/status',
		                                  statuses, 90)
		self.accordions['status'] = ADD('status', 'Status', self.boxes['status'], False)

##		for name in ('step','status'):#, 'status'):
##			self.boxes[name].listWidget.signal_selection_changed.connect(
##			    self._emit_filters_changed)
##			self.accordions[name].clear_selection.connect(
##			    self.boxes[name].listWidget.clearSelection)


	def get_filters(self, caller='?'):
		filters = self.get_standard_filters(caller)
		if filters.pop('custom_search_filter', None):
			return filters
		def make_condition(clauses):
			if clauses:
				return {
				    'operator': 'all',
				    'uid': 'shutup',
				    'hello': '30e3j30-'+str(self),
				    'conditions':  clauses}
			return {}

		_project_id = self.config_page['project']['id']
		condition_groups = [make_condition([
		                       ['project_id','is',[_project_id]]])]

		sequences = self.boxes['seqlist'].content.selected_entities()
		sequences = [x['code'] for x in sequences]
		if sequences:
			condition_groups.append(
			    make_condition([['seqname', 'is', sequences]]))

		statuses = self.boxes['status'].get_selected()
		if statuses:
			condition_groups.append(
			    make_condition([['status','is',statuses]]))

		steps = self.boxes['step'].get_selected()
		if steps:
			condition_groups.append(
			    make_condition([['step','is',steps]]))

		filters = {}
		if condition_groups:
			filters['conditions'] = make_condition(condition_groups)
		return filters



class Box_Status(sidebar.FilterBox):
	def get_selected(self):
		statuses = self.listWidget.selectedItems()
		statuses = [config_tasks.STATUSES.get(x.text()) for x in statuses]
		statuses = [x.code for x in statuses]
		return statuses


class Box_Step(sidebar.FilterBox):
	def get_selected(self):
		slected = self.listWidget.selectedItems()
		return  [x.text() for x in slected]

if __name__ == '__main__':
	sidebar._demo(SideBar, {'projectname': 'solan2',
	                        'project': {'code':'solan2','id':409},
	                        'name':'solan2',
	                        'page_type':'Shot'},
	              )