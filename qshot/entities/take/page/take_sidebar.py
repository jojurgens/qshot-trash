# -*- coding: utf-8 -*-

import qshot.loggers
_LOGNAME = qshot.loggers.get_logname(__file__)

import qshot.sql.helpers as sqh
import qshot.entities.shot.page.shot_sidebar as shot_sidebar
import qshot.gui.pages.sidebar_seqlist as sidebar_seqlist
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

##		ADD = self.accordion_widget.addItem
##		boxes, accordions = self.boxes, self.accordions

		from qshot.lib.dicts import odict
		boboxes = odict()

		#self, parent, entity_type, projectname, what='', config_page=None



		# seqlist
##		boxes['seqlist'] = shot_sidebar.Box_SeqList(self, self.page_type,
##		                                            self._projectname,
##		                                            config_page = self.config_page,
##		                                            height=seqlist_height)
##		accordions['seqlist'] = ADD('seqlist', 'Sequence', boxes['seqlist'], False)

		boboxes.seqlist = self._addBoxEntry('seqlist', 'Sequence', seqlist_height,
		                                    sidebar_seqlist.Box_SeqList)

		# layers
##		self.boxes['layer'] = Box_Layer(self, 'layer',
##		                                       self._WIDGETNAMEX+'/box/layer',
##		                                       layers, 100)
##		self.accordions['layer'] = ADD('layer', 'Layer', self.boxes['layer'], False)
		values = [(x,None) for x in ['anim1','anim2','clean1','bg1','fg1']]
		boboxes.layer = self._addBoxEntry('layer', 'Layer', 100, Box_Layer,
		                              values = values)


		# status
##		self.boxes['status'] = Box_Status(self, 'status',
##		                                  self._WIDGETNAMEX+'/box/status',
##		                                  statuses, 150) # used to be 90, with less steps on none-knutsen
##
##		self.accordions['status'] = ADD('status', 'Status', self.boxes['status'], False)
		values = cnf_tasks.get_statuses('Take', 'solan2')
		values = [(st.name, st.icon) for st in values]
		boboxes.status = self._addBoxEntry('status', 'Status', 150, Box_Status,
		                               values = values)

		# shoot##		self.boxes['shoot'] = Box_Shoot(self, 'Take', 'solan2')
##		self.accordions['shoot'] = ADD('shoot', 'Shoot',
##		                              self.boxes['shoot'], True)
		boboxes.shoot = self._addBoxEntry('shoot', 'Shoot', None, Box_Shoot)

##		self.boxes['camera'] = Box_Camera(self, 'Take', 'solan2')
##		self.accordions['camera'] = ADD('camera', 'Camera',
##		                              self.boxes['camera'], True)
		boboxes.camera = self._addBoxEntry('camera', 'Camera', None, Box_Camera)

		box_order = self._settings.get('box_order', [])# or boxes.keys()
		if len(box_order) != len(boboxes):
			box_order = boboxes.keys()

		for code in box_order:
			if code in boboxes:
				config = boboxes[code].copy()
				class_ = config.pop('class_')
				box = class_(**config)
				self._addBoxWidget(config['code'], config['label'], box)

##		for code, box in self.boxes.items():
##			self.accordions[code].clear_selection.connect(
##				lambda b=box: b.clear_selection())

##		self.boxes['seqlist'].content.entitylist_selection_changed.connect(
##		                                             self._emit_filters_changed)


	def _addBoxEntry(self, code, label, height, class_, **kwargs):
		standard_args = {'parent': self,
	                     'entity_type': self.page_type,
	                     'projectname': self._projectname,
	                     'config_page': self.config_page}
		for k,v in standard_args.items():
			if k not in kwargs:
				kwargs[k] = v
		kwargs['code'] = code
		kwargs['label'] = label
		kwargs['height'] = height
		kwargs['class_'] = class_
		kwargs['name'] = self._WIDGETNAMEX+'/box/'+code
		return kwargs


	def _addBoxWidget(self, code, label, box):
		collapsed = self._settings.get('collapse',{}).get(code)
		if collapsed is None:
			# default collapse some boxes
			collapsed = code in ('shoot','camera')

		if self.config_page['project']['code']=='solan2'\
		   and code=='tasks' and collapsed is None:
			collapsed = True

		self.boxes[code] = box
		self.accordions[code] = \
		    self.accordion_widget.addItem(code, label, box, collapsed)
##		print '>>>>>>>>',code,box
		box.signal_box_changed_2015.connect(
		    lambda *x: self._emit_filters_changed(*x))
		self.accordions[code].clear_selection.connect(
				lambda b=box: b.clear_selection(False))
		#if hasattr(box, 'content') and hasattr(box.content, 'clear_selection')





