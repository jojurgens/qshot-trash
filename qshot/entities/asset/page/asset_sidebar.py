# -*- coding: utf-8 -*-


##import os, sys
### ------------------------------------------------------------------------------
### set sys.path
##import imp
##x = os.path.dirname(__file__)
##while os.path.basename(x) != 'qshot':
##	x = os.path.dirname(x)
##startup = imp.load_module('startup', *imp.find_module('startup', [x]))
##startup.startup()
##del(imp, startup)
### ------------------------------------------------------------------------------


from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.widgets.accordion as accordion
accordion.AccordionWidget.NoDragDrop = True
import qshot.loggers as loggers
import qshot.config as CONFIG
import qshot.configg.gui as config2
import qshot.config_tasks as config_tasks
import qshot.api.requests as requests
import qshot.api.asset as api_asset
import qshot.gui.taskfilters as taskfilters
import qshot.gui.pages.sidebar as sidebar
import qshot.entities.asset.page.asset_columns as asset_columns
getdata = requests._asset_sidebar__get_stuff


class SideBar(sidebar.SideBar):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.SideBar(Asset)')


	def _addItems(self):
		self._debug('')

##		self.boxes['asset_type'] = \
##		    Box_FilterColumn(self, 'Asset', self._projectname,
##		                     column='type', objectName=self.objectName())

		assetTypes = getdata('type', self._projectname)
		assetTypes = [a['value'] for a in assetTypes if a['value']]
		self.boxes['assetType2'] = sidebar.FilterBox(self, 'assetType2',
				                                     self._WIDGETNAMEX+'/box/assetType2',
				                                     assetTypes, 140)

		tags = getdata('tags', self._projectname)
		self.boxes['tags'] = sidebar.TagFilterBox(self, 'tagstr',
		                                          self._WIDGETNAMEX+'/box/tags',
		                                          tags, 140)

		subtypes = getdata('subtype', self._projectname)
		subtypes = [a['value'] for a in subtypes if a['value']]
		self.boxes['asset_subtype'] = sidebar.FilterBox(self, 'assetType2',
				                                        self._WIDGETNAMEX+'/box/asset_subtype',
				                                        subtypes, 140)
			#Box_FilterColumn(self, 'Asset', self._projectname,
			#                 column='subtype', objectName=self.objectName())

		self.boxes['taskfilters'] = \
			sidebar.Box_TaskFilters(self, 'Asset', self._projectname,
				                    objectName=self.objectName())

		acc = self.accordions
		box = self.boxes
		ADD = self.accordion_widget.addItem

##		acc['asset_type']    = ADD('asset_type', 'Type',         box['asset_type'], False)#settings['collapse_state'][boxname])
		acc['assetType2']    = ADD('assetType2', 'Type',         box['assetType2'], False)#settings['collapse_state'][boxname])
		acc['tags']          = ADD('tags', 'Tags',               box['tags'])#settings['collapse_state'][boxname])
		acc['asset_subtype'] = ADD('asset_subtype', 'SubType',   box['asset_subtype'], False)#settings['collapse_state'][boxname])
		acc['taskfilters']   = ADD('taskfilters', 'Task Filters',box['taskfilters'], False)#settings['collapse_state'][boxname])

		# hide if not using subtype with this project
		prj_w_subtypes = api_asset.AssetCache().get_projects_with_subtypes()
		if self._projectname and self._projectname not in prj_w_subtypes:
			acc['asset_subtype'].hide()
		acc['asset_subtype'].setCollapsed(True)

##		for box in self.boxes.values():
##			box.changed.connect(lambda x: self.sidebar_filters_changed.emit())
##			box.changed.connect(lambda x: self.sidebar_filters_changed.emit())
##			box.changed.connect(lambda x: self.sidebar_filters_changed.emit())
##		self.box_taskfilters.content.taskfilters_changed.connect(
##		    lambda: self._emit_signal(self.sidebar_filters_changed))

##		for box in self.boxes.values():
####			self.boxes['asset_type'].changed.connect(
####			    lambda: self.sidebar_filters_changed.emit())
##			self.boxes['asset_subtype'].signal_box_changed_2015.connect(
##			    lambda: self.sidebar_filters_changed.emit())
##			self.boxes['taskfilters'].signal_box_changed_2015.connect(
##			    lambda: self.sidebar_filters_changed.emit())


##		self.boxes['asset_type'].changed.connect(pung)

		self.f_with_thumbnails = QtGui.QCheckBox('Only Assets with Thumbnails')
		self.f_with_paths = QtGui.QCheckBox('Only Assets with Path')
		layout = self.accordion_widget.widget().layout()
		for i, cb in enumerate([self.f_with_thumbnails, self.f_with_paths]):
			layout.insertWidget(i+3, cb)
			cb.clicked[bool].connect(lambda: self.sidebar_filters_changed.emit())


	def _setupBoxSignals(self):
		super(SideBar, self)._setupBoxSignals()

		def loadSubtypes(*x):
			selected_types = self.boxes['assetType2'].listWidget.selectedItems()
			selected_types = [x.text() for x in selected_types]
			self.boxes['asset_subtype'].load(selected_types)
			self.sidebar_filters_changed.emit()
		self.boxes['assetType2'].signal_box_changed_2015.connect(loadSubtypes)

