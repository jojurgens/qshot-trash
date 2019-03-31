from qshot.qt import Qg, Qc, Qt
from qshot.qt import QtGui, QtCore, Qt
import qshot
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.lib.helpers as h
import qshot.gui.pages.sidebar as sidebar
import qshot.entities.shot.page.shot_sidebar as shot_sidebar
import qshot.gui.sidebar.sidebar_seqlist as sidebar_seqlist
import qshot.entities.project.page.project_sidebar as project_sidebar
import qshot.entities.task.page.task_sidebar_box as task_sidebar_box
import qshot.entities.version.page.version_filter_presets as filter_presets
import qshot.sql.helpers as sqh
import qshot.config_tasks as config_tasks

NEW_BOXES = True


class SideBar(shot_sidebar.SideBar):
	page_type = 'Version'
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

	def add_items(self):
		ADD = self._addAccordion
		boxes, accordions = self.boxes, self.accordions

		# Sequences
		boxes['seqlist'] = sidebar_seqlist.Box_SeqList(self, self.page_type,
		                                               self._projectname, height=250,
		                                               config_page=self.config_page,
		                                               objectName = self._WIDGETNAMEX+'/seqlist')
		accordions['seqlist'] = ADD('seqlist', 'Sequence', boxes['seqlist'])

		# ----------------------------------------------------------------------
		# Step
		steps3 = config_tasks.get_steps3('Shot', self.config_page['projectname'], playable=True)

		# HACK @049231 - show render step, not light
		if not any([x['code']=='render' for x in steps3])\
		   and any([x['code']=='light' for x in steps3]):
			for i, x in enumerate(steps3):
				if x['code']=='light':
					steps3[i] = config_tasks.STEPS['render']

		steps3 = [(st.name, st.icon) for st in steps3]

		self.boxes['step'] = sidebar.FilterBox(self, 'step',
		                                       objectName = self._WIDGETNAMEX+'/box/step',
		                                       values = steps3,
		                                       setHeightFromItemCount=True)

		self.accordions['step'] = ADD('step', 'Pipeline Step', self.boxes['step'])

		# render date
		self.boxes['dates'] = task_sidebar_box.DateBox2(self)
		accordions['dates'] = ADD('dates', 'Dates', boxes['dates'])
		self.boxes['dates'].setObjectName(self.objectName()+'/Box_dates')

		# ----------------------------------------------------------------------

		# tasks
		boxes['tasks'] = sidebar.Box_TaskFilters(self,
		                                         entity_type = self.page_type,
		                                         projectname = self._projectname,
		                                         config_page = self.config_page,
		                                         objectName = self.objectName()+'/TaskFilters')
		accordions['tasks'] = ADD('tasks', 'Tasks', boxes['tasks'])
		accordions['tasks'].setTitle('Shot Tasks')

		# ----------------------------------------------------------------------

		# TAGS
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
		# Layers
		if any([x[0]=='Render' for x in steps3]):
			query = ("SELECT layer FROM Version WHERE project_id='%i' "
				     "AND layer IS NOT NULL AND layer!='' AND retired=0 "
				     "GROUP BY layer ORDER BY layer") % self.config_page['project']['id']

			all_layers = sqh.execute(query)
			layer_count = 0

			layers = []
			for lay in all_layers:
				if 'fix' in lay['layer']:
					if 'fix*' not in layers:
						layers.append('fix*')
					continue
				if 'bg_' in lay['layer'] or '_b2g' in lay['layer'] or lay['layer']=='bg':
					if 'bg*' not in layers:
						layers.append('bg*')
					continue
				#if lay['layer'] in ('foam','smoke','splash',):
				#	if 'misc*' not in layers:
				#		layers.append('misc*')
				#	continue

				if 'fx' in lay['layer']:
					if 'fx*' not in layers:
						layers.append('fx*')
					continue
				elif 'custom' in lay['layer']:
					if 'custom*' not in layers:
						layers.append('custom*')
					continue
				else:
					layers.append(lay['layer'])
			if 'main' in layers:
				layers.insert(0, layers.pop(layers.index('main')))

			self.boxes['layer'] = sidebar.FilterBox(self, 'layer',
			                                        self._WIDGETNAMEX+'/box/layer',
			                                        layers,
			                                        setHeightFromItemCount=True)
			self.accordions['layer'] = ADD('layer', 'Render Layer', self.boxes['layer'])

		# ----------------------------------------------------------------------
		# status
		statuses = config_tasks.get_statuses('Version', self.config_page['projectname'])
		statuses = [(st.name, st.icon) for st in statuses]

		self.boxes['status'] = StatusBox(self, 'status',
		                                 objectName = self._WIDGETNAMEX+'/box/status',
		                                 values = statuses,
		                                 setHeightFromItemCount=True)

		self.accordions['status'] = ADD('status', 'Status', self.boxes['status'])

		# ----------------------------------------------------------------------

		# errors
		errors = ErrorBox.fetchValues(self.config_page['project']['id'])
		box = ErrorBox(self, values=errors,
		               objectName = self._WIDGETNAMEX+'/box/errors',)
		box.listWidget.setSelectionMode(QtGui.QAbstractItemView.SingleSelection)
		accordions['errors'] = ADD('errors', 'Errors', box)
		self.boxes['errors'] = box

		# ----------------------------------------------------------------------

		# filetype
		filetypes = FileTypeBox.fetchValues(self.config_page['project']['id'])
		self.boxes['filetypes'] = FileTypeBox(self, values=filetypes,
	                                          objectName = self._WIDGETNAMEX+'/box/filetypes',)
		accordions['filetypes'] = ADD('filetypes', 'File Types', boxes['filetypes'])


	def _addAccordion(self, code, title, box):
		return self.accordion_widget.addItem(code, title, box,
		                                     self._defaultCollapseState[code])

	def _addPresetCombo(self):
		self.presetWidget = QtGui.QWidget(self)

		label = QtGui.QLabel('Filter Presets:')
		label.setFixedWidth(70)
		self.presetCombo = QtGui.QComboBox(self)
		self.presetCombo.addItem('None')
		for name in filter_presets.PRESET_NAMES:
			self.presetCombo.addItem(name)
		self.presetCombo.currentIndexChanged.connect(
		    lambda idx: filter_presets.presetMenuChanged(self))

		lay = QtGui.QHBoxLayout(self.presetWidget)
		lay.setContentsMargins(10,0,0,7) # ltrb
		lay.addWidget(label)
		lay.addWidget(self.presetCombo)
		self.mainLayout.addLayout(lay)
		self.mainLayout.insertWidget(0, self.presetWidget)

		settings = self.get_saved_settings()
		if 'preset' in settings and settings['preset'] in filter_presets.PRESET_NAMES:
			qth.setValue2(self.presetCombo, settings['preset'])

	def _after_build(self):
		shot_sidebar.SideBar._after_build(self) # super

		if self.config_page['project']['status']=='Active':
			# There's no point showing on finished projects, since task will all be done
			self._addPresetCombo()

	def setDefaultCollapseState(self):
		for code, box in self.boxes.items():
			accordion = self.accordions[code]
			if box.has_filters() and accordion.isCollapsed():
				accordion.setCollapsed(False)

	def get_filters(self, caller='?'):
		filters = super(SideBar, self).get_filters(caller)
		if filters.get('custom_search_filter', None):
			return filters

		filters['conditions'] = {'operator':'all', 'conditions': []}

		steps = self.boxes['step'].listWidget.selectedItems()
		# needs to be lowercased; shown capitalized in gui
		filters['step'] = [x.text().lower() for x in steps]

		# todo 3.0: Should get filters automatically when adding new boxes, not have
		# to add it manually here. At least for standard boxes, or just make sure
		# that all boxes have the same way of getting filters

		if 'tags' in self.boxes:
			tags = self.boxes['tags'].listWidget.selectedItems()
			tags = [x.text() for x in tags]
			if tags:
				filters['conditions']['conditions'].append(['tagstr', 'is', tags])

		if 'layer' in self.boxes:
			filters['layer'] = [x.text() \
			            for x in self.boxes['layer'].listWidget.selectedItems()]

		if 'status' in self.boxes:
			statuses = [config_tasks.STATUSES.get(x.text()).code \
			            for x in self.boxes['status'].listWidget.selectedItems()]
			statuses
			#23796 OMT OMIT
			for i, st in enumerate(statuses):
				if st == 'Omit':
					statuses[i] = 'omt'
			if statuses:
				filters['status'] = statuses
			elif not statuses and hasattr(self.boxes['status'], 'hidePurgedCheckbox')\
			   and self.boxes['status'].hidePurgedCheckbox.isChecked():
				filters['status'] = 'NOT PURGED'

		# dates
		dates = self.boxes['dates'].get_filters()
		if dates:
			filters['conditions']['conditions'].append(dates)

		# filetypes
		filetypes = self.boxes['filetypes'].get_filters()
		if filetypes:
			filters['conditions']['conditions'].append(filetypes)

		errors = self.boxes['errors'].get_filters()
		if errors:
			filters['conditions']['conditions'].append(errors)

		if not filters['conditions']['conditions']:
			filters.pop('conditions')
		return filters

	def apply_sidebar_settings(self, *args, **kwargs):
		shot_sidebar.SideBar.apply_sidebar_settings(self, *args, **kwargs) # super
		self.setDefaultCollapseState()