##		accordions['seqlist'].clear_selection.connect(
##	            lambda: boxes['seqlist'].content.clear_selection())
##
##		self.boxes['seqlist'].content.entitylist_selection_changed.connect(
##		                                             self._emit_filters_changed)
##
##
##
##
####		svega = QtGui.QWidget(self)
####		layout = QtGui.QHBoxLayout(svega)
####		layout.addWidget(self.boxes['layer'])
####		layout.addWidget(self.boxes['status'])
####		self.accordions['status'] = ADD('status+layer', 'Status/Layer',
####		                                svega, False)
##
##		for name in ('status','layer'):#, 'status'):
##			self.boxes[name].listWidget.signal_selection_changed.connect(
##				self._emit_filters_changed)
##			self.accordions[name].clear_selection.connect(
##				self.boxes[name].listWidget.clearSelection)
##
##		for name in ('shoot', 'camera'):
##			self.boxes[name].signal_box2_changed.connect(self._emit_filters_changed)
##			self.accordions[name].clear_selection.connect(self.boxes[name].clear_selection)


	def get_filters(self, called_from='?'):
		filters = self.get_standard_filters(called_from)
		if filters.pop('custom_search_filter', None):
			return filters

		def make_condition(clauses):
			if clauses:
				return {
				    'operator': 'all',
				    'uid': 'shutup',
				    'hello': '2fo2-'+str(self),
				    'conditions':  clauses}
			return {}

		_project_id = self.config_page['project']['id']
		condition_groups = [make_condition([
		                           ['project_id','is',[_project_id]],
		                           ['status', 'is_not', ['planned']]])]

		sequences = self.boxes['seqlist'].content.selected_entities()
		sequences = [x['code'] for x in sequences]
		if sequences:
			condition_groups.append(
			    make_condition([['seqname', 'is', sequences]]))

		statuses = self.boxes['status'].get_selected()
		if statuses:
			condition_groups.append(
			    make_condition([['status','is',statuses]]))
			#main_conditions['conditions'].append(['status','is',statuses])

		layers = self.boxes['layer'].get_selected()
		if layers:
			condition_groups.append(
			    make_condition([['layer','is',layers]]))
			#main_conditions['conditions'].append(['layer','is',layers])


		shoot = self.boxes['shoot'].get_filters('SideBar.get_filters')
		if shoot:
			condition_groups.append(shoot)

		camera = self.boxes['camera'].get_filters('SideBar.get_filters')
		if camera:
			condition_groups.append(camera)

		filters = {}
		text_search = self.SEARCH_FIELD_UGLY_HACK.text()
		if text_search:
			filters['text_search'] = text_search
			#['project_id', 'is', self.config_page['project']['id']]
		if condition_groups:
			filters['conditions'] = make_condition(condition_groups)

		return filters

##	def apply_sidebar_settings(self):
##		super(SideBar, self).apply_sidebar_settings()
##		print 'no settings haha'
##		for name in ('shoot', 'camera'):
##			self.boxes[name].apply_settings()


class Box_Status(sidebar.FilterBox):
	def get_selected(self):
		statuses = self.listWidget.selectedItems()
		statuses = [cnf_tasks.STATUSES.get(x.text()) for x in statuses]
		statuses = [x.code for x in statuses]
		for i, x in enumerate(statuses):
			# wrong status name hack 2014-12-05
			if x == 'Omit':
				statuses[i] = 'omt'
			if x == 'shoot_done':
				statuses[i] = 'Shoot Done'
		return statuses

class Box_Layer(sidebar.FilterBox):
	def get_selected(self):
		slected = self.listWidget.selectedItems()
		return  [x.text() for x in slected]


class Box_Shoot(shot_sidebar.Box_FilterRows):
	_settings_name = 'Solane/Take.shoot'
	def entries(self):
		weeks = [str(i) for i in range(1, 20)]
		weeks.append('666')
		entries = [
		    #('list', 'shoot_week',  'Shoot Week',   map(str, weeks)),
		    ['main',        'Main Take',    ['is','is_not'], ['yes','no']],
		    ['machine',     'Machine',      ['is','is_not'], ['Smunit%02d'%i for i in range(1, 16)]],
		    ['moved',       'Moved',        ['is','is_not'], ['yes','no']],
		    ['local_purged','Loc. Purged',  ['is','is_not'], ['yes','no']]]
		return self._add_any_none_to_entries(entries)


	def build(self):
		super(Box_Shoot, self).build()
		for entry in self.entries():
			self._buildComboWidget(*entry)


class Box_Camera(shot_sidebar.Box_FilterRows):
	_settings_name = 'Solane/Take.camera'

	def entries(self):
		import qshot.programs.dragon.config as take_config
		lens = sqh.execute("SELECT lens FROM Take WHERE projectname='solan2' "
		                     "AND retired = 0 GROUP BY lens ORDER BY lens")
		lens = [x['lens'] for x in lens]

		aperture = sqh.execute("SELECT aperture FROM Take WHERE projectname='solan2' "
		                       "AND retired = 0 and aperture!='' and aperture is not null "
		                       "GROUP BY aperture ORDER BY aperture")
		aperture = map(str, sorted(map(float, [x['aperture'] for x in aperture])))
		entries = [
		    ['lighting_camera', 'DOP',     ['is','is_not'], ['Janne', 'Morten.S']],
		    ['camera',          'Camera',  ['is','is_not'], ['%02d - Canon 7d' % i for i in range(2, 18)]],
		    ['lens',            'Lens',    ['is','is_not'], lens],
		    ['aperture',        'Aperture',['is','is_not'], aperture],
		    ['shutter',         'Shutter', ['is','is_not'], take_config.SHUTTER]]
		return self._add_any_none_to_entries(entries)

	def build(self):
		super(Box_Camera, self).build()
		for entry in self.entries():
			self._buildComboWidget(*entry)


if __name__ == '__main__':
	sidebar._demo(SideBar, {'projectname': 'solan2',
	                        'project': {'code':'solan2','id':409},
	                        'name':'solan2',
	                        'page_type':'Shot'},
	              )