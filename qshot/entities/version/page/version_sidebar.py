import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.loggers as loggers
import qshot.lib.helpers as h
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.api.db as db
import qshot.gui.pages.sidebar as sidebar
import qshot.entities.shot.page.shot_sidebar as shot_sidebar
import qshot.gui.pages.sidebar_seqlist as sidebar_seqlist
import qshot.entities.project.page.project_sidebar as project_sidebar
import qshot.entities.task.page.task_sidebar_box as task_sidebar_box
import qshot.config_tasks as cnf_tasks

NEW_BOXES = True




class SideBar(shot_sidebar.SideBar):
	page_type = 'Version'
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.SideBar(Version)')

	def __init__(self, *args, **kwargs):
		super(SideBar, self).__init__(*args, **kwargs)
		self.layers = {}

	def _addItems(self):
		ADD = self.accordion_widget.addItem
		boxes, accordions = self.boxes, self.accordions

		# Sequences
		boxes['seqlist'] = sidebar_seqlist.Box_SeqList(self,
		                                               self.objectName()+'/seqlist',
		                                               self.config_page)
		accordions['seqlist'] = ADD('seqlist', 'Sequence', boxes['seqlist'], False)

		# ----------------------------------------------------------------------
		# Step
		steps3 = cnf_tasks.get_steps3('Shot', self.config_page['projectname'], playable=True)

		# HACK @049231 - show render step, not light
		if not any([x['code']=='render' for x in steps3])\
		   and any([x['code']=='light' for x in steps3]):
			for i, x in enumerate(steps3):
				if x['code']=='light':
					steps3[i] = cnf_tasks.STEPS3.get('Shot', step='render')

		steps3 = [(st.name, st.icon) for st in steps3]

		self.boxes['step'] = StepBox(self, 'step',
		                             objectName = self._WIDGETNAMEX+'/box/step',
		                             values = steps3,
		                             setHeightFromItemCount=True) # used to be 90, with less steps on none-knutsen

		self.accordions['step'] = ADD('step', 'Pipeline Step', self.boxes['step'], False)

		# ----------------------------------------------------------------------
		# Layers
		if any([x[0]=='Render' for x in steps3]):
			query = ("SELECT layer FROM Version WHERE project_id='%i' "
				     "AND layer IS NOT NULL AND layer!='' AND retired=0 "
				     "GROUP BY layer ORDER BY layer") % self.config_page['project']['id']
			all_layers = db.execute(query, query_name='version._sidebar>get layers')

			layers = []
			for lay in all_layers:
				if 'fix' in lay['layer']:
					if 'fix*' not in layers:
						layers.append('fix*')
					continue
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

			self.boxes['layer'] = LayerBox(self, 'layer',
			                               self._WIDGETNAMEX+'/box/layer',
										   layers,
			                               setHeightFromItemCount=True)
			self.accordions['layer'] = ADD('layer', 'Render Layer', self.boxes['layer'], False)

		# ----------------------------------------------------------------------
		# status
		statuses = cnf_tasks.get_statuses('Version', self.config_page['projectname'])
		statuses = [(st.name, st.icon) for st in statuses]

		self.boxes['status'] = StatusBox(self, 'status',
		                                 objectName = self._WIDGETNAMEX+'/box/status',
		                                 values = statuses,
		                                 setHeightFromItemCount=True)

		self.accordions['status'] = ADD('status', 'Status', self.boxes['status'], False)

		# ----------------------------------------------------------------------

		# render date
		self.boxes['dates'] = task_sidebar_box.DateBox2(self)
		accordions['dates'] = ADD('dates', 'Dates', boxes['dates'], False)

		# ----------------------------------------------------------------------

		# errors
		errors = ErrorBox.fetchValues(self.config_page['project']['id'])
		box = ErrorBox(self, '_errors', values=errors,
		               objectName = self._WIDGETNAMEX+'/box/errors',
		               setHeightFromItemCount=True)
		box.listWidget.setSelectionMode(QtGui.QAbstractItemView.SingleSelection)
		accordions['errors'] = ADD('errors', 'Errors', box, False)
		self.boxes['errors'] = box

		# ----------------------------------------------------------------------

		# filetype
		filetypes = FileTypeBox.fetchValues(self.config_page['project']['id'])
		self.boxes['filetypes'] = FileTypeBox(self, '_filetypes', values=filetypes,
	                                          objectName = self._WIDGETNAMEX+'/box/filetypes',
		                                      setHeightFromItemCount=True)
		accordions['filetypes'] = ADD('filetypes', 'File Types', boxes['filetypes'], False)

		# ----------------------------------------------------------------------

		# tasks
		boxes['tasks'] = sidebar.Box_TaskFilters(self,
		                                         entity_type = self.page_type,
		                                         projectname = self._projectname,
		                                         config_page = self.config_page,
		                                         objectName = self.objectName()+'/TaskFilters')
		accordions['tasks'] = ADD('tasks', 'Tasks', boxes['tasks'], False)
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
		self.accordions['tags'] = ADD('tags', 'Tags', self.boxes['tags'], False)

	def _after_build(self):
		super(SideBar, self)._after_build()

		if not self.boxes['tags'].has_filters():
			self.accordions['tags'].setCollapsed(True)
		if not self.boxes['status'].has_filters():
			self.accordions['status'].setCollapsed(True)
		if not self.boxes['tasks'].has_filters():
			self.accordions['tasks'].setCollapsed(True)
		if NEW_BOXES:
			self.accordions['dates'].setCollapsed(True)
			self.accordions['filetypes'].setCollapsed(True)

	# 2.6.6
	"""

		if 'tags' in self.boxes:
			tags = self.boxes['tags'].listWidget.selectedItems()
			tags = [x.text() for x in tags]
			if tags:
				filters['conditions']['conditions'].append(['tagstr', 'is', tags])


	def get_filters(self, caller='?'):
		filters = super(SideBar, self).get_filters(caller)
		if filters.get('custom_search_filter', None):
			return filters

		filters['conditions'] = {'operator':'all', 'conditions': []}

		steps = self.boxes['step'].listWidget.selectedItems()
		# needs to be lowercased; shown capitalized in gui
		filters['step'] = [x.text().lower() for x in steps]

		if 'layer' in self.boxes:
			filters['layer'] = [x.text() \
			            for x in self.boxes['layer'].listWidget.selectedItems()]

		if 'status' in self.boxes:
			statuses = [cnf_tasks.STATUSES.get(x.text()).code \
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
	"""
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
		# that all boxes have the same way of gettting filters

		if 'tags' in self.boxes:
			tags = self.boxes['tags'].listWidget.selectedItems()
			tags = [x.text() for x in tags]
			if tags:
				filters['conditions']['conditions'].append(['tagstr', 'is', tags])

		if 'layer' in self.boxes:
			filters['layer'] = [x.text() \
			            for x in self.boxes['layer'].listWidget.selectedItems()]

		if 'status' in self.boxes:
			statuses = [cnf_tasks.STATUSES.get(x.text()).code \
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

"""
		if NEW_BOXES:
			dates = self.boxes['dates'].get_filters()
			if dates:
				filters['conditions'] = dates

			filetypes = self.boxes['filetypes'].get_filters()
			if filetypes:
				if 'conditions' in filters:
					filters['conditions']['conditions'].append(filetypes)
				else:
					filters['conditions'] = filetypes
"""
##		return filters


class StepBox(sidebar.FilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.StepBox')

class LayerBox(sidebar.FilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.LayerBox')

class StatusBox(sidebar.FilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.StatusBox')



	def build(self):
		super(StatusBox, self).build()
		self.hidePurgedCheckbox = QtGui.QCheckBox('Hide purge/omit')
		self.mainLayout.addWidget(self.hidePurgedCheckbox)
		self.hidePurgedCheckbox.clicked.connect(
		    lambda *x: self.signal_box_changed_2015.emit())

	def saveBoxSettings(self, caller=''): # version.Status
		settings = {'hide_purged': self.hidePurgedCheckbox.isChecked()}
		super(StatusBox, self).saveBoxSettings(caller='StatusBox.saveBoxSettings',
		                                       settings=settings)

	@qshot.swallow
	def applyBoxSettings(self): # version.Status
		super(StatusBox, self).applyBoxSettings()
		settings = self.boxSettings()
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
		filetypes = db.execute(filetypes_query)
		filetypes = sorted([x['_filetypes'] for x in filetypes])
		return filetypes


class ErrorBox(sidebar.FilterBox):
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
	                        'project': {'code':'solan2','id':409},
	                        'name':'solan2',
	                        'page_type':'Version'},
	              )
