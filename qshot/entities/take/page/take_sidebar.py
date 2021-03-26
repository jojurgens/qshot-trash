# -*- coding: utf-8 -*-
import qshot
from qshot.api import GigaCache
from qshot import constants as c
import qshot.entities.shot.page.shot_sidebar as shot_sidebar
import qshot.gui.sidebar.sidebar_seqlist as sidebar_seqlist
import qshot.config.tasks as config_tasks
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
import qshot.entities.shot.form_old.config as cnf
import qshot.loggers2 as loggers
_LOGNAME = loggers.getLogName(__file__)
import qshot.api.requests as api_requests
getdata = api_requests._take_sidebar__get_stuff


class SideBar(shot_sidebar.SideBar):
	page_type = 'Take'

	def _boxConfig2018(self):
		bx18 = qshot.odict()
		if self._projectname==qshot.KARDEMOMMEBY:
			bx18['seqlist'] = {'boxClass': Box_KardemommeTakeSeqListHack,
							   'boxTitle': 'SeXuence'}
		else:
			bx18['seqlist'] = {'boxClass': sidebar_seqlist.Box_SeqList,
							   'boxTitle': 'Sequence'}

		# LAYERS
		if self._projectname not in ('knerten4', 'knerten5'):
			layers = GigaCache.get_columnvalues('Take', 'layer', self.config_page.project['id'])
			bx18['layer'] = {
				'boxClass': Box_Layer,
				'boxTitle': 'Layers',
				'values': [(x.capitalize(), None) for x in layers],
				'boxSuper': 'ListFilterBox'
			}

		# TAKE STATUS
		statuses = [(st.code, st.icon) for st in
		            config_tasks.get_statuses('Take', 'kardemommeby')]
		bx18['status'] = {
				'boxClass': Box_Status,
		        'boxTitle': 'Status',
				'values': statuses,
				'boxSuper': 'ListFilterBox'
			}

		# Broken in beta 50
		"""
		# Shoot/camera
		if self._projectname not in ('knerten4', 'knerten5'):
			bx18['shoot'] = {'boxClass': Box_Shoot, 'boxTitle': 'Shoot'}
			bx18['camera'] = {'boxClass': Box_Camera, 'boxTitle': 'Camera'}
		"""

		# TAGS
		import qshot.api.requests as requests
		tags = requests._sidebar_get_stuff('Take', 'tagstr', self._projectname)
		bx18[c.sb_tags] = {
		    'boxClass': sidebar_box2.TagFilterBox,
		    'objectName': self.objectName()+'/box/tags',
		    'values': tags,
		    'maximumHeight': 150,
		    'boxTitle': 'Tags',
		    'boxSuper': 'ListFilterBox'
		}

##		if self._projectname==qshot.KARDEMOMMEBY:
##			bx18['slate_id'] = self._addSlateBox()
##			##bx18['started'] = self._addShootStartBox()

		# ---------------------------------------------------------------------
		# Do we need this here?
		boxCollapse = self.sideBarPrefs.get(c.sidebar_boxCollapsed, [])
		for code, conf in bx18.items():
			conf['boxCode'] = code
			conf['boxCollapse'] = code in boxCollapse
			if conf.get('boxSuper') == 'ListFilterBox':
				conf.setdefault('boxTitle', code.capitalize())
				conf.setdefault('objectName', self.objectName()+'/box/'+code)
				conf.setdefault('setHeightFromItemCount', True)
				conf.setdefault('setHeightFromItemCount', True)
		return bx18

	def _addSlateBox(self):
		statuses = dict((st.code, st) for st in config_tasks.get_statuses('Slate', qshot.KARDEMOMMEBY))
		slates = qshot.api.execute_query('SELECT id, code, name, status, takecount'
										 ' FROM Slate'
										 ' WHERE takecount>0 ORDER BY code'
										 ' AND retired=0')
		#slates2 = [(sk['code'], statuses.get(sl['status'])) for sl in slates]
		slates2 = []
		for sl in slates:
			status = statuses.get(sl['status'])
			slates2.append({
				'code': sl['code'],
				'id': sl['id'],
				'name': '{name} - {code} ({takecount})'.format(**sl),
				'icon': status.icon if status else None})
		slates = sorted(slates, key=lambda x: x['name'])
		return {
			'boxClass': Box_Slate,
			'boxTitle': 'Slates',
			'values': slates2,
			'boxSuper': 'ListFilterBox'
		}

	def __addShootStartBox(self):
		dates = qshot.api.execute_query('SELECT started, id FROM Take WHERE project_id=1008'
										' AND started IS NOT NULL ORDER BY id')
		dates2 = {}
		for d in dates:
			v = d['started'].strftime('%Y-%m-%d')
			dates2.setdefault(v, [])
			dates2[v].append(v)
		dates3 = []
		for v in sorted(dates2.keys()):
			dates3.append({
				'code': v,
				'name': '%s (%i takes)' % (v, len(dates2[v]))})
		dates3 = sorted(dates3, key=lambda x: x['code'])
		return {
			'boxClass': sidebar_box2.ListFilterBox,
			'boxTitle': 'Slates',
			'values': dates3,
			'boxSuper': 'ListFilterBox'
		}

	def getSidebarFilters(self, caller=''): # overridden by task_sidebar
		filters = super(SideBar, self).getSidebarFilters(caller)
		if filters:
			filters['conditions']['conditions'].append(['project_id', 'is', self.config_page.project['id']])
		return filters

	def __get_filters(self, caller='?'):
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

		if 'slate_id' in self.boxes:
			slates = self.boxes['slate'].getFilters('SideBar.get_filters')
			if slates:
				condition_groups.append(slates)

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

class Box_KardemommeTakeSeqListHack(sidebar_seqlist.Box_SeqList):

	def getBoxFilters(self): # kind'a redundant
		slected = self.getGuiValues()['selected']
		if slected:
			slates = qshot.api.find('Slate',
								[['seqnames', 'contains', [x['code'] for x in slected]],
								  ['code', 'not_startswith', 'zlate']])
			if slates:
				return [['slate_id', 'in', [x['id'] for x in slates]]]
		return []

	def extraFilterData(self):
		return {qshot.constants.JOIN_PATH: 'slate.Slate.id'}

class Box_Slate(sidebar_box2.ListFilterBox):
	_settings_name = 'Take.slates'

	def get_selected(self): #
		slected = self.listWidget.selectedShitBang()
		return [x['id'] for x in slected]

	# Refactor so that getGuiValues uses get_selected() instead of selectedText(),
	# since the latter just returns the gui display value, which may be wrong - for example for status
	def getSelected_2019(self):
		__TEXT = self.selectedText()
		return self.get_selected()


class Box_Status(sidebar_box2.ListFilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_Status')

	def get_selected(self):
		statuses = self.listWidget.selectedShitBang()
		statuses = [config_tasks.STATUSES.get(x.text()) for x in statuses]
		statuses = [x.code for x in statuses]
		for i, x in enumerate(statuses):
			# wrong status name hack 2014-12-05
			if x == 'Omit':
				statuses[i] = 'omt'
			if x == 'shoot_done':
				statuses[i] = 'Shoot Done'
		return statuses


class Box_Layer(sidebar_box2.ListFilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_Layer')

	def get_selected(self):
		slected = self.listWidget.selectedItems()
		return  [x.text() for x in slected]

	# Refactor so that getGuiValues uses get_selected() instead of selectedText(),
	# since the latter just returns the gui display value, which may be wrong - for example for status
	def getSelected_2019(self):
		__TEXT = self.selectedText()
		return self.get_selected()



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


if __name__ == '__main__':
	sidebar._demo(SideBar, {'projectname': 'solan2',
	                        'project': {'code':'solan2','id':409,
	                                    'technique':'Stop Motion'},
	                        'name':'solan2',
	                        'page_type':'Shot'},
	              )
