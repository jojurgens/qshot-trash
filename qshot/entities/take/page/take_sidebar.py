# -*- coding: utf-8 -*-
import qshot
from qshot import constants as c
import qshot.entities.shot.page.shot_sidebar as shot_sidebar
import qshot.gui.sidebar.sidebar_seqlist as sidebar_seqlist
import qshot.config_tasks as config_tasks
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
import qshot.sm.gui.shotform_config as cnf
import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)
import qshot.api.requests as api_requests
getdata = api_requests._take_sidebar__get_stuff

class SideBarGui(sidebar.SideBarGui):
	_log = loggers.register_logger(_LOGNAME+'SideBar')


	def _addItems2018(self, seqlist_height=120):
		self._debug2('')
		seqlist_height = 250

		from qshot.lib.dicts import odict
		boxes = odict()

		# SEQUENCES
		boxes['seqlist'] = self._addBoxEntry('seqlist', 'Sequence', seqlist_height,
		                                     sidebar_seqlist.Box_SeqList)

		# ----------------------------------------------------------------------

		# LAYERS
		if self.DADDY._projectname!='knerten4':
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
		if self.DADDY._projectname!='knerten4':
			boxes['shoot'] = self._addBoxEntry('shoot', 'Shoot', None, Box_Shoot)
		boxes['camera'] = self._addBoxEntry('camera', 'Camera', None, Box_Camera)

		# ----------------------------------------------------------------------

		# tagstr
		tagstr = getdata('tags', self.DADDY._projectname)
		boxes['tagstr'] = self._addBoxEntry('tagstr', 'Tags', 220,
											sidebar_box2.ListFilterBox,
											values=tagstr)

		# ----------------------------------------------------------------------

		try:
			box_order = self.DADDY.sidebarSettings().get(c.sidebar_boxOrder, [])# or boxes.keys()
			if len(box_order) != len(boxes) or any([x not in box_order for x in boxes]):
				box_order = boxes.keys()
		except Exception as err:
			self._log.error(repr(err))
			box_order = ['seqlist', 'layer', 'status', 'shoot', 'camera', 'tagstr']
		for code in box_order:
			if code in boxes:
				config = boxes[code].copy()
				config['parent'] = self.DADDY
				class_ = config.pop('class_')
				if 'name' not in config:
					config['name'] = config['code']

				box = class_(**config)
				self._addBoxWidget(config['code'], config['label'], box)


	def _addBoxEntry(self, code, label, height, class_, **kwargs):
		self._debug3(code)
		standard_args = {'parent': self,
	                     'entity_type': self.DADDY.page_type,
	                     'projectname': self.DADDY._projectname,
	                     'config_page': self.DADDY.config_page,
		                 'objectName': self.DADDY.objectName()+'/'+code}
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
		try:
			collapsed = self.DADDY.sidebarSettings().get(c.sidebar_boxCollapsed,{}).get(code)
		except Exception as err:
			self._log.error(repr(err))
			collapsed = False
		if collapsed is None:
			# default collapse some boxes
			collapsed = code in ('shoot','camera','tagstr')

		self.boxes[code] = box
		self.accordions[code] = \
		    self.DADDY.gui.accordion_widget.addItem(code, label, box, collapsed)



class SideBar(shot_sidebar.SideBar):
	page_type = 'Take'
	_guiClass = SideBarGui
	__debug2 = (loggers.register_logger(_LOGNAME+'SideBar').debug
	            if loggers.annoying_logging['sidebar'] else lambda *x: x)

	def get_filters(self, caller='?'):
		filters = self.get_standard_filters(caller)
		if filters.get('custom_search_filter', None):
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

		sequences = self.boxes['seqlist'].content.selectedEntities()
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
			shoot = self.boxes['shoot'].getFilters('SideBar.get_filters')
			if shoot:
				condition_groups.append(shoot)

		if 'camera' in self.boxes:
			camera = self.boxes['camera'].getFilters('SideBar.get_filters')
			if camera:
				condition_groups.append(camera)

		if 'tagstr' in self.boxes:
			tagstr = self.boxes['tagstr'].listWidget.selectedItems()
			tagstr = [x.text() for x in tagstr]
			if tagstr:
				condition_groups.append(
					make_condition([['tagstrtr', 'is', tagstr]]))

		filters = {}
		text_search = self.SEARCH_FIELD_UGLY_HACK.text()
		if text_search:
			filters[c.sidebar_textSearch] = text_search
		if condition_groups:
			filters['conditions'] = make_condition(condition_groups)

		return filters


class Box_Status(sidebar_box2.ListFilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_Status')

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

	# Refactor so that getGuiValues uses get_selected() instead of selectedText(),
	# since the latter just returns the gui display value, which may be wrong - for example for status
	def getSelected_2019(self):
		__TEXT = self.selectedText()
		return self.get_selected()



class Box_Layer(sidebar_box2.ListFilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_Layer')

	def get_selected(self):
		slected = self.listWidget.selectedItems()
		return  [x.text() for x in slected]


class Box_Shoot(sidebar_box2.ComboFilterBox):
	_settings_name = 'Solane/Take.shoot'
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_Shoot')

	def _getFilterRowConfigs(self):
		projectname = self.config_page['projectname']
		config = [
		    {'code':'main',         'label':'Main Take', 'values': [True,False], },
		    #{'code':'shoot_week',   'label':'Shoot Week', 'values': [str(i) for i in range(1, 52)]},
		    {'code':'machine',      'label':'Machine', 'values': cnf.get_shoot_machines(projectname)},
		    {'code':'moved',        'label':'Moved', 'values': [True,False]},
		    {'code':'local_purged', 'label':'Loc. Purged', 'values': [True,False]}
		]
		self._applyRowDefaults(config)

		return config

##	@qshot.swallow
##	def buildBox(self):
##		super(Box_Shoot, self).build()
##		for row in self.rows():
##			self._buildComboWidget(*row)


class Box_Camera(sidebar_box2.ComboFilterBox):
	_settings_name = 'Solane/Take.camera'
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.ComboFilterBox')

	def _getFilterRowConfigs(self):
		projectname = self.config_page['projectname']

		config = [
			    {'code':'lighting_camera', 'label':'DOP',      'values': cnf.get_stuff(projectname, 'lighting_camera')},
			    {'code':'camera',          'label':'Camera',   'values': cnf.get_stuff(projectname, 'lighting_camera')},
			    {'code':'lens',            'label':'Lens',     'values': cnf.get_stuff(projectname, 'lighting_camera')},
			    {'code':'aperture',        'label':'Aperture', 'values': cnf.get_stuff(projectname, 'lighting_camera')},
			    {'code':'shutter',         'label':'Shutter',  'values': cnf.get_stuff(projectname, 'lighting_camera')},
			    {'code':'exposure',        'label':'Exposure', 'values': ['1','2','3','4','5','6']}
			]
		self._applyRowDefaults(config)

		return config

##	@qshot.swallow
##	def buildBox(self):
##		super(Box_Camera, self).buildBox()
##		for entry in self.rows():
##			self._buildComboWidget(*entry)


if __name__ == '__main__':
	sidebar._demo(SideBar, {'projectname': 'solan2',
	                        'project': {'code':'solan2','id':409,
	                                    'technique':'Stop Motion'},
	                        'name':'solan2',
	                        'page_type':'Shot'},
	              )
