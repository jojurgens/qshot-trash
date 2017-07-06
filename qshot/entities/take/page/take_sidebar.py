# -*- coding: utf-8 -*-

import qshot.sql.helpers as sqh
import qshot.api.requests as requests
import qshot.entities.shot.page.shot_sidebar as shot_sidebar
import qshot.gui.pages.sidebar_seqlist as sidebar_seqlist
import qshot.config_tasks as config_tasks
import qshot.gui.pages.sidebar as sidebar
import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)

getdata = requests._take_sidebar__get_stuff

class SideBar(shot_sidebar.SideBar):
	page_type = 'Take'

	__debug2 = (loggers.register_logger(_LOGNAME+'.SideBar').info \
	            if loggers.annoying_logging['SideBar'] else lambda *x: x)
	__critical = loggers.register_logger(_LOGNAME+'SideBar').critical


	def add_items(self, seqlist_height=120):
		self.__debug2('')
		seqlist_height = 250

		from qshot.lib.dicts import odict
		boxes = odict()

		# SEQUENCES
		boxes['seqlist'] = self._addBoxEntry('seqlist', 'Sequence', seqlist_height,
		                                     sidebar_seqlist.Box_SeqList)

		# ----------------------------------------------------------------------

		# LAYERS
		if self._projectname!='knerten4':
			values = [(x,None) for x in ['anim1','anim2','clean1','bg1','fg1']]
			boxes['layer'] = self._addBoxEntry('layer', 'Layer', 100, Box_Layer,
				                               values = values)

		# ----------------------------------------------------------------------

		# STATUS
		values = config_tasks.get_statuses('Take', 'solan2')
		values = [(st.name, st.icon) for st in values]
		boxes['status'] = self._addBoxEntry('status', 'Status', 150, Box_Status,
		                                    values = values)

		# ----------------------------------------------------------------------

		#SHOOT
		if self._projectname!='knerten4':
			boxes['shoot'] = self._addBoxEntry('shoot', 'Shoot', None, Box_Shoot)
		boxes['camera'] = self._addBoxEntry('camera', 'Camera', None, Box_Camera)

		# ----------------------------------------------------------------------

		# TAGS
		tags = getdata('tags', self._projectname)
		boxes['tags'] = self._addBoxEntry('tags', 'Tags', 220,
		                                  sidebar.FilterBox,
		                                  values=tags)

		# ----------------------------------------------------------------------

		box_order = self._settings.get('box_order', [])# or boxes.keys()
		if len(box_order) != len(boxes):
			box_order = boxes.keys()

		for code in box_order:
			if code in boxes:
				config = boxes[code].copy()
				class_ = config.pop('class_')
				box = class_(**config)
				self._addBoxWidget(config['code'], config['label'], box)


	def _addBoxEntry(self, code, label, height, class_, **kwargs):
		standard_args = {'parent': self,
	                     'entity_type': self.page_type,
	                     'projectname': self._projectname,
	                     'config_page': self.config_page,
		                 'objectName': self.objectName()+'/'+code}
		for k,v in standard_args.items():
			if k not in kwargs:
				kwargs[k] = v
		kwargs['code'] = code
		kwargs['label'] = label
		kwargs['height'] = height
		kwargs['class_'] = class_
##		kwargs['name'] = self._WIDGETNAMEX+'/box/'+code
##		if kwargs['name'] != kwargs['objectName']:
##			kwargs
		return kwargs


	def _addBoxWidget(self, code, label, box):
		collapsed = self._settings.get('collapse',{}).get(code)
		if collapsed is None:
			# default collapse some boxes
			collapsed = code in ('shoot','camera','tags')

		self.boxes[code] = box
		self.accordions[code] = \
		    self.accordion_widget.addItem(code, label, box, collapsed)
# 2015-03-01 - double load fix
# signals are connected by self._setupBoxSignals()
##		print '>>>>>>>>',code,box
##		box.signal_box_changed_2015.connect(
##		    lambda *x: self._emit_filters_changed(*x))
##		self.accordions[code].clear_selection.connect(
##				lambda b=box: b.clear_selection(False))


	def get_filters(self, caller='?'):
		filters = self.get_standard_filters(caller)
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
		if self._projectname=='knerten4':
			# dbconfig: Use seqname or seq id? Some errors exist in solan1/2
			sequences = [x['id'] for x in sequences]
			if sequences:
				condition_groups.append(
					make_condition([['sequence_id', 'is', sequences]]))
		else:
			sequences = [x['code'] for x in sequences]
			if sequences:
				condition_groups.append(
					make_condition([['seqname', 'is', sequences]]))


		statuses = self.boxes['status'].get_selected()
		if statuses:
			condition_groups.append(
			    make_condition([['status','is',statuses]]))

		if 'layer' in self.boxes:
			layers = self.boxes['layer'].get_selected()
			if layers:
				condition_groups.append(
					make_condition([['layer','is',layers]]))

		if 'shoot' in self.boxes:
			shoot = self.boxes['shoot'].get_filters('SideBar.get_filters')
			if shoot:
				condition_groups.append(shoot)

		if 'camera' in self.boxes:
			camera = self.boxes['camera'].get_filters('SideBar.get_filters')
			if camera:
				condition_groups.append(camera)

		if 'tags' in self.boxes:
			tags = self.boxes['tags'].listWidget.selectedItems()
			tags = [x.text() for x in tags]
			if tags:
				condition_groups.append(
					make_condition([['tagstr', 'is', tags]]))
		filters = {}
		text_search = self.SEARCH_FIELD_UGLY_HACK.text()
		if text_search:
			filters['text_search'] = text_search
		if condition_groups:
			filters['conditions'] = make_condition(condition_groups)

		return filters


class Box_Status(sidebar.FilterBox):
	def get_selected(self):
		statuses = self.listWidget.selectedItems()
		statuses = [config_tasks.STATUSES.get(x.text()) for x in statuses]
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
		machines = ['Smunit%02d'%i for i in (1,2,3,4,5,6,7,8,9,10,12,14)]

		entries = [
		    #('list', 'shoot_week',  'Shoot Week',   map(str, weeks)),
		    ['main',        'Main Take',    ['is','is_not'], ['yes','no']],
		    ['machine',     'Machine',      ['is','is_not'], machines],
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
	                        'project': {'code':'solan2','id':409,
	                                    'technique':'Stop Motion'},
	                        'name':'solan2',
	                        'page_type':'Shot'},
	              )