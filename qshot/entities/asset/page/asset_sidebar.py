import qshot
from qshot import constants as c
import qshot.api as api
from qshot.qt import QtGui, Qt
import qshot.qt.widgets.accordion as accordion
accordion.AccordionWidget.NoDragDrop = True
import qshot.loggers as loggers
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
getdata = api.requests._asset_sidebar__get_stuff



class SideBarGui(sidebar.SideBarGui):
	#_log = loggers.register_logger(_LOGNAME+'SideBar')

	def _boxConfig2018(self):
		DADDY = self.DADDY
		bx18 = qshot.odict()

		# ASSET TYPE
		assetTypes = getdata('type', DADDY._projectname)
		assetTypes = [a['value'] for a in assetTypes if a['value']]
		bx18[c.sb_asset_type] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'what': 'type',
		    'entity_type': DADDY.page_type,
		    'projectname': DADDY._projectname,
		    'objectName': DADDY._WIDGETNAMEX+'/box/assetType2',
		    'boxSuper': 'sidebar.Box',
		    'boxTitle': 'Asset Type',
		    'values': assetTypes
		}
		# ---------------------------------------------------------------------
		# ASSET SUBTYPE
		subtypes = getdata('subtype', DADDY._projectname)
		subtypes = [a['value'] for a in subtypes if a['value']]
		bx18['asset_subtype'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'what': 'subtype',
		    'entity_type': DADDY.page_type,
		    'projectname': DADDY._projectname,
		    'objectName': DADDY._WIDGETNAMEX+'/box/assetType2',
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
		tags = getdata('tags', DADDY._projectname)
		bx18[c.sb_tags] = {
		    'boxClass': sidebar_box2.TagFilterBox,
		    'objectName': self.DADDY.objectName()+'/box/tags',
		    'values': tags,
		    'maximumHeight': 150,
		    'boxTitle': 'Tits',
		    'boxSuper': 'ListFilterBox'
		}
		##self.app18.registry.pagewidgets['tagListWidget'][key] = bx18[c.sb_tags]
		# ---------------------------------------------------------------------
		# TASKS
		bx18[c.sb_tasks] = {
		    'boxClass': sidebar_box2.TaskFilterBox,
		    'entity_type': DADDY.page_type,
		    'projectname': DADDY._projectname,
		    'objectName': DADDY._WIDGETNAMEX+'/box/assetType2',
		    'boxSuper': 'sidebar.Box',
		    'boxTitle': 'Asset Type'
		}
		##self.f_with_thumbnails = QtGui.QCheckBox('With Thumbnails')
		##self.f_with_paths = QtGui.QCheckBox('With Path')
		##layout = self.gui.accordion_widget.widget().layout()
		##for i, cb in enumerate([self.f_with_thumbnails, self.f_with_paths]):
		##	layout.insertWidget(i+3, cb)
		##	cb.clicked[bool].connect(lambda: self.sidebar_filters_changed.emit())

		boxCollapse = self.appPrefs_sidebarSavedSettings.get(c.sidebar_boxCollapsed, [])
		for code, conf in bx18.items():
			conf['boxCode'] = code
			conf['boxCollapse'] = code in boxCollapse
		return bx18


class SideBar(sidebar.SideBar):
	page_type = 'Asset'
	_guiClass = SideBarGui
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.SideBar(Asset)')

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
		# try to return just standard result from super's getSidebarFilters and see how it goes
		return filters2

		clauses = filters2['conditions']['conditions']
		if filters.get('custom_search_filter', None):
			return filters

		asset_type = self.boxes[c.sb_asset_type].listWidget.selectedItems()
		asset_type = [x.text() for x in asset_type]

		tags = self.boxes[c.sb_tags].listWidget.selectedItems()
		tags = [x.text() for x in tags]

		subtype = self.boxes['asset_subtype'].listWidget.selectedItems()
		subtype = [x.text() for x in subtype]

		#text_search = self.SEARCH_FIELD_UGLY_HACK.text()

		conditions, linked = {}, {}
		if asset_type or subtype or tags:
			conditions = {'operator': 'and', 'conditions': []}
			if asset_type:
				conditions['conditions'].append(['type', 'is', asset_type])
			if tags:
				conditions['conditions'].append(['tagstr', 'is', tags])
			if subtype:
				conditions['conditions'].append(['subtype', 'is', subtype])

		linked_tasks = self.boxes['taskfilters'].content\
		                        .getCondition('assetfile.SideBar.get_filters')
		if linked_tasks:
			linked = {'Task': linked_tasks}

		if conditions:
			filters['conditions'] = conditions
		if linked:
			filters['qq_linked'] = linked

		with_thumbnail = self.f_with_thumbnails.isChecked()
		with_path = self.f_with_paths.isChecked()
		if with_path or with_thumbnail:
			filters['custom_filters'] = {'with_thumbnail': with_thumbnail,
			                             'with_path': with_path}

		return filters

	def has_filters(self):
		self._log.debug('')
		return self.get_filters('has_filters') != {}

if __name__ == '__main__':
	import qshot
	sidebar._demo(SideBar, qshot.sdict(**{'projectname': 'kutoppen',
	                                      'project': {'code':'kutoppen','id':999,
	                                                  'technique':'3d'},
	                                      'name':'kutoppen',
	                                      'page_type':'Asset'}))