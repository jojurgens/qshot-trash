import datetime as dt
import qshot
from qshot import api, constants as c
from qshot.qt import QtGui, QtCore, Qt
import qshot.loggers2 as loggers
import qshot.lib.helpers as h
import qshot.qt.qthelpers as qth
import qshot.qt.widgets.lineEdit2 as lineEdit
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_filters as sbf
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
import qshot.gui.sidebar.sidebar_datebox as sidebar_datebox
import qshot.entities.assetfile.page.assetfile_sidebar_presets as filter_presets
import qshot.entities.assetfile.page.assetfile_browse_folders as folderlist
import qshot.config.tasks as config_tasks


class SideBarTabWidget(QtGui.QTabWidget):
	def __init__(self, parent, **kwargs):#, secretArgument=None):
		super(SideBar, self).__init__(parent)
		self.sideBarWidget = self
		self.setTabPosition(QtGui.QTabWidget.West)

		self.main = MainSideBar(self, **kwargs)
		self.addTab(self.main.sideBarWidget, ' Filters ')

		self.sidebar_filters_changed = self.main.sidebar_filters_changed

		self.folderList = folderlist.FolderBrowseWidget(self, kwargs['config_page']['project'])
		self.addTab(self.folderList, ' Folders ')
		self.addTab(QtGui.QPushButton('shithead'), ' Assets ')
		self.addTab(QtGui.QPushButton('fuckyou'), ' Sequences ')

	@property
	def sideBarPrefs(self):
		return self.main.sideBarPrefs

	@property
	def mainLayout(self):
		return self.main.sideBarWidget.mainLayout

	def getSidebarFilters(self, *x, **xx):
		return self.main.getSidebarFilters(*x, **xx)


class MainSideBar(sidebar.SideBar):
	page_type = 'Assetfile'

	def __init__(self, *args, **kwargs):
		super(MainSideBar, self).__init__(*args, **kwargs)
		self.layers = {}

	def _boxConfig2018(self):
		bx18 = qshot.odict()

		bx18['textSearch'] = {
		    'boxClass': TextSearchBox,
		    'boxTitle': 'Text Search',
		    'objectName': self.objectName()+'/box/textSearch',
		    'maximumHeight': 100,
		    'boxSuper': 'ComboRows',
		    'boxCollapse': True,
		}

		# Step
		steps3 = config_tasks.get_steps('Asset', self.config_page['projectname'])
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
		    'boxClass': sidebar_datebox.GalleryDateBox,
		    'boxTitle': 'Date',
		    'what': c.sb_date2,
		    'APPX': self.app18
		}
		# STATUS
		statuses = config_tasks.GALLERY_STATUSES.statuses()
		statuses = [(st.name, st.icon) for st in statuses]

		bx18[c.sbv_status] = {
		    'boxClass': StatusBox,
		    'values': statuses,
		    'boxSuper': 'ListFilterBox',
		    'boxCollapse': False
		}

		bx18['_filetypes'] = {
		    'boxClass': MiscDataBox,
		    'boxTitle': 'Misc',
		    'objectName': self.objectName()+'/box/miscData',
		    'maximumHeight': 100,
		    'boxSuper': 'ComboRows',
		    'boxCollapse': True,
		}
##		# ---------------------------------------------------------------------
##		# TAGS
##		import qshot.api.requests as requests
##		tags = requests._sidebar_get_stuff('Version', 'tagstr',
##		                                   self.config_page['project']['code'])
##		bx18[c.sb_tags] = {
##		    'boxClass': sidebar_box2.TagFilterBox,
##		    'objectName': self.objectName()+'/box/tags',
##		    'values': tags,
##		    'maximumHeight': 150,
##		    'boxTitle': 'Tags',
##		    'boxSuper': 'ListFilterBox',
##		    'boxCollapse': True,
##		}
##		# ---------------------------------------------------------------------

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

##	def _addPresetCombo(self):
##		self.presetWidget = QtGui.QWidget(self.DADDY)
##
##		label = QtGui.QLabel('Filter Presets:')
##		label.setFixedWidth(70)
##		self.presetCombo = QtGui.QComboBox(self.DADDY)
##		self.presetCombo.addItem('None')
##		for name in filter_presets.PRESET_NAMES:
##			self.presetCombo.addItem(name)
##		self.presetCombo.currentIndexChanged.connect(
##		    lambda idx: filter_presets.presetMenuChanged(self))
##
##		lay = QtGui.QHBoxLayout(self.presetWidget)
##		lay.setContentsMargins(10,0,20,7) # ltrb
##		lay.addWidget(label)
##		lay.addWidget(self.presetCombo)
##		self.mainLayout.addLayout(lay)
##		self.mainLayout.insertWidget(0, self.presetWidget)