##		for code, box in self.boxes.items():
##			box.signal_box_changed_2015.connect(
##					lambda *x: self._emit_filters_changed(*x))
##			self.accordions[code].clear_selection.connect(
##				    lambda b=box: b.clearSelection(False))



	def _on_sidebar_filters_changed(self):
		self._debug('')
		if not self.sidebar.has_filters():
			self.views().clear()
			self.set_sequence('', update_combo=True, update_sidebar=False)
		else:
			filters = self.sidebar.get_filters()
			if len(filters['seqnames'])==1:
				self.set_sequence(filters['seqnames'][0], update_combo=True,
								  update_sidebar=False)
			else:
				self.set_sequence('', update_combo=True, update_sidebar=False)
			self.load('_on_sidebar_filters_changed', filters)


	def getSidebarFilters(self, caller='?'):
		filters = self.get_standard_filters(caller)
		if filters.get('custom_search_filter', None):
			return filters

		asset_type = self.boxes['assetType2'].listWidget.selectedItems()
		asset_type = [x.text() for x in asset_type]

		tags = self.boxes['tags'].listWidget.selectedItems()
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

		try:
			linked_tasks = self.boxes['taskfilters'].content.get_filters('assetfile.SideBar.get_filters')
			if linked_tasks:
				linked = {'Task': linked_tasks}
		except:
			print 'Asset linked tasks fail'

		if conditions:
			filters['conditions'] = conditions
		if linked:
			filters['linked'] = linked
		#if text_search:
		#	filters['text_search'] = text_search

		filters.update({
			'with_thumbnail': self.f_with_thumbnails.isChecked(),
			'with_path': self.f_with_paths.isChecked()}) # HACK HACK HACK


		return filters

	def has_filters(self):
		self._debug('')
		return self.get_filters('has_filters') != {}


##class Box_FilterColumn(sidebar_box2.Box2):
##	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_FilterColumn')
### underlying c++ deleted wtf
##	def __init__(self, parent, objectName, config_page, column):
##		self._column = column
##		self.DICT = self.__dict__
##		self.content = self
##		self.checkboxes = {}
##		self.all_shit = []
##		#super(Box_FilterColumn, self).__init__(parent, objectName, self.config_page)
##		#sidebar_box2.Box2.__init__(self, parent, objectName, self.config_page)

class Box_FilterColumn(sidebar.Box):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_FilterColumn')

	def __init__(self, parent, entity_type, projectname, column, objectName=''):
		self._column = column
		self.DATA = self.__dict__
		self.content = self
		self.checkboxes = {}
		self.all_shit = []

		super(Box_FilterColumn, self).__init__(parent, entity_type, projectname,
				                               objectName=objectName)
##		self._NAME = objectName
##		self.setObjectName(objectName)

	def refresh(self, asset_types):
		self

	def getdata(self, asset_types=None):
		return requests._asset_sidebar__get_values_n_count_1(
		                           self._projectname, self._column, asset_types)

	def build(self):
		super(Box_FilterColumn, self).build()
		self.load()

	def load(self, asset_types=None):
		#if not CONFIG.debug['load_asset_sidebar']:
		#	return
		for lay, cb, spacer, label in self.all_shit:
			lay.removeWidget(cb)
			lay.removeWidget(label)
			lay.removeItem(spacer)
			cb.deleteLater()
			label.deleteLater()

		self.checkboxes = {}
		self.all_shit = []

		shit = self.getdata(asset_types)
		self.assets = shit
		for entry in shit:
			# hmmm this bug suddenly appeared:
			# QLayout: Attempting to add QLayout "" to SideBar "", which already has a layout
			lay = QtGui.QHBoxLayout() # self
			cb = QtGui.QCheckBox(self)
			spacer = QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
			label = QtGui.QLabel(self)
			self.all_shit.append((lay, cb, spacer, label))

			cb.setText(entry['value'] or '')
			cb.clicked[bool].connect(lambda *x: self.onChanged(*x))

			self.checkboxes[entry['value']] = cb

			label.setText(str(entry['count']))
			label.setAlignment(Qt.AlignRight)
			label.setStyleSheet('color: rgb(120,120,12)')

			lay.addWidget(cb)
			lay.addItem(spacer)
			lay.addWidget(label)

			self.mainLayout.addLayout(lay)


	def get_values(self):
		checked = []
		for key, checkbox in self.checkboxes.items():
			if checkbox.isChecked():
				checked.append(key)
		return checked

	def hasFilters(self):
		return self.get_values() != []


##
##class Box_Tags(sidebar.FilterBox):
##
##	def get_values_from_db(self):
##		self
def demo(sidebar_class):
	from qshot.qt.window import MainWindow

	class Demo(MainWindow):
		_app_id = ('x', 'y')
		def __init__(self, parent=None):
			super(Demo, self).__init__(parent)
			self.resize(250, 900)

		def setupUi(self, parent):
			widget = QtGui.QWidget()
			self.setCentralWidget(widget)
			self.sidebar = sidebar_class(self, 'assetlib_demo',
						                 config_page={'projectname':'assetlib_demo',
						                              'page_type': 'Asset'})
			widget.setLayout(self.sidebar.mainLayout)

		def sequence_selected(self, selected):
			print map(str, selected)


	Demo.launch(dark=True)


if __name__ == '__main__':
	demo(SideBar)
