import qshot
from qshot import constants as c
from qshot.qt import QtGui, QtCore, Qt
import qshot.loggers as loggers
import qshot.lib.helpers as h
import qshot.qt.qthelpers as qth
import qshot.api.db as db
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
import qshot.gui.sidebar.sidebar_datebox as sidebar_datebox
#import qshot.gui.sidebar.sidebar_seqlist as sidebar_seqlist
#import qshot.entities.task.page.task_sidebar_box as task_sidebar_box
import qshot.entities.version.page.version_filter_presets as filter_presets
import qshot.config_tasks as config_tasks


class SideBarGui(sidebar.SideBarGui):
	def _boxConfig2018(self):
		THIS = self
		DADDY = self.DADDY

		bx18 = qshot.odict()

		import qshot.gui.sidebar.sidebar_seqlist as sb
		bx18['seqlist'] = {'boxClass': sb.Box_SeqList,
		                   'boxTitle': 'Sequence'}

		# ---------------------------------------------------------------------
		# Step
		steps3 = config_tasks.get_steps3('Shot', self.config_page['projectname'], playable=True)

		# HACK @049231 - show render step, not light
		if not any([x['code']=='render' for x in steps3])\
		   and any([x['code']=='light' for x in steps3]):
			for i, x in enumerate(steps3):
				if x['code']=='light':
					steps3[i] = config_tasks.STEPS3.get('Shot', step='render')
		steps3 = [(st.name, st.icon) for st in steps3]

		bx18['step'] = {
		    'boxClass': StepBox,
		    'boxTitle': 'Steps',
		    'values': steps3,
		    'boxSuper': 'ListFilterBox'
		}
		# ---------------------------------------------------------------------
		# DATES
		bx18[c.sb_date2] = {
		    'boxClass': sidebar_datebox.VersionDateBox,
		    'boxTitle': 'Date',
		    'what': c.sb_date2,
		    'APPX': self.DADDY.app18
		}
		# ---------------------------------------------------------------------
		# TASKS
		bx18[c.sb_tasks] = {
		    'boxClass': sidebar_box2.TaskFilterBox,
		    'entity_type': DADDY.page_type,
		    'projectname': DADDY._projectname,
		    'objectName': DADDY.objectName()+'/box/TaskFilters',
		    'boxSuper': 'sidebar.Box',
		    'boxTitle': 'Tasks'
		}
		# ---------------------------------------------------------------------

		if any([x[0]=='Render' for x in steps3]): # dbconfig
			bx18[c.sbv_layer] = self._boxConf2018_layers(steps3)

		# ---------------------------------------------------------------------
		# STATUS
		statuses = config_tasks.get_statuses('Version', self.config_page['projectname'])
		statuses = [(st.name, st.icon) for st in statuses]

		bx18[c.sbv_status] = {
		    'boxClass': StatusBox,
		    'values': statuses,
		    'boxSuper': 'ListFilterBox'
		}
		# ---------------------------------------------------------------------
		# FILE TYPES
		filetypes = FileTypeBox.fetchValues(self.config_page['project']['id'])
		bx18['_filetypes'] = {
		    'boxClass': FileTypeBox,
		    'boxTitle': 'File Types',
		    'objectName': self.DADDY.objectName()+'/box/filetypes',
		    'values': filetypes,
		    'maximumHeight': 100,
		    'boxSuper': 'ListFilterBox'
		}
		# ---------------------------------------------------------------------
		# TAGS
		import qshot.api.requests as requests
		tags = requests._sidebar_get_stuff('Version', 'tagstr',
		                                   self.config_page['project']['code'])
		bx18[c.sb_tags] = {
		    'boxClass': sidebar_box2.TagFilterBox,
		    'objectName': self.DADDY.objectName()+'/box/tags',
		    'values': tags,
		    'maximumHeight': 150,
		    'boxTitle': 'Tits',
		    'boxSuper': 'ListFilterBox'
		}
		# 2.7.4
		"""
		import qshot.api.requests as requests
		tags = requests._sidebar_get_stuff('Version', 'tagstr',
		                                   self.config_page['project']['code'])
		self.boxes['tags'] = sidebar.FilterBox(self, 'tagstr',
		                                       self._WIDGETNAMEX+'/box/tags',
		                                       tags,
		                                       setHeightFromItemCount=True)
		self.accordions['tags'] = ADD('tags', 'Tags', self.boxes['tags'])

		# @dkdl391 - Refresh Version tag box after edit - too broken at the moment
		##APP = qshot._get_app_from_parent(self.parent())
		##APP.register_widget('Version', self.config_page['project']['id'],
		##		            'tagListWidget', self.boxes['tags'].listWidget)
        ##
        ##
		# ----------------------------------------------------------------------
		"""
		# ---------------------------------------------------------------------

		boxCollapse = self.appPrefs_sidebarSavedSettings.get(c.sidebar_boxCollapsed, [])
		for code, conf in bx18.items():
			conf['boxCode'] = code
			conf['boxCollapse'] = code in boxCollapse
			if conf.get('boxSuper') == 'ListFilterBox':
				conf.setdefault('boxTitle', code.capitalize())
				conf.setdefault('objectName', self.DADDY.objectName()+'/box/'+code)
				conf.setdefault('setHeightFromItemCount', True)
				conf.setdefault('setHeightFromItemCount', True)
		return bx18

	def _boxConf2018_layers(self, steps3):
		layers = []
		query = ("SELECT layer FROM Version WHERE project_id='%i' "
	             "AND layer IS NOT NULL AND layer!='' AND retired=0 "
	             "GROUP BY layer ORDER BY layer") % self.config_page['project']['id']
		all_layers = db.execute(query, query_name='version._sidebar>get layers')
		all_layers = [x['layer'] for x in all_layers]

		for layer in all_layers:
			if 'fix' in layer:
				if 'fix*' not in layers:
					layers.append('fix*')
				continue
			if 'bg_' in layer or '_b2g' in layer or layer=='bg':
				if 'bg*' not in layers:
					layers.append('bg*')
				continue
