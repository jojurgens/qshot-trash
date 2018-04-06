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
import qshot.loggers as loggers
import qshot.icons2 as qicons
import qshot.sql.helpers as sqh
import qshot.gui.pages.sidebar as sidebar
import qshot.gui.pages.sidebar_box1 as sidebar_box1
import qshot.loggers
_LOGNAME = qshot.loggers.get_logname(__file__)

GRID = False


import qshot


ICONS = qshot.ROOT_PACKAGE+'/icons/'
PROJECT_ICONS = os.path.dirname(__file__)+'/'

STATUS = [
        #('Pitch',        ICONS + "icons/monkey128.png"),
        ('Active',       ICONS + "shotgun/status/icon_ip.png"),
        ('On Hold',      ICONS + "shotgun/status/icon_hld.png"),
        ('Done',         "S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/gui/resources/shotgun/status/icon_fin.png"),
        ('Cleanup',      ICONS + "icons/tasks/cleanup.png"),
        ('Ready to Archive',  qshot.ROOT + "/entities/project/page/status/ready_to_archive.png"),
        ('Archive',      qshot.ROOT + "/entities/project/page/status/archive.png"),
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

YEAR = [(str(y), '') for y in range(1993,2017)]
YEAR.reverse()
YEAR.append(('0', ''))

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

class ProjectFilterBox(sidebar_box1.FilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('ProjectFilterBox')

# Asset
class SideBar(sidebar.SideBar):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.SideBar(Project)')

	def _addItems(self):
		self._debug('')

		ADD = self.gui.accordion_widget.addItem

		self.boxes['status'] = ProjectFilterBox(self, what = 'status',
		                                        objectName = self._WIDGETNAMEX+'/box/status',
		                                        values = STATUS,
		                                        height = 130)
		self.accordions['status'] = ADD('status', 'Status', self.boxes['status'], False)

		self.boxes['project_type'] = ProjectFilterBox(self, what = 'project_type',
		                                              objectName = self._WIDGETNAMEX+'/box/project_type',
		                                              values = TYPE,
		                                              height = 210)
		self.accordions['project_type'] = ADD('project_type', 'Type', self.boxes['project_type'], False)

		self.boxes['technique'] = ProjectFilterBox(self, what = 'technique',
		                                           objectName = self._WIDGETNAMEX+'/box/technique',
		                                           values = TECHNIQUE,
		                                           height = 120)
		self.accordions['technique'] = ADD('technique', 'Technique', self.boxes['technique'], False)

		self.boxes['year'] = ProjectFilterBox(self, what = 'year',
		                                      objectName = self._WIDGETNAMEX+'/box/year',
		                                      values = YEAR,
		                                      height = 100)
		self.accordions['year'] = ADD('year', 'Year', self.boxes['year'], False)

		self.boxes['location'] = ProjectFilterBox(self, what = 'location',
		                                          objectName = self._WIDGETNAMEX+'/box/location',
		                                          values = LOCATION,
		                                          height = 140)
		self.accordions['location'] = ADD('location', 'Location', self.boxes['location'], False)

		for name in self.boxes.keys():
			box = self.boxes[name]
			accordion = self.accordions[name]
			accordion.clear_selection.connect(box.listWidget.clearSelection)
			box.signal_box_changed_2015.connect(self._emit_filters_changed)


	def getSidebarFilters(self, caller='?'):
		filters = self.get_standard_filters(caller)
		if filters.get('custom_search_filter', None):
			return filters

		for name, box in self.boxes.items():
			selected = [x.text() for x in box.listWidget.selectedItems()]
			if selected:
				filters[name] = selected

		return filters

statuses = ('Pitch', 'Active', 'On Hold', 'Done', 'Cleanup',
            'Ready to Archive', 'Archive', 'Test')


if __name__ == '__main__':
	from qshot.qt.window import MainWindow
	import qshot.gui.main_config

	from qshot.core import Application
	class AppSb2019(Application):
		__id__ = ['foo','bar']
		pass
	appSb2019 = AppSb2019()

	config_page={'projectname': 'test',
                 'name':'sidebarDemo',
                 'config_global': qshot.gui.main_config.GuiConfig(None, appSb2019),
                 'page_type':'sidebarDemo',}
	sidebar._demo(SideBar, config_page)