class StatusBox(sidebar.FilterBox):
	def build(self):
		super(StatusBox, self).build()
		self.hidePurgedCheckbox = Qg.QCheckBox('Hide purge/omit')
		self.mainLayout.addWidget(self.hidePurgedCheckbox)
		self.hidePurgedCheckbox.clicked.connect(
		    lambda *x: self.signal_box_changed_2015.emit())

	def save_settings(self):
		settings = {'hide_purged': self.hidePurgedCheckbox.isChecked()}
		super(StatusBox, self).save_settings(settings)

	def apply_settings(self):
		super(StatusBox, self).apply_settings()
		settings = self.get_saved_settings()
		if 'hide_purged' in settings:
			qth.setValue(self.hidePurgedCheckbox, settings['hide_purged'], True)


class FileTypeBox(sidebar.FilterBox):
	def get_filters(self):
		values = [x.text() for x in self.listWidget.selectedItems()]
		if values:
			return {'conditions': [['_filetypes', 'is', values]],
			        'operator': 'any'}
		else:
			return {}

	@classmethod
	def fetchValues(self, project_id):
		filetypes_query = (('SELECT _filetypes FROM Version WHERE project_id=%s'
	                      ' AND retired = 0 GROUP BY _filetypes')\
	                       % project_id)
		filetypes = sqh.execute(filetypes_query)
		filetypes = sorted([x['_filetypes'] for x in filetypes])
		return filetypes


class ErrorBox(sidebar.FilterBox):
	def get_filters(self):
		values = [x.text() for x in self.listWidget.selectedItems()]
		if values:
			for i, x in enumerate(values):
				if x == 'Missing Frames':
					values[i] = 'Missing%Frames'
			return {'conditions': [['_errors', 'contains', values]],
			        'operator': 'any'}
		else:
			return {}

	@classmethod
	def fetchValues(self, project_id):
		filetypes_query = (('SELECT _errors FROM Version WHERE project_id=%s'
	                      ' AND _errors IS NOT NULL AND _errors!=""'
		                  ' GROUP BY _errors')\
	                       % project_id)
		result = sqh.execute(filetypes_query)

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
	                        'project': {'code':'solan2','id':409},
	                        'name':'solan2',
	                        'page_type':'Version'},
	              )
