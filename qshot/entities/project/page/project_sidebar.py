# -*- coding: utf-8 -*-


import os, sys
# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------


from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.widgets.accordion as accordion
accordion.AccordionWidget.NoDragDrop = True

import qshot
import qshot.qt.icons as qicons
import qshot.sql.helpers as sqh
import qshot.gui.pages.sidebar as sidebar
import qshot.loggers
_LOGNAME = qshot.loggers.get_logname(__file__)

GRID = False



ICONS = 'S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/gui/resources/'
PROJECT_ICONS = 'S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/qshot/qshot_2_1/qshot/entities/project/page/'
STATUS = [
        #('Pitch',        ICONS + "icons/monkey128.png"),
        ('Active',       ICONS + "shotgun/status/icon_ip.png"),
        ('On Hold',      ICONS + "shotgun/status/icon_hld.png"),
        ('Done',         "S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/gui/resources/shotgun/status/icon_fin.png"),
        ('Cleanup',      ICONS + "icons/tasks/cleanup.png"),
        ('Ready to Archive',  qshot.rootdir + "/entities/project/page/status/ready_to_archive.png"),
        ('Archive',      qshot.rootdir + "/entities/project/page/status/archive.png"),
        ('Test',         ICONS + "icons/firebug_16.png")]


TYPE = [
    ('Commercial',   PROJECT_ICONS+'project_type/commercial.png'),
    ('Design',       PROJECT_ICONS+'project_type/design.png'),
    ('Feature Film', PROJECT_ICONS+'project_type/feature_film.png'),
    #('Pilot',        PROJECT_ICONS+'project_type/feature_film.png'),
    ('Illustration', PROJECT_ICONS+'project_type/illustration.png'),
    ('Misc',         PROJECT_ICONS+'project_type/misc.png'),
    ('Music Video',  PROJECT_ICONS+'project_type/music_video.png'),
    ('Short Film',   PROJECT_ICONS+'project_type/short_film.png'),
    ('Promotion',    PROJECT_ICONS+'project_type/promotion.png'),
    ('Reversioning', PROJECT_ICONS+'project_type/reversioning.png'),
    ('Stills',       PROJECT_ICONS+'project_type/stills.png'),
    ('Tv Series',    PROJECT_ICONS+'project_type/tv_series.png'),
    ('Web/App',      PROJECT_ICONS+'project_type/web_app.png')
]

TECHNIQUE = [
    ('3d',           PROJECT_ICONS+'technique/3d.png'),
    ('2d Digital',   PROJECT_ICONS+'technique/2d_digital.png'),
    ('2d Hand Drawn',PROJECT_ICONS+'technique/2d_hand_drawn.png'),
    ('Editorial',    PROJECT_ICONS+'technique/editorial.png'),
    ('Misc',         PROJECT_ICONS+'technique/misc.png'),
    ('Stop Motion',  PROJECT_ICONS+'technique/stop_motion.png')]

YEAR = [(str(y), '') for y in range(1993,2015)]
YEAR.reverse()

FOLDER = "S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/gui/resources/fileicons/folders/"
FOLDER2 = os.path.dirname(__file__) + '/ui/'
LOCATION = [
    ('N', FOLDER + 'folder_open.png'),
    ('P', FOLDER + 'folder_open.png'),
    ('R', FOLDER + 'folder_open.png'),
    ('YouTube', FOLDER2 + '/youtube.png'),
    ('Vimeo', FOLDER2 + '/vimeo.png'),
    ('Projects with Movies', 'S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/gui/resources/fileicons/ext/mov.png'),
    ('Root Path Unknown', FOLDER + 'folder_missing.png'),
    ('Online Path Unknown', FOLDER + 'folder_missing.png'),
    ('Movie Path Unknown', FOLDER + 'folder_missing.png'),
    ('Root Path Changed', FOLDER + 'folder_missing.png'),
    ('Offline Path Changed', FOLDER + 'folder_missing.png'),
    ('Online Path Changed', FOLDER + 'folder_missing.png'),
    ('Movie Path Changed', 'S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/gui/resources/fileicons/ext/mov.png'),

]

del(ICONS, FOLDER)

# Asset
class SideBar(sidebar.SideBar):
	__debug = qshot.loggers.register_logger(_LOGNAME+'SideBar').debug
	__critical = qshot.loggers.register_logger(_LOGNAME+'SideBar').critical
	__signal = qshot.loggers.register_logger(_LOGNAME+'SideBar.signals').warn

	def get_filters(self):
		return {}

	def add_items(self):
		self.__debug('')

		add = self.accordion_widget.addItem

		self.boxes['status'] = sidebar.FilterBox(self, 'status', STATUS, 130)
		self.accordions['status'] = add('Status', self.boxes['status'], False)

		self.boxes['project_type'] = sidebar.FilterBox(self, 'project_type', TYPE, 210)
		self.accordions['project_type'] = add('Type', self.boxes['project_type'], False)

		self.boxes['technique'] = sidebar.FilterBox(self, 'technique', TECHNIQUE, 120)
		self.accordions['technique'] = add('Technique', self.boxes['technique'], False)

		self.boxes['year'] = sidebar.FilterBox(self, 'year', YEAR, 100)
		self.accordions['year'] = add('Year', self.boxes['year'], False)

		self.boxes['location'] = sidebar.FilterBox(self, 'location', LOCATION, 140)
		self.accordions['location'] = add('Location', self.boxes['location'], False)

