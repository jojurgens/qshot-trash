import qshot
from qshot import constants as c
from qshot.qt import QtGui, QtCore, Qt
import qshot.loggers as loggers
import qshot.lib.helpers as h
import qshot.qt.qthelpers as qth
import qshot.api.db as db
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
#import qshot.gui.sidebar.sidebar_seqlist as sidebar_seqlist
import qshot.gui.sidebar.sidebar_datebox as sidebar_datebox
import qshot.entities.assetfile.page.assetfile_sidebar_presets as filter_presets
import qshot.config_tasks as config_tasks


class SideBarGui(sidebar.SideBarGui):
	def _boxConfig2018(self):
		THIS = self
		DADDY = self.DADDY

		bx18 = qshot.odict()

		##import qshot.gui.sidebar.sidebar_seqlist as sb
		##bx18['seqlist'] = {'boxClass': sb.Box_SeqList,
		##                   'boxTitle': 'Sequence'}

		# ---------------------------------------------------------------------
		# Step
		steps3 = config_tasks.get_steps3('Asset', self.config_page['projectname'])

		### HACK @049231 - show render step, not light
		##if not any([x['code']=='render' for x in steps3])\
		##   and any([x['code']=='light' for x in steps3]):
		##	for i, x in enumerate(steps3):
		##		if x['code']=='light':
		##			steps3[i] = config_tasks.STEPS3.get('Shot', step='render')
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
		    'APPX': self.DADDY.app18
		}
		# STATUS
		statuses = config_tasks.GALLERY_STATUSES.statuses()
		statuses = [(st.name, st.icon) for st in statuses]

		bx18[c.sbv_status] = {
		    'boxClass': StatusBox,
		    'values': statuses,
		    'boxSuper': 'ListFilterBox'
		}
		# ---------------------------------------------------------------------
		# TASKS
		#bx18[c.sb_tasks] = {
		#    'boxClass': sidebar_box2.TaskFilterBox,
		#    'entity_type': 'Asset',
		#    'projectname': DADDY._projectname,
		#    'objectName': DADDY.objectName()+'/box/TaskFilters',
		#    'boxSuper': 'sidebar.Box',
		#    'boxTitle': 'Tasks'
		#}
		# ---------------------------------------------------------------------
        ##
		##if any([x[0]=='Render' for x in steps3]): # dbconfig
		##	bx18[c.sbv_layer] = self._boxConf2018_layers(steps3)
        ##
		# ---------------------------------------------------------------------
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


import qshot.entities.shot.page.shot_sidebox_shotdata as shotdatabox
class MiscDataBox(shotdatabox.Box_ShotData):

	def __init__(self, *args, **kwargs):
		super(MiscDataBox, self).__init__(*args, **kwargs)
		self._textSearchColumnNames = [['Path', 'path_origin']]

	def _getFilterRowConfigs(self): #
		weeks = [str(i) for i in range(1, 15)]
		weeks.append('666')
		import qshot.entities.shot.shot_help as hlp
		def tip(key):
			return hlp.COLUMNS.get(key, '')

		# BUG @934820: Several args implemented but dont work properly yet
		# (checkableCombo, negate/showOperatorButton) - gui elelemnts should be hidden

		config = [
		    {'code':'format', 'label':'File Type',   'values': getFormats(1003)},
		    ##{'code':'sched_dop',  'label':'DOP',        'values': ['Morten.s','Janne','Morten.S/Janne','Alvaro']},
		    ##{'code':'shoot_week', 'label':'Shoot Week', 'values': [str(i) for i in range(1, 52)]},
            ##
		    ##{'code':'rotate',     'label':'Rotate',     'values':  ['0','180'],
		    ## 'checkableCombo': False, 'anyNoneClauses': False, 'negate': False},
            ##
		    ##{'code':'subshots',     'label':'SubShots',
		    ## 'values':  ['Not Parent/SubShot',
		    ##             'Parent',
		    ##             'SubShots',
		    ##             'Not SubShot',
		    ##             'Parent+SubShots'],
		    ## 'checkableCombo': False, 'anyNoneClauses': False, 'negate': False},
            ##
		    ##{'code': 'shoot_started', 'label': 'Shoot Start',
		    ## 'widgetType': 'date', 'tip': tip('shoot_started'),
		    ## 'start': dt.date(2014,8,1),  'end': dt.date(2018,2,1)},
            ##
		    ##{'code': 'shoot_finished', 'label': 'Shoot Finish',
		    ## 'widgetType': 'date', 'tip': tip('shoot_finished'),
		    ## 'start': dt.date(2014,8,1),  'end': dt.date(2018,2,1)}
		    ]
		self._applyRowDefaults(config)
		return config

	def _buildTextSearchWidget(self):
		# build the combo, the hide it. Easier compatibility with shot box
		self.textSearchColumns = QtGui.QComboBox()
		self.textSearchColumns.setObjectName(self.objectName()+'/textSearchColumns-82382')
		self.textSearchColumns.setFocusPolicy(Qt.NoFocus)
		#for name, code in self._textSearchColumnNames:
		self.textSearchColumns.addItem('Path')
		row = self._add_label_widget_pair('File Path', self.textSearchColumns)
		row.hide()
		# text search ClearableLineEdit
		import qshot.qt.widgets.lineEdit2 as lineEdit
		self.textSearch = lineEdit.FunkyLineEdit(self)
		self.textSearch.setPlaceholderText('File Path')
		self.textSearch.funkyTextEditDone.connect(lambda *x: self.onChanged())
		self.mainLayout.addWidget(self.textSearch)
		self.widgets.append(self.textSearch)

		def onChangeSearchColumn(*x):
			self._log.debug('')
			if self.textSearch.text():
				self.onChanged()
		self.textSearchColumns.currentIndexChanged.connect(onChangeSearchColumn)

##		for widget in (row, row.label, self.textSearch, self.textSearchColumns):
##			tip = qshot.help.shot_sidebar_shotdata_textsearch
##			widget.setToolTip(tip)
##			widget.setStatusTip(qshot.help.strip_html(tip))

def getFormats(project_id):
	filetypes_query = (('SELECT `format` FROM Assetfile WHERE project_id=%s'
                      ' AND retired = 0 GROUP BY `format`')\
                       % project_id)
	filetypes = db.execute(filetypes_query)
	filetypes = sorted([x['format'] for x in filetypes])
	return filetypes


if __name__ == '__main__':
	sidebar._demo(SideBar, {'projectname': 'solan2',
	                        'project': {'code':'solan2','id':409, 'technique':'3d'},
	                        'name':'solan2',
	                        'page_type':'Version'})