##	def _afterSideBarBuild(self):
##		sidebar.SideBar._afterSideBarBuild(self) # super

##		if self.config_page['project']['status']=='Active':
##			# There's no point showing preset combo on finished projects, since task will all be done
##			self.gui._addPresetCombo()
##
##			settings = self.side BarSavedPrefs
##			if 'preset' in settings and settings['preset'] in filter_presets.PRESET_NAMES:
##				qth.setValue2(self.presetCombo, settings['preset'])

##	def applySidebarSettings(self, *args, **kwargs): # breakpoint
##		sidebar.SideBar.applySidebarSettings(self, *args, **kwargs) # breakpoint

	def getSidebarFilters(self, caller='', extraFilters=None): # overridden by task_sidebar
		self._log.debug('%s-SideBar.get_filters() - called from %s' \
		           % (self.config_page['page_type'], caller))
		return sbf.getSidebarFilters(self, caller, extraFilters)

SideBar = MainSideBar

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
		self.hidePurgedCheckbox.cbClicked.connect(
		    lambda: self.signal_box_changed_2015.emit())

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


import qshot.entities.shot.page.shot_sidebox_shotdata as shotdatabox
class MiscDataBox(shotdatabox.Box_ShotData):

	def __init__(self, *args, **kwargs):
		super(MiscDataBox, self).__init__(*args, **kwargs)
		self._textSearchColumnNames = [['Path', 'path_origin']]

	def _getFilterRowConfigs(self):
		config = [
		    {'code':'format', 'label':'File Type',   'values': getFormats(1003)},
		    ]
		self._applyRowDefaults(config)
		return config


class TextSearchBox(shotdatabox.Box_ShotData):

	def buildBox(self):
		self.widgets = {}
		self.mainLayout = QtGui.QVBoxLayout(self)
		self.mainLayout.setContentsMargins(5, 10, 5, 10) # l t r b
		self.setLayout(self.mainLayout)

		for label, key in [('File Path', 'path_origin'), ('File Name', 'code'),
		                   ('Asset Name', 'assetname')]:
			widget = lineEdit.FunkyLineEdit(self)
			widget.setPlaceholderText(label)
			widget.funkyTextEditDone.connect(lambda *x: self.onChanged())
			self.mainLayout.addWidget(widget)
			self.widgets[key] = widget

	def getGuiValues(self):
		return dict((k, widget.text()) for k, widget in self.widgets.items())

	def getCondition(self, caller='?'):
		guiValues = dict((k,v) for k, v in self.getGuiValues().items() if v)
		if not guiValues:
			return {}

		filters = []
		for key, value in guiValues.items():
			if key=='assetname':
				ids = api.execute_query(("SELECT id FROM Asset WHERE project_id={0} "
					                     " AND code LIKE '%{1}%' AND retired=0")
					                     .format(self.config_page.project['id'], value))
				filters.append(['asset_id', 'is', [x['id'] for x in ids]])
			else:
				filters.append([key, 'contains', value])

		return {
	        'operator': 'all',
	        'hello': 'TextSearchBox.getCondition',
	        'conditions': filters
	    }

	def filterRowConfigs(self):
		return {}

	@qshot.catch_errors
	def appPrefs_boxApplyState(self, settings=None, blockSignals=True, caller=''):  # ComboFilterBox
		assert isinstance(settings, (type(None), dict))
		assert isinstance(blockSignals, bool)
		assert isinstance(caller, basestring)
		self._log.nag('')
		settings = settings or self._appPrefsPassToBox
		for key, text in settings.items():
			widget = self.widgets.get(key) #self.getWidget(key)
			if widget:
				qth.setValue2(widget, text)
		if not blockSignals:
			self.onChanged()


def getFormats(project_id):
	filetypes_query = (('SELECT `format` FROM Assetfile WHERE project_id=%s'
                      ' AND retired = 0 GROUP BY `format`')\
                       % project_id)
	filetypes = api.execute_query(filetypes_query)
	filetypes = sorted([x['format'] for x in filetypes])
	return filetypes


if __name__ == '__main__':
	prj = {'code':'sabeltann','id':1003,
	       'technique':'3d', 'status': 'Active'}
	ARGS = qshot.sdict(
	    projectname = 'sabeltann',
	    project = prj,
	    page_type ='Assetfile')
	sidebar._demo(SideBar, ARGS)