##		self.boxes['asset_subtype'] = \
##		    Box_FilterColumn(self, 'Asset', self._projectname, 'subtype')
##		self.boxes['taskfilters'] = \
##		    sidebar.Box_TaskFilters(self, 'Asset', self._projectname)


		#settings['collapse_state'][boxname])
		#acc['asset_type']    = add('Type',      box['type'], False)#settings['collapse_state'][boxname])
##		acc['asset_subtype'] = add('SubType',      box['asset_subtype'], False)#settings['collapse_state'][boxname])
##		acc['taskfilters']   = add('Task Filters', box['taskfilters'], False)#settings['collapse_state'][boxname])

		for name in self.boxes.keys():
			box = self.boxes[name]
			accordion = self.accordions[name]
			accordion.clear_selection.connect(box.listWidget.clearSelection)
			box.listWidget.signal_selection_changed.connect(self._emit_filters_changed)


	def _emit_filters_changed(self):
		self.__signal('')
		self.sidebar_filters_changed.emit()


	def get_filters(self):
		self.__critical('get database conditions from sidebar')
		filters = {}
		for name, box in self.boxes.items():
			selected = [x.text() for x in box.listWidget.selectedItems()]
			if selected:
				filters[name] = selected

		if hasattr(self, 'SEARCH_FIELD_UGLY_HACK'):
			search_text = self.SEARCH_FIELD_UGLY_HACK.text()
			if search_text:
				filters['search_text'] = search_text

		return filters

##		asset_type = self.boxes['asset_type'].get_values()
##		subtype = self.boxes['asset_subtype'].get_values()
##		linked_tasks = self.boxes['taskfilters'].content.get_filters()
##
##		text_search = self.SEARCH_FIELD_UGLY_HACK.text()
##
##		conditions, linked = {}, {}
##		if asset_type or subtype:
##			conditions = {'operator': 'and', 'conditions': []}
##			if asset_type:
##				conditions['conditions'].append(['type', 'is', asset_type])
##			if subtype:
##				conditions['conditions'].append(['subtype', 'is', subtype])
##
##		if linked_tasks:
##			linked = {'Task': linked_tasks}
##
##		filters = {}
##		if conditions:
##			filters['conditions'] = conditions
##		if linked:
##			filters['linked'] = linked
##		if text_search:
##			filters['text_search'] = text_search
##
##		return filters
##
##			box.changed.connect(lambda x: self.sidebar_filters_changed.emit())
##			box.changed.connect(lambda x: self.sidebar_filters_changed.emit())
##		self.box_taskfilters.content.taskfilters_changed.connect(
##		    lambda: self._emit_signal(self.sidebar_filters_changed))
##
##		for box in self.boxes.values():
####			self.boxes['asset_type'].changed.connect(
####			    lambda: self.sidebar_filters_changed.emit())
##			self.boxes['asset_subtype'].changed.connect(
##			    lambda: self.sidebar_filters_changed.emit())
##			self.boxes['taskfilters'].content.taskfilters_changed.connect(
##			    lambda: self.sidebar_filters_changed.emit())
##
##		def pung(*x):
##			selected_types = self.boxes['asset_type'].get_values()
##			self.boxes['asset_subtype'].load(selected_types)
##			self.sidebar_filters_changed.emit()
##
##		self.boxes['asset_type'].changed.connect(pung)





##	def _on_sidebar_filters_changed(self):
##		self.__signal('')
##		if not self.sidebar.has_filters():
##			self.views().clear()
##			self.set_sequence('', update_combo=True, update_sidebar=False)
##		else:
##			filters = self.sidebar.get_filters()
##			if len(filters['seqnames'])==1:
##				self.set_sequence(filters['seqnames'][0], update_combo=True,
##					              update_sidebar=False)
##			else:
##				self.set_sequence('', update_combo=True, update_sidebar=False)
##			self.load('_on_sidebar_filters_changed', filters)
##
##
##	def get_filters(self):
##		self.__critical('get database conditions from sidebar')
##		asset_type = self.boxes['asset_type'].get_values()
##		subtype = self.boxes['asset_subtype'].get_values()
##		linked_tasks = self.boxes['taskfilters'].content.get_filters()
##
##		text_search = self.SEARCH_FIELD_UGLY_HACK.text()
##
##		conditions, linked = {}, {}
##		if asset_type or subtype:
##			conditions = {'operator': 'and', 'conditions': []}
##			if asset_type:
##				conditions['conditions'].append(['type', 'is', asset_type])
##			if subtype:
##				conditions['conditions'].append(['subtype', 'is', subtype])
##
##		if linked_tasks:
##			linked = {'Task': linked_tasks}
##
##		filters = {}
##		if conditions:
##			filters['conditions'] = conditions
##		if linked:
##			filters['linked'] = linked
##		if text_search:
##			filters['text_search'] = text_search
##
##		return filters
##
##	def has_filters(self):
##		self.__debug('')
##		return self.get_filters() != {}


#class Box_FilterColumn(sidebar.Box):

statuses = ('Pitch', 'Active', 'On Hold', 'Done', 'Cleanup',
            'Ready to Archive', 'Archive', 'Test')







if __name__ == '__main__':
	sidebar._demo(SideBar)
