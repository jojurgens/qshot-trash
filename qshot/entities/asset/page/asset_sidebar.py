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
import qshot._config as CONFIG
import qshot.configg.gui as config2
import qshot.config_tasks as config_tasks
import qshot.sql.helpers as sqh
import qshot.api.asset as api_asset
import qshot.gui.taskfilters as taskfilters
import qshot.gui.pages.sidebar as sidebar
import qshot.entities.asset.page.asset_columns as asset_columns


class SideBar(sidebar.SideBar):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.SideBar(Asset)')


	def add_items(self):
		self._debug('')
		self.boxes = {}
		self.accordion_items = {}

		self.boxes['asset_type'] = \
		    Box_FilterColumn(self, 'Asset', self._projectname,
		                     column='type', objectName=self.objectName())

		self.boxes['asset_subtype'] = \
		    Box_FilterColumn(self, 'Asset', self._projectname,
		                     column='subtype', objectName=self.objectName())

		self.boxes['taskfilters'] = \
		    sidebar.Box_TaskFilters(self, 'Asset', self._projectname,
		                            objectName=self.objectName())

		acc = self.accordion_items
		box = self.boxes
		ADD = self.accordion_widget.addItem

		acc['asset_type']    = ADD('asset_type', 'Type',         box['asset_type'], False)#settings['collapse_state'][boxname])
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

		def pung(*x):
			selected_types = self.boxes['asset_type'].get_values()
			self.boxes['asset_subtype'].load(selected_types)
			self.sidebar_filters_changed.emit()
		self.boxes['asset_type'].signal_box_changed_2015.connect(pung)

##		for code, box in self.boxes.items():
##			box.signal_box_changed_2015.connect(
##					lambda *x: self._emit_filters_changed(*x))
##			self.accordions[code].clear_selection.connect(
##				    lambda b=box: b.clear_selection(False))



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


	def get_filters(self, called_from='?'):
		filters = self.get_standard_filters(called_from)
		if filters.pop('custom_search_filter', None):
			return filters

		asset_type = self.boxes['asset_type'].get_values()
		subtype = self.boxes['asset_subtype'].get_values()
		linked_tasks = self.boxes['taskfilters'].content.get_filters('assetfile.SideBar.get_filters')

		#text_search = self.SEARCH_FIELD_UGLY_HACK.text()

		conditions, linked = {}, {}
		if asset_type or subtype:
			conditions = {'operator': 'and', 'conditions': []}
			if asset_type:
				conditions['conditions'].append(['type', 'is', asset_type])
			if subtype:
				conditions['conditions'].append(['subtype', 'is', subtype])

		if linked_tasks:
			linked = {'Task': linked_tasks}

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

	def _get_things_from_db(self, asset_types=None):
		if asset_types and len(asset_types)==1:
			asset_types = "AND type='%s'"%asset_types[0]
		elif asset_types:
			asset_types_list = []
			for a in asset_types:
				asset_types_list.append('"%s"'%a)
			asset_types = "AND type IN (%s)" % ', '.join(asset_types_list)
		else:
			asset_types = ''

		query = ('SELECT `{c}` AS value, COUNT(`{c}`) AS count FROM Asset '
		         'WHERE projectname="{prj}" {a} and retired != 1 GROUP BY `{c}`')\
		        .format(c=self._column, prj=self._projectname, a=asset_types)
		shit = sqh.execute(query)
		return shit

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

		shit = self._get_things_from_db(asset_types)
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

	def has_filters(self):
		return self.get_values() != []


def demo(sidebar_class):
	from qshot.qgrid._dependencies.window3 import MainWindow

	class Demo(MainWindow):
		_app_id = ('x', 'y')
		def __init__(self, parent=None):
			super(Demo, self).__init__(parent)
			self.resize(250, 900)

		def setupUi(self, parent):
			widget = QtGui.QWidget()
			self.setCentralWidget(widget)
			self.sidebar = sidebar_class(self, 'assetlib_demo')
			widget.setLayout(self.sidebar.mainLayout)

		def sequence_selected(self, selected):
			print map(str, selected)


	Demo.launch(dark=True)


if __name__ == '__main__':
	demo(SideBar)