##			if layer['layer'] in ('foam','smoke','splash',):
##				if 'misc*' not in layers:
##					layers.append('misc*')
##				continue

			if 'fx' in layer:
				if 'fx*' not in layers:
					layers.append('fx*')
				continue
			elif 'custom' in layer:
				if 'custom*' not in layers:
					layers.append('custom*')
				continue
			else:
				layers.append(layer)
		if 'main' in layers:
			layers.insert(0, layers.pop(layers.index('main')))

		return {
	        'boxClass': LayerBox,
	        'boxTitle': 'Layers',
	        'objectName': self.DADDY.objectName()+'/box/layers',
	        'values': layers,
	        'boxSuper': 'ListFilterBox'
	    }

	def _addPresetCombo(self):
		self.presetWidget = QtGui.QWidget(self.DADDY)

		label = QtGui.QLabel('Filter Presets:')
		label.setFixedWidth(70)
		self.presetCombo = QtGui.QComboBox(self.DADDY)
		self.presetCombo.addItem('None')
		for name in filter_presets.PRESET_NAMES:
			self.presetCombo.addItem(name)
		self.presetCombo.currentIndexChanged.connect(
		    lambda idx: filter_presets.presetMenuChanged(self))

		lay = QtGui.QHBoxLayout(self.presetWidget)
		lay.setContentsMargins(10,0,20,7) # ltrb
		lay.addWidget(label)
		lay.addWidget(self.presetCombo)
		self.mainLayout.addLayout(lay)
		self.mainLayout.insertWidget(0, self.presetWidget)


class SideBar(sidebar.SideBar):
	page_type = 'Version'
	_guiClass = SideBarGui

	_defaultCollapseState = {
	    'seqlist': False,
	    'step': False,
	    'dates': False,
	    'tasks': False,
	    'layer': True,
	    'status': True,
	    'errors': True,
	    'filetypes': True,
	    'tags': True
	}

	def __init__(self, *args, **kwargs):
		super(SideBar, self).__init__(*args, **kwargs)
		self.layers = {}

	def _afterSideBarBuild(self):
		sidebar.SideBar._afterSideBarBuild(self) # super

		if self.config_page['project']['status']=='Active':
			# There's no point showing on finished projects, since task will all be done
			self.gui._addPresetCombo()

			settings = self.sideBarSavedPrefs
			if 'preset' in settings and settings['preset'] in filter_presets.PRESET_NAMES:
				qth.setValue2(self.presetCombo, settings['preset'])

	def applySidebarSettings(self, *args, **kwargs):
		sidebar.SideBar.applySidebarSettings(self, *args, **kwargs) # super
		self.gui.setDefaultCollapseState()


