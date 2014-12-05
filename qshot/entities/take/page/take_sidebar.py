# -*- coding: utf-8 -*-

import qshot.loggers
_LOGNAME = qshot.loggers.get_logname(__file__)

import qshot.entities.shot.page.shot_sidebar as shot_sidebar
import qshot.config_tasks as cnf_tasks
import qshot.gui.pages.sidebar as sidebar

class SideBar(shot_sidebar.SideBar):
	page_type = 'Take'

	__debug2 = qshot.loggers.register_logger(_LOGNAME+'SideBar').debug
	__critical = qshot.loggers.register_logger(_LOGNAME+'SideBar').critical


	def add_items(self, seqlist_height=120):
		# very ugly code: gonna refactor this, baby
		self.__debug2('')
##		if self.config_page['projectname'] in ('pelle1', 'pelle2','solan', 'solan2', 'knerten2',
##		                                       'knerten3','kurt','kutoppen','knutsen'):
		seqlist_height = 250

		ADD = self.accordion_widget.addItem
		boxes, accordions = self.boxes, self.accordions

		boxes['seqlist'] = shot_sidebar.Box_SeqList(self, self.page_type,
		                                            self._projectname,
		                                            config_page = self.config_page,
		                                            height=seqlist_height)
		accordions['seqlist'] = ADD('seqlist', 'Sequence', boxes['seqlist'], False)

		accordions['seqlist'].clear_selection.connect(
	            lambda: boxes['seqlist'].content.clear_selection())

		self.boxes['seqlist'].content.entitylist_selection_changed.connect(
		                                             self._emit_filters_changed)


# Step
		steps3 = cnf_tasks.get_statuses('Take', 'solan2')
		steps3 = [(st.name, st.icon) for st in steps3]

		self.boxes['status'] = sidebar.FilterBox(self, 'status',
		                                       self._WIDGETNAMEX+'/box/status',
		                                       steps3, 130) # used to be 90, with less steps on none-knutsen

		acc = ADD('status', 'Status', self.boxes['status'], False)
		self.accordions['status'] = acc

		for name in ('status',):#, 'status'):
			self.boxes[name].listWidget.signal_selection_changed.connect(
				self._emit_filters_changed)
			self.accordions[name].clear_selection.connect(
				self.boxes[name].listWidget.clearSelection)



	def get_filters(self):
		self.__critical('get database filters from sidebar')
		filters = {}
		sequences = self.boxes['seqlist'].content.selected_entities()
		sequences = [x['code'] for x in sequences]
		if sequences:
			filters['fancyfilters'] = [['seqname', 'is', sequences],
			                           ['project_id', 'is', self.config_page['project']['id']]]
		filters['text_search'] = self.SEARCH_FIELD_UGLY_HACK.text()

		steps = self.boxes['status'].listWidget.selectedItems()
		steps = [x.text().lower() for x in steps]
		if steps:
			filters['fancyfilters'].append(['status','is',steps])

		return filters
