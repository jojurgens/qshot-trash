import qshot
from qshot import api, constants as c
from qshot.qt import QtGui, QtCore, Qt
from qshot import loggers
import qshot.lib.helpers as h
import qshot.qt.qthelpers as qth
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
import qshot.gui.sidebar.sidebar_datebox as sidebar_datebox

import qshot.gui.sidebar.sidebar_seqlist2 as sidebar_seqlist
##if qshot.DEBUGMODE:
##	import qshot.gui.sidebar.sidebar_seqlist2 as sidebar_seqlist
##else:
##	import qshot.gui.sidebar.sidebar_seqlist as sidebar_seqlist

import qshot.entities.version.page.version_filter_presets as filter_presets
import qshot.config.tasks as config_tasks
from qshot.qsix import map2


class SideBarGui(sidebar.SideBarGui):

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
		lay.setContentsMargins(10,0,20,7) # ltrb
		lay.addWidget(label)
		lay.addWidget(self.presetCombo)
		self.mainLayout.addLayout(lay)
		self.mainLayout.insertWidget(0, self.presetWidget)


PROJEX_PROJECTBOX = True
import qshot.gui.sidebar.sidebar_box_projex as sidebar_box_projex

class ProjectBox(sidebar_box_projex.XTreeFilterBox):
	def populate(self, *x, **xx):
		from qshot.api import execute_query
		from qshot.api.cache import ProjectCache2
		from qshot.api.project import get_project_icon
		active_projects = ProjectCache2.active_projects
		active_projects_with_versions = execute_query(
			'SELECT project_id FROM Version'
			' WHERE project_id IN (%s)'
			' AND retired != 1'
			' GROUP BY project_id'
			% ','.join(map2(str, [x.id for x in  active_projects]))
		)
		active_projects_with_versions \
			= [x['project_id'] for x in active_projects_with_versions]
		result = []
		for x in ProjectCache2.active_projects:
			if x.id in active_projects_with_versions \
			   and x.code not in ('BANAN', 'heltsuper'):
				icon = get_project_icon(x)
				entry = {
					'code': x['code'],
					'name': x['name'],
					'project_id': x['id'],
					'icon': icon.QIcon if icon else None
				}
				result.append(entry)
		super(ProjectBox, self).populate(result)

	def getCondition(self, caller='?', ignore=None, returnEmpty=False):
		return super(ProjectBox, self).getCondition(caller, ignore, returnEmpty)

	def getGuiValues(self):
		filter_operator = getattr(self, '_filter_operator', 'is')
		values = [x['project_id'] for x in self.listWidget.selectedData()]
		return {self.what: {'code': self.what,
		                    'enabled': True,
		                    'negate': False,
		                    'operator': filter_operator,
		                    'value': values}}


