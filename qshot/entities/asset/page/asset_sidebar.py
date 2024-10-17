import qshot
from qshot import constants as c
import qshot.api as api
from qshot.qt import QtGui
import qshot.qt.widgets.accordion as accordion
import qshot.qt.qtwidgets2 as qtw
accordion.AccordionWidget.NoDragDrop = True
from qshot import loggers
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
from qshot.gui.sidebar import sidebar_boxes
get_stuff = api.requests._asset_sidebar__get_stuff


class SideBar(sidebar.SideBar):
	page_type = 'Asset'
	_log = loggers.getLogger('qshot.gui.SIDEBAR.SideBar(Asset)')

	def _boxConfig2018(self):
		self = self
		bx18 = qshot.odict()

		if self.projectname=='qvisten_assets':
			return self._qvistenAssetBoxConfigTest()

		# ASSET TYPE
		assetTypes = get_stuff('type', self.projectname)
		assetTypes = [a['value'] for a in assetTypes if a['value']]
		bx18[c.sb_asset_type] = {
		    'boxClass': sidebar_boxes.ListFilterBox,
		    'what': 'type',
		    'entity_type': self.page_type,
		    'projectname': self.projectname,
		    'boxSuper': 'sidebar.Box',
		    'boxTitle': 'Asset Type',
		    'values': assetTypes
		}
		# ---------------------------------------------------------------------
		# ASSET SUBTYPE
		subtypes = get_stuff('subtype', self.projectname)
		subtypes = [a['value'] for a in subtypes if a['value']]
		bx18[c.sb_asset_subtype] = {
		    'boxClass': sidebar_boxes.ListFilterBox,
		    'what': 'subtype',
		    'entity_type': self.page_type,
		    'projectname': self.projectname,
		    'maximumHeight': 150,
		    'boxSuper': 'sidebar.Box',
		    'boxTitle': 'Asset SubType',
		    'values': subtypes
		}
		# ---------------------------------------------------------------------
		# TAGS
		tags = get_stuff('tags', self.projectname)
		bx18[c.sb_tags] = {
		    'boxClass': sidebar_boxes.TagFilterBox,
		    'values': tags,
		    'maximumHeight': 150,
		    'boxTitle': 'Tags',
		    'boxSuper': 'ListFilterBox'
		}
		# ---------------------------------------------------------------------
		# TASKS
		bx18[c.sb_tasks] = {
		    'boxClass': sidebar_box2.TaskFilterBox,
		    'entity_type': self.page_type,
		    'projectname': self.projectname,
		    'boxSuper': 'sidebar.Box',
		    'boxTitle': 'Tasks'
		}
		return bx18

	def _qvistenAssetBoxConfigTest(self):
		import qshot.gui.sidebar.sidebar_box_projex as sidebar_box_projex

		bx18 = qshot.odict()
		def projectGetter():
			pif = api._gui_find(
				'Asset',
				[['projectname', 'is_not', qshot.config.projects.ASSETLIB_IGNORE]],
				columns=['projectname'],
				qq_group_by=['projectname']
			)
			return sorted([
					ass['projectname'] for ass in pif
					if ass['projectname'] and 'delete' not in ass['projectname']
				],
				key=lambda x: str(x).lower()
			)

		bx18['projectname'] = {
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Project',
			'dataGetter': lambda **xx: projectGetter(),
		    'boxSuper': 'ListFilterBox',
			'height': 200
		}
		# ---------------------------------------------------------------------
		# ASSET TYPE
		def getAssetTypes(**xx):
			assetTypes = get_stuff('type', self.projectname)
			assetTypes = [a['value'] for a in assetTypes if a['value']]
			return assetTypes

		bx18[c.ASSET_TYPE] = {
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Asset Types',
			'dataGetter': getAssetTypes,
		    'boxSuper': 'ListFilterBox',
			'height': 200
		}
		# ---------------------------------------------------------------------
		# ASSET SUBTYPE
		def getAssetSubTypes(**xx):
			subtypes = get_stuff('subtype', self.projectname)
			subtypes = [a['value'] for a in subtypes if a['value']]
			return subtypes

		bx18['subtype'] = {
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Asset SubTypes',
			'dataGetter': getAssetSubTypes,
		    'boxSuper': 'ListFilterBox',
			'height': 200
		}
		# ---------------------------------------------------------------------
		# TAGS
		bx18[c.sb_tags] = {
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Tags',
			'dataGetter': lambda **xx: get_stuff('tags', self.projectname),
		    'boxSuper': 'ListFilterBox',
			'height': 200
		}
		# ---------------------------------------------------------------------

		boxCollapse = self.sideBarPrefs.get(c.sidebar_boxCollapsed, [])
		for code, conf in bx18.items():
			conf['boxCode'] = code
			conf['boxCollapse'] = code in boxCollapse
		return bx18

	def _afterSideBarBuild(self):
		# Projex boxes will be populated lazily, but not ready for that yet
		for box in self.gui.boxes.values():
			if hasattr(box, '_populateXListFilterBox'):
				box._populateXListFilterBox()

		self.hideOmit = qtw.CheckBox(
			self.gui, 'Hide Omitted',
			checked = True,
			clicked = lambda *x: self.sidebar_filters_changed.emit(),
		)
		self.gui.mainLayout.insertWidget(0, self.hideOmit)
		self.gui.mainLayout.insertWidget(3, QtGui.QLabel(''))


	def _setupBoxSignals(self):
		super(SideBar, self)._setupBoxSignals()
		if c.sb_asset_type in self.boxes:
			self.boxes[c.sb_asset_type].signal_box_changed_2015.connect(self.reloadSubtypes)

	def reloadSubtypes(self):
		selected_types = self.boxes[c.sb_asset_type].listWidget.selectedItems()
		selected_types = [x.text() for x in selected_types]
		self.boxes[c.sb_asset_subtype].load(selected_types)

	def getSidebarFilters(self, caller='?'):
		filters = self.get_standard_filters(caller)
		filters2 = super(SideBar, self).getSidebarFilters(caller)

		if self.projectname=='qvisten_assets' and filters:
			if filters2.get('conditions'):
				ign = qshot.config.projects.ASSETLIB_IGNORE
				filters2['conditions']['conditions']\
					.append(['projectname', 'is_not', ign])
			else:
				return {}
		try:
			if self.hideOmit.isChecked():
				if filters2:
					if filters2['conditions']=={'conditions': []}:
						filters2['conditions']['conditions'].append(['status', 'is_not', 'omt'])
					else:
						filters2['conditions']['conditions'][0]['conditions'].append(['status', 'is_not', 'omt'])
				else:
					filters2 = {'conditions': [['status', 'is_not', 'omt']]}
		except:
			qshot.report_exception(force=True)

		if not filters2 and self.projectname != 'qvisten_assets':
			filters2 = {'conditions': [['id', 'is_not', -1]]} # force showing all

		return filters2

	def _setTaskStatusesSameAsTaskGui(self, steps_statuses,
	                                            blockSignals=False): # @2qr2-1
		"""Only used by TaskStatus window"""
		self._log.debug('')
		self.boxes[c.sb_tasks].clearSelection(blockSignals=True)
		for step, status in steps_statuses.items():
			self.boxes[c.sb_tasks].setValues(step, None, status)
		if not blockSignals:
			self._emit_filters_changed('_change_task_status2')

	def _getSettingsData(self): # breakpoint
		sidebar.SideBar._getSettingsData(self)

	def applySidebarSettings(self): # breakpoint
		sidebar.SideBar.applySidebarSettings(self)

	def appPrefs_boxApplyState(self): # breakpoint
		sidebar.SideBar.appPrefs_boxApplyState(self)

if __name__ == '__main__':
	import qshot
	sidebar._demo(SideBar, qshot.sdict(**{'projectname': 'kutoppen',
	                                      'project': {'code':'kutoppen','id':999,
	                                                  'technique':'3d'},
	                                      'name':'kutoppen',
	                                      'page_type':'Asset'}))