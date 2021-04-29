import qshot
from qshot import constants as c
import qshot.api as api
from qshot.qt import QtGui, Qt
import qshot.qt.widgets.accordion as accordion
accordion.AccordionWidget.NoDragDrop = True
import qshot.loggers2 as loggers
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
getdata = api.requests._asset_sidebar__get_stuff


class SideBar(sidebar.SideBar):
	page_type = 'Asset'
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.SideBar(Asset)')

	def _boxConfig2018(self):
		self = self
		bx18 = qshot.odict()

		# ASSET TYPE
		assetTypes = getdata('type', self._projectname)
		assetTypes = [a['value'] for a in assetTypes if a['value']]
		bx18[c.sb_asset_type] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'what': 'type',
		    'entity_type': self.page_type,
		    'projectname': self._projectname,
		    'boxSuper': 'sidebar.Box',
		    'boxTitle': 'Asset Type',
		    'values': assetTypes
		}
		# ---------------------------------------------------------------------
		# ASSET SUBTYPE
		subtypes = getdata('subtype', self._projectname)
		subtypes = [a['value'] for a in subtypes if a['value']]
		bx18[c.sb_asset_subtype] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'what': 'subtype',
		    'entity_type': self.page_type,
		    'projectname': self._projectname,
		    'maximumHeight': 150,
		    'boxSuper': 'sidebar.Box',
		    'boxTitle': 'Asset Type',
		    'values': subtypes
		}
		##prj_w_subtypes = api.asset.AssetCache().get_projects_with_subtypes()
		##if self._projectname and self._projectname not in prj_w_subtypes:
		##	acc['asset_subtype'].hide()
		##acc['asset_subtype'].setCollapsed(True)
		# ---------------------------------------------------------------------
		# TAGS
		tags = getdata('tags', self._projectname)
		bx18[c.sb_tags] = {
		    'boxClass': sidebar_box2.TagFilterBox,
		    'values': tags,
		    'maximumHeight': 150,
		    'boxTitle': 'Tags',
		    'boxSuper': 'ListFilterBox'
		}
		##self.app18.registry.pagewidgets['tagListWidget'][key] = bx18[c.sb_tags]
		# ---------------------------------------------------------------------
		# TASKS
		bx18[c.sb_tasks] = {
		    'boxClass': sidebar_box2.TaskFilterBox,
		    'entity_type': self.page_type,
		    'projectname': self._projectname,
		    'boxSuper': 'sidebar.Box',
		    'boxTitle': 'Tasks'
		}

		boxCollapse = self.sideBarPrefs.get(c.sidebar_boxCollapsed, [])
		for code, conf in bx18.items():
			conf['boxCode'] = code
			conf['boxCollapse'] = code in boxCollapse
		return bx18

	def _setupBoxSignals(self):
		super(SideBar, self)._setupBoxSignals()
		self.boxes[c.sb_asset_type].signal_box_changed_2015.connect(self.reloadSubtypes)

	def reloadSubtypes(self):
		selected_types = self.boxes[c.sb_asset_type].listWidget.selectedItems()
		selected_types = [x.text() for x in selected_types]
		self.boxes['asset_subtype'].load(selected_types)

	def getSidebarFilters(self, caller='?'):
		filters = self.get_standard_filters(caller)
		filters2 = super(SideBar, self).getSidebarFilters(caller)

		if self._projectname=='qvisten_assets' and filters:
			ign = qshot.config.projects.ASSETLIB_IGNORE
			filters2['conditions']['conditions']\
			    .append(['projectname', 'is_not', ign])

		return filters2

	def _setTaskStatusesSameAsTaskGui(self, steps_statuses,
	                                            blockSignals=False): # @2qr2-1
		"""Only used by TaskStatus window"""
		self._debug('')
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