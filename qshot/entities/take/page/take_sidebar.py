# -*- coding: utf-8 -*-
import qshot
import qshot.loggers as loggers
import qshot.sql.helpers as sqh
import qshot.gui.pages.sidebar_box2 as sidebar_box2
import qshot.entities.shot.page.shot_sidebar as shot_sidebar
import qshot.gui.pages.sidebar_seqlist as sidebar_seqlist
import qshot.config_tasks as cnf_tasks
import qshot.gui.pages.sidebar as sidebar

class SideBar(shot_sidebar.SideBar):
	page_type = 'Take'
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.SideBar(Take)')


	def _addItems(self, seqlist_height=120):
		self._debug2('')
		seqlist_height = 250

		from qshot.lib.dicts import odict
		boxes = {}

		boxes['seqlist'] = self._addBoxEntry('seqlist', 'Sequence', seqlist_height,
		                                     sidebar_seqlist.Box_SeqList)

		values = [(x,None) for x in ['anim1','anim2','clean1','bg1','fg1']]
		boxes['layer'] = self._addBoxEntry('layer', 'Layer', 100, Box_Layer,
		                                   values = values)

		values = cnf_tasks.get_statuses('Take', 'solan2')
		values = [(st.name, st.icon) for st in values]
		boxes['status'] = self._addBoxEntry('status', 'Status', 150, Box_Status,
		                                    values = values)

		boxes['shoot'] = self._addBoxEntry('shoot', 'Shoot', None, Box_Shoot)
		boxes['camera'] = self._addBoxEntry('camera', 'Camera', None, Box_Camera)

		box_order = self._settings.get('box_order', [])# or boxes.keys()
		if len(box_order) != len(boxes):
			box_order = boxes.keys()

		for code in box_order:
			if code in boxes:
				config = boxes[code].copy()
				class_ = config.pop('class_')
				if 'name' not in config:
					config['name'] = config['code']

				box = class_(**config)
				self._addBoxWidget(config['code'], config['label'], box)


	def _addBoxEntry(self, code, label, height, class_, **kwargs):
		self._debug3(code)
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
			collapsed = code in ('shoot','camera')

		if self.config_page['project']['code']=='solan2'\
		   and code=='tasks' and collapsed is None:
			collapsed = True

		self.boxes[code] = box
		self.accordions[code] = \
		    self.accordion_widget.addItem(code, label, box, collapsed)
# 2015-03-01 - double load fix
# signals are connected by self._setupBoxSignals()
##		print '>>>>>>>>',code,box
##		box.signal_box_changed_2015.connect(
##		    lambda *x: self._emit_filters_changed(*x))
##		self.accordions[code].clear_selection.connect(
##				lambda b=box: b.clearSelection(False))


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
		sequences = [x['code'] for x in sequences]
		if sequences:
			condition_groups.append(
			    make_condition([['seqname', 'is', sequences]]))

		statuses = self.boxes['status'].get_selected()
		if statuses:
			condition_groups.append(
			    make_condition([['status','is',statuses]]))

		layers = self.boxes['layer'].get_selected()
		if layers:
			condition_groups.append(
			    make_condition([['layer','is',layers]]))


		shoot = self.boxes['shoot'].getFilters('SideBar.get_filters')
		if shoot:
			condition_groups.append(shoot)

		camera = self.boxes['camera'].getFilters('SideBar.get_filters')
		if camera:
			condition_groups.append(camera)

		filters = {}
		text_search = self.SEARCH_FIELD_UGLY_HACK.text()
		if text_search:
			filters['text_search'] = text_search
		if condition_groups:
			filters['conditions'] = make_condition(condition_groups)

		return filters


class Box_Status(sidebar.FilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_Status')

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
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_Layer')

	def get_selected(self):
		slected = self.listWidget.selectedItems()
		return  [x.text() for x in slected]


class Box_Shoot(sidebar_box2.Box_FilterRows):
	_settings_name = 'Solane/Take.shoot'
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_Shoot')

	def _setRows(self):
		weeks = [str(i) for i in range(1, 20)]
		weeks.append('666')
		machines = ['Smunit%02d'%i for i in (1,2,3,4,5,6,7,8,9,10,12,14)]

		entries = [
		    #('list', 'shoot_week',  'Shoot Week',   map(str, weeks)),
		    ['main',        'Main Take',    ['is','is_not'], ['yes','no']],
		    ['machine',     'Machine',      ['is','is_not'], machines],
		    ['moved',       'Moved',        ['is','is_not'], ['yes','no']],
		    ['local_purged','Loc. Purged',  ['is','is_not'], ['yes','no']]]
		return entries

	@qshot.catch_errors2
	def build(self):
		super(Box_Shoot, self).build()
		for row in self.rows():
			_buildComboWidget(*row)


class Box_Camera(sidebar_box2.Box_FilterRows):
	_settings_name = 'Solane/Take.camera'
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_FilterRows')

	def rows(self):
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
		return entries

	@qshot.catch_errors2
	def build(self):
		super(Box_Camera, self).build()
		for entry in self.rows():
			_buildComboWidget(*entry)


if __name__ == '__main__':
	sidebar._demo(SideBar, {'projectname': 'solan2',
	                        'project': {'code':'solan2','id':409, 
	                                    'technique':'Stop Motion'},
	                        'name':'solan2',
	                        'page_type':'Shot'},
	              )