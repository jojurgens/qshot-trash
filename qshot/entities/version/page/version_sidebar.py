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
import qshot.config_tasks as config_tasks


class SideBarGui(sidebar.SideBarGui):

	def _addItems(self):
		THIS = self
		DADDY = self.DADDY
		ADD = THIS.accordion_widget.addItem
		boxes, accordions = DADDY.boxes, DADDY.accordions

		# Sequences
		boxes['seqlist'] = sidebar_seqlist.Box_SeqList(DADDY,
		                                               DADDY.objectName()+'/box/seqlist',
		                                               self.config_page)
		accordions['seqlist'] = ADD('seqlist', 'Sequence', boxes['seqlist'], False)

		# ----------------------------------------------------------------------
		# Step
		steps3 = config_tasks.get_steps3('Shot', self.config_page['projectname'], playable=True)

		# HACK @049231 - show render step, not light
		if not any([x['code']=='render' for x in steps3])\
		   and any([x['code']=='light' for x in steps3]):
			for i, x in enumerate(steps3):
				if x['code']=='light':
					steps3[i] = config_tasks.STEPS3.get('Shot', step='render')

		steps3 = [(st.name, st.icon) for st in steps3]

		DADDY.boxes['step'] = StepBox(DADDY, 'step',
		                             objectName = DADDY.objectName()+'/box/step',
		                             values = steps3,
		                             setHeightFromItemCount=True) # used to be 90, with less steps on none-knutsen

		DADDY.accordions['step'] = ADD('step', 'Pipeline Step', DADDY.boxes['step'], False)

		# ----------------------------------------------------------------------
		# Layers
		if any([x[0]=='Render' for x in steps3]):
			query = ("SELECT layer FROM Version WHERE project_id='%i' "
				     "AND layer IS NOT NULL AND layer!='' AND retired=0 "
				     "GROUP BY layer ORDER BY layer") % self.config_page['project']['id']
			all_layers = db.execute(query, query_name='version._sidebar>get layers')
			all_layers = [x['layer'] for x in all_layers]

			layers = []
			for layer in all_layers:
				if 'fix' in layer:
					if 'fix*' not in layers:
						layers.append('fix*')
					continue
##				if 'bg_' in layer['layer'] or '_b2g' in layer['layer'] or layer['layer']=='bg':
				if 'bg_' in layer or '_b2g' in layer or layer=='bg':
					if 'bg*' not in layers:
						layers.append('bg*')
					continue
##				if layer['layer'] in ('foam','smoke','splash',):
##					if 'misc*' not in layers:
##						layers.append('misc*')
##					continue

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

			DADDY.boxes['layer'] = LayerBox(DADDY, 'layer',
										   values=layers,
			                               objectName=DADDY.objectName()+'/box/layer',
			                               setHeightFromItemCount=True)
			DADDY.accordions['layer'] = ADD('layer', 'Render Layer', DADDY.boxes['layer'], False)

		# ----------------------------------------------------------------------
		# status
		statuses = config_tasks.get_statuses('Version', self.config_page['projectname'])
		statuses = [(st.name, st.icon) for st in statuses]

		DADDY.boxes['status'] = StatusBox(DADDY, 'status',
		                                 values = statuses,
		                                 objectName = DADDY.objectName()+'/box/status',
		                                 setHeightFromItemCount=True)

		DADDY.accordions['status'] = ADD('status', 'Status', DADDY.boxes['status'], False)

		# ----------------------------------------------------------------------

		# render date
		DADDY.boxes['dates'] = task_sidebar_box.DateBox2(DADDY, 'dates', APPX=self.appx)
		accordions['dates'] = ADD('dates', 'Dates', boxes['dates'], False)

		# ----------------------------------------------------------------------
		# The error box causes crash every time. Deal with later
##		errors = ErrorBox.fetchValues(self.config_page['project']['id'])
##		box = ErrorBox(DADDY, '_errors', values=errors,
##		               objectName = self._WIDGETNAMEX+'/box/errors',
##		               setHeightFromItemCount=True)
##		box.listWidget.setSelectionMode(QtGui.QAbstractItemView.SingleSelection)
##		accordions['errors'] = ADD('errors', 'Errors', box, False)
##		DADDY.boxes['errors'] = box

		# ----------------------------------------------------------------------

		# filetype
		filetypes = FileTypeBox.fetchValues(self.config_page['project']['id'])
		DADDY.boxes['filetypes'] = FileTypeBox(DADDY, '_filetypes',
		                                      values=filetypes,
	                                          objectName = DADDY.objectName()+'/box/filetypes',
		                                      setHeightFromItemCount=True)
		accordions['filetypes'] = ADD('filetypes', 'File Types', boxes['filetypes'], False)

		# ----------------------------------------------------------------------

		# tasks
		boxes['tasks'] = sidebar.Box_TaskFilters(DADDY,
		                                         entity_type = DADDY.page_type,
		                                         projectname = DADDY._projectname,
		                                         config_page = self.config_page,
		                                         objectName  = DADDY.objectName()+'/box/TaskFilters')
		accordions['tasks'] = ADD('tasks', 'Tasks', boxes['tasks'], False)
		accordions['tasks'].setTitle('Shot Tasks')


		# ----------------------------------------------------------------------

		# TAGS
		import qshot.api.requests as requests
		tags = requests._sidebar_get_stuff('Version', 'tagstr',
		                                   self.config_page['project']['code'])
		DADDY.boxes['tags'] = sidebar.FilterBox(DADDY, 'tagstr',
		                                       values = tags,
		                                       objectName = DADDY.objectName()+'/box/tags',
		                                       setHeightFromItemCount=True)
		DADDY.accordions['tags'] = ADD('tags', 'Tags', DADDY.boxes['tags'], False)


class SideBar(sidebar.SideBar):
	page_type = 'Version'
	_guiClass = SideBarGui
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.SideBar(Version)')

	def __init__(self, *args, **kwargs):
		super(SideBar, self).__init__(*args, **kwargs)
		self.layers = {}


	def _after_build(self):
		super(SideBar, self)._after_build()

		if not self.boxes['tags'].has_filters():
			self.accordions['tags'].setCollapsed(True)
		if not self.boxes['status'].has_filters():
			self.accordions['status'].setCollapsed(True)
		if not self.boxes['tasks'].has_filters():
			self.accordions['tasks'].setCollapsed(True)

		self.accordions['dates'].setCollapsed(True)
		self.accordions['filetypes'].setCollapsed(True)


	def getSidebarFilters(self, caller='?'):
		filters = super(SideBar, self).getSidebarFilters(caller)
		if filters.get('custom_search_filter', None):
			return filters
		import qshot.entities.version.page.version_actions as version_actions
		return version_actions.scratch_getSidebarFilters(self, filters)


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
	                        'project': {'code':'solan2','id':409, 'technique':'3d'},
	                        'name':'solan2',
	                        'page_type':'Version'},
	              )