class SideBar(sidebar.SideBar):
	page_type = 'Version'
	_guiClass = SideBarGui

	_defaultCollapseState = {
	    'seqlist': False,
	    'step': False,
	    'dates': False,
	    c.sb_tasks: True,
	    'layer': True,
	    'status': True,
	    'errors': True,
	    '_filetypes': True,
	    c.sb_tags: True,
	    'blast_version': True
	}

	def __init__(self, *args, **kwargs):
		if PROJEX_PROJECTBOX:
			self.getterArgs = None
		super(SideBar, self).__init__(*args, **kwargs)
		self.layers = {}

	def _boxConfig2018(self):
		bx18 = qshot.odict()
		if self.config_page['projectname']=='all_versions' and PROJEX_PROJECTBOX:
			bx18['project_id'] = {
				'boxClass': ProjectBox,
				'boxTitle': 'Project',
				'boxSuper': 'ListFilterBox',
				'height': 200
			}
		else:
			bx18['seqlist'] = {'boxClass': sidebar_seqlist.Box_SeqList,
							   'boxTitle': 'Sequence'}

		# ---------------------------------------------------------------------
		# DATES
		bx18[c.sb_date2] = {
		    'boxClass': sidebar_datebox.VersionDateBox,
		    'boxTitle': 'Date',
		    'what': c.sb_date2,
		    'APPX': self.app18
		}
		# ---------------------------------------------------------------------
		# Step
		steps3 = config_tasks.get_steps('Shot', self.config_page['projectname'], playable=True)

		# HACK @049231 - show render step, not light
		# 2019-01-01 this is still in use
		# 2022-10-03 yep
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
		# STATUS
		statuses = config_tasks.get_statuses('Version', self.config_page['projectname'])
		statuses = [(st.name, st.icon) for st in statuses]

		bx18[c.sbv_status] = {
		    'boxClass': StatusBox,
		    'values': statuses,
		    'maximumHeight': 200,
		    'boxSuper': 'ListFilterBox'
		}
		# ---------------------------------------------------------------------
		# TASKS
		bx18[c.sb_tasks] = {
		    'boxClass': sidebar_box2.TaskFilterBox,
		    'entity_type': self.page_type,
		    'projectname': self.projectname,
		    'objectName': self.objectName()+'/box/TaskFilters',
		    'boxSuper': 'sidebar.Box',
		    'boxTitle': 'Tasks'
		}
		# ---------------------------------------------------------------------
		# LAYERS
		if any([x[0]=='Render' for x in steps3]): # dbconfig
			bx18[c.sbv_layer] = self._addLayerBox(steps3)
		# ---------------------------------------------------------------------
		# FILE TYPES
		filetypes = FileTypeBox.fetchValues(self.config_page['project']['id'])
		bx18['_filetypes'] = {
		    'boxClass': FileTypeBox,
		    'boxTitle': 'File Types',
		    'objectName': self.objectName()+'/box/filetypes',
		    'values': filetypes,
		    'maximumHeight': 150,
		    'boxSuper': 'ListFilterBox'
		}
		# ---------------------------------------------------------------------
		# TAGS
		import qshot.api.requests as requests
		tags = requests._sidebar_get_stuff('Version', 'tagstr',
		                                   self.config_page['project']['code'])
		bx18[c.sb_tags] = {
		    'boxClass': sidebar_box2.TagFilterBox,
		    'objectName': self.objectName()+'/box/tags',
		    'values': tags,
		    'maximumHeight': 150,
		    'boxTitle': 'Tags',
		    'boxSuper': 'ListFilterBox'
		}

		# ROTATE
		bx18['blast_version'] = {
			'boxClass': BlastVersion,
			'boxTitle': 'Blast Version',
			'objectName': self.objectName()+'/box/blastVersion',
			'values': ['-1', '0', '1', '66'],
			'maximumHeight': 50,
			'boxSuper': 'ListFilterBox'
		}
		return bx18

	def _addLayerBox(self, steps3):
		layers = []
		query = ("SELECT layer FROM Version WHERE project_id='%i' "
	             "AND layer IS NOT NULL AND layer!='' AND retired=0 "
	             "GROUP BY layer ORDER BY layer") % self.config_page['project']['id']
		all_layers = api.execute_query(query, query_name='version._sidebar>get layers')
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
	        'objectName': self.objectName()+'/box/layers',
	        'values': layers,
			'maximumHeight': 200,
	        'boxSuper': 'ListFilterBox'
	    }

	def _afterSideBarBuild(self):
		sidebar.SideBar._afterSideBarBuild(self) # super

		if self.config_page['project']['status']=='Active':
			# There's no point showing task filters on finished projects,
			# since tasks will all be done
			self.gui._addPresetCombo()

			settings = self.sideBarPrefs
			if 'preset' in settings and settings['preset'] in filter_presets.PRESET_NAMES:
				qth.setValue2(self.presetCombo, settings['preset'])

		if PROJEX_PROJECTBOX:
			self.populateBoxes()

	if PROJEX_PROJECTBOX:
		def populateBoxes(self, forceRefresh=False):
			# Experiment
			getterArgs = {}
			if self.getterArgs != getterArgs or forceRefresh:
				for box in self.boxes.values():
					if hasattr(box, '_populateXListFilterBox'):
						box._populateXListFilterBox(**getterArgs)
			self.getterArgs = getterArgs

	def applySidebarSettings(self):
		prefs = self.sideBarPrefs
		if not prefs.get('prefsOverride-2022-10-03-sidebar_boxCollapsed'):
			prefs.pop(c.sidebar_boxCollapsed, None)
			prefs['prefsOverride-2022-10-03-sidebar_boxCollapsed'] = True
		super(SideBar, self).applySidebarSettings()


class StepBox(sidebar_box2.ListFilterBox):
	_log = loggers.getLogger('qshot.gui.SIDEBAR.StepBox')


class LayerBox(sidebar_box2.ListFilterBox):
	_log = loggers.getLogger('qshot.gui.SIDEBAR.LayerBox')


class StatusBox(sidebar_box2.ListFilterBox):
	_log = loggers.getLogger('qshot.gui.SIDEBAR.StatusBox')
	def __init__(self, *args, **kwargs):
		super(StatusBox, self).__init__(*args, **kwargs)

	def buildBox(self):
		super(StatusBox, self).buildBox()
		self.hidePurgedCheckbox = QtGui.QCheckBox('Hide purge/omit')
		self.mainLayout.addWidget(self.hidePurgedCheckbox)
		self.hidePurgedCheckbox.clicked.connect(
		    lambda *x: self.signal_box_changed_2015.emit({}))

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

	def saveBoxSettings(self, caller=''): # version.Status
		settings = {'hide_purged': self.hidePurgedCheckbox.isChecked()}
		super(StatusBox, self).saveBoxSettings(caller='StatusBox.saveBoxSettings',
		                                       settings=settings)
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
		filetypes = api.execute_query(filetypes_query)
		filetypes = sorted([x['_filetypes'] for x in filetypes if x])
		return filetypes


class BlastVersion(sidebar_box2.ListFilterBox):
	def get_filters(self):
		values = [x.text() for x in self.listWidget.selectedItems()]
		if values:
			return {'conditions': [['blast_version', 'is', values]],
			        'operator': 'any'}
		else:
			return {}

	@classmethod
	def fetchValues(self, project_id):
		return [-1, 0, 1, 66]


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
		result = api.execute_query(filetypes_query)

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
	                        'project': {'code':'sabeltann','id':1003, 'technique':'3d', 'status': 'Active'},
	                        'name':'solan2',
	                        'page_type':'Version'})
