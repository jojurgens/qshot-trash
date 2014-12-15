from qshot.entities.shot.page.shot_sidebar import *
import qshot.config_tasks as cnf_tasks

import qshot.config as CONFIG
_LOGNAME = qshot.loggers.get_logname(__file__)

# Shot
class SideBar(SideBar):
	page_type = 'Movie'

	__debug = qshot.loggers.register_logger(_LOGNAME+'SideBar').debug
	__debug2 = qshot.loggers.register_logger(_LOGNAME+'SideBar').debug
	__critical = qshot.loggers.register_logger(_LOGNAME+'SideBar').critical
	__signal = qshot.loggers.register_logger(_LOGNAME+'SideBar.signals').warn


	def add_items(self, seqlist_height=120):
		self.__debug2('')

		self._settings = self.get_saved_settings()

		from qshot.lib.dicts import odict
		self.boxes = odict()

		self.boxes.seqlist = ('seqlist', 'Sequence')
		self._add_box('seqlist', 'Sequence')

		steps3 = cnf_tasks.get_steps3('Shot', self.config_page['projectname'], playable=True)
		if self.config_page['project']['code'] == 'solan2':
			steps3 = [(st.name, st.icon) for st in steps3 if st.code in ('animatic','shoot','comp')]
		else:
			steps3 = [(st.name, st.icon) for st in steps3]

		self.boxes['step'] = Box_Step(self, 'step',
		                              self._WIDGETNAMEX+'/box/step',
		                              steps3, 24*len(steps3))
		self.accordions['step'] = \
		    self.accordion_widget.addItem('step', 'Step', self.boxes['step'], False)

		self.boxes['step'].listWidget.signal_selection_changed.connect(
				self._emit_filters_changed)
		self.accordions['step'].clear_selection.connect(
		    self.boxes['step'].listWidget.clearSelection)




	def get_filters(self):
		self.__critical('get database filters from sidebar')
		def make_condition(clauses):
			if clauses:
				return {
				    'operator': 'all',
				    'uid': 'shutup',
				    'what': 'take_sidebar.SideBar',
				    'conditions':  clauses}
			return {}

		_project_id = self.config_page['project']['id']
		condition_groups = [make_condition([
		                           ['project_id','is',[_project_id]]])]
		# ['status', 'is_not', ['planned']]

		sequences = self.boxes['seqlist'].content.selected_entities()
		sequences = [x['code'] for x in sequences]
		if sequences:
			condition_groups.append(
			    make_condition([['seqname', 'is', sequences]]))

##		statuses = self.boxes['status'].get_selected()
##		if statuses:
##			condition_groups.append(
##			    make_condition([['status','is',statuses]]))
##			#main_conditions['conditions'].append(['status','is',statuses])
##
		steps = self.boxes['step'].get_selected()
		if steps:
			condition_groups.append(
			    make_condition([['step','is',steps]]))
			#main_conditions['conditions'].append(['layer','is',layers])
##
##
##		shoot = self.boxes['shoot'].get_filters()
##		if shoot:
##			condition_groups.append(shoot)
##
##		camera = self.boxes['camera'].get_filters()
##		if camera:
##			condition_groups.append(camera)
##
		filters = {}
##		text_search = self.SEARCH_FIELD_UGLY_HACK.text()
##		if text_search:
##			filters['text_search'] = text_search
##			#['project_id', 'is', self.config_page['project']['id']]
		if condition_groups:
			filters['conditions'] = make_condition(condition_groups)

##		import pprint
##		print pprint.pformat(filters)
		return filters




class Box_Step(sidebar.FilterBox):
	def get_selected(self):
		slected = self.listWidget.selectedItems()
		return  [x.text() for x in slected]