class StepBox(sidebar_box2.ListFilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.StepBox')


class LayerBox(sidebar_box2.ListFilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.LayerBox')


class StatusBox(sidebar_box2.ListFilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.StatusBox')

	def buildBox(self):
		super(StatusBox, self).buildBox()
		self.hidePurgedCheckbox = QtGui.QCheckBox('Hide purge/omit')
		self.mainLayout.addWidget(self.hidePurgedCheckbox)
		self.hidePurgedCheckbox.clicked.connect(
		    lambda *x: self.signal_box_changed_2015.emit())

	def getCondition(self, caller='?', ignore=None, returnEmpty=False):
		statuses = [config_tasks.STATUSES.get(x.text()).code \
			        for x in self.listWidget.selectedItems()]
		if statuses:
			#23796 OMT OMIT
			for i, st in enumerate(statuses):
				if st == 'Omit':
					statuses[i] = 'omt'
			if statuses:
				return ['status','is', statuses]
			elif not statuses and hasattr(self, 'hidePurgedCheckbox')\
			   and self.hidePurgedCheckbox.isChecked():
				return ['status','is_not', ['purge','purged']]

##		tags = self.listWidget.selectedItems()
##		tags = [x.text() for x in tags]
##		if tags:
##			return {
##	            'operator': 'all',
##	            '_hello': '302ui202',
##	            'conditions': ['tagstr','is',tags]
##	        }
##		return {}

	def saveBoxSettings(self, caller=''): # version.Status
		settings = {'hide_purged': self.hidePurgedCheckbox.isChecked()}
		super(StatusBox, self).saveBoxSettings(caller='StatusBox.saveBoxSettings',
		                                       settings=settings)

	@qshot.swallow
	def applyBoxSettings(self): # version.Status
		super(StatusBox, self).applyBoxSettings()
		qshot.RAISE_HELL('applyBoxSettings')
		settings = self.boxSettings()
		if 'hide_purged' in settings:
			qth.setValue(self.hidePurgedCheckbox, settings['hide_purged'], True)


class FileTypeBox(sidebar_box2.ListFilterBox):
	def get_filters(self):
		values = [x.text() for x in self.listWidget.selectedItems()]
		if values:
			return {'conditions': [['_filetypes', 'is', values]],
			        'operator': 'any'}
		else:
			return {}

	@classmethod
	def fetchValues(self, project_id):
		filetypes_query = (("SELECT _filetypes FROM Version"
		                    " WHERE project_id=%s AND retired = 0"
		                    " AND _filetypes!='' AND _filetypes IS NOT NULL"
		                    " GROUP BY _filetypes")\
	                       % project_id)
		filetypes = db.execute(filetypes_query)
		filetypes = sorted([x['_filetypes'] for x in filetypes if x])
		return filetypes


class ErrorBox(sidebar_box2.ListFilterBox):
	_filter_operator = 'contains'

	def selectedText(self):
		text = super(ErrorBox, self).selectedText()
		for i, tx in enumerate(text):
			if tx == 'Missing Frames':
				text[i] = 'Missing%Frames'
		return text

	@classmethod
	def fetchValues(self, project_id):
		filetypes_query = (('SELECT _errors FROM Version WHERE project_id=%s'
	                      ' AND _errors IS NOT NULL AND _errors!=""'
		                  ' GROUP BY _errors')\
	                       % project_id)
		result = db.execute(filetypes_query)

		errors = []
		for err in result:
			errors.extend([x for x in err['_errors'].split(';;') if x])
		errors = sorted([x[3:] for x in errors])
		errors_clean = []
		for err in errors:
			if 'Fullres/proxy different lengths' in err:
				err = 'Fullres/proxy different lengths'
			if err.startswith('Missing ') and (err.endswith(' frames') or err.endswith(' frame')):
				errors_clean.append('Missing Frames')
			else:
				errors_clean.append(err)

		filtervalue = h.list_unique(errors_clean, preserve_order=True)
		if len(filtervalue)==1:
			return filtervalue[0]
		return filtervalue

if __name__ == '__main__':
	sidebar._demo(SideBar, {'projectname': 'solan2',
	                        'project': {'code':'solan2','id':409, 'technique':'3d'},
	                        'name':'solan2',
	                        'page_type':'Version'})
