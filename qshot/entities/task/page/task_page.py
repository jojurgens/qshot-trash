import os, sys, time
_total_time = time.time()

##if __name__=='__main__':
##	# -sqlite -create_demo_project -sqlite_file C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qclock.db
##	sys.argv = [sys.argv[0], '-sqlite', '-create_demo_project',
##				'-sqlite_file', 'C:\\qvisten_pipeline\\QSHOT_DEPLOY-DEV\\qshot-dev\\qclock.db']

from qshot.qt import QtGui, QtCore, Qt
import qshot.gui.pages.entity_page as entity_page
import qshot.gui.pages.playback
import qshot.entities.task.page.task_menu as task_menu
import qshot.config as CONFIG
import qshot.gui.pages._stuff as _stuff

from qshot import loggers

class Page(entity_page.EntityPage,
           qshot.gui.pages.playback.PlaybackMixin):
	page_type = 'Task'

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': task_menu.ViewContextMenu,
	        'GridContextMenuX_module': task_menu,
	        'hello': '2dfq2ewqf (%s)' % __file__,
	    },
	    'pageConfig2017': {
	        'sidebar_width': 240,
	        'has_details': True,
	        'hello': 'sldkslkd30iw3 (%s)' % __file__,
	    },
	    'gridConfig2017': {
	        'defaultGrouping': 'step', # qclock
	        'thumbnailRatio': 1.77777777
	    }
	}

	_log = loggers.getLogger(__name__+'.Page')

	def _onDataLoaded(self, sourceData):
		super(Page, self)._onDataLoaded(sourceData)
		# TODO: DONT RECEIVE SOURCEDATA?
		if CONFIG.TASK_TOTAL:
			sourceData = self.pageGrid.sourceData()
			bottomBar = self.pageGrid.viewManager.bottomBar
			bottomLabel = self.pageGrid.viewManager.bottomLabel
			if sourceData.count == sourceData.total_count:
				bottomBar.hide()
			elif sourceData.limit:
				bottomLabel.setText(('Showing %i of %i items - '
				                     '<a href="bah" style="color:lightBlue"> Load All</a>') \
				                    % (sourceData.count,sourceData.total_count))
				bottomBar.show()
			else:
				bottomBar.hide()

		if sourceData:
			if any([x['link_type']=='stupid_tasknote_hack' for x in sourceData]):
				self.pageGrid.VIEW.showColumn('code')
			else:
				self.pageGrid.VIEW.hideColumn('code')

	# Task paging - with option to load more task rows. Broken in 3.0
	"""
	def finishedLoadingGrid(self):
		# Show 'Load All' link on on Take page. Really stupid to do this here
		if CONFIG.TASK_TOTAL:# and self.config_page['page_type']=='Task':
			# why in heaven's name is this done here
			sourceData == self.pageGrid.sourceData()
			sourceData = self.ENTITY_LIST2
			bottomBar = self.pageGrid.viewManager.bottomBar
			bottomLabel = self.pageGrid.viewManager.bottomLabel
			if hasattr(sourceData, 'total_count'):
				if sourceData.length() == sourceData.total_count:
					bottomBar.hide()
				else:#if sourceData.limit:
					bottomLabel.setText(('Showing %i of %i items - '
						                 '<a href="bah" style="color:lightBlue"> Load All</a> #920') \
						                % (sourceData.length(),sourceData.total_count))
					bottomBar.show()
			else:
				bottomBar.hide()
	"""

	def _after_self_selected(self, previous_page, **kwargs):
		if hasattr(self, 'ENTITY_LIST2'):
			# always reload when going to Task page # dbconfig
			self.reloadGridFromPage('_after_page_selected')
		super(Page, self)._after_page_selected(previous_page, **kwargs)


	def _after_grid_selection_changed(self, view, rows):
		super(Page, self)._after_grid_selection_changed(view, rows)
		if rows:
			self._log.debug('emit signal_go_to_project')
			self.widget.signal_go_to_project.emit(
			    rows[0]['sourcedata']['project'], False)
		shots_selected = any([row.sourcedata['link_type']=='Shot' for row in rows])
		self.toolBar.playback_menu_button.setEnabled(shots_selected)
		self.toolBar.play_selected_button.setEnabled(shots_selected)



def launch(parent=None, splashscreen=None):
	"""Launch standalone task page"""
	from _qshot_bootstrap import _show_splashscreen
	_qapp, _splashscreen = _show_splashscreen()

	from qshot.entities.task.page.task_page import Page
	import qshot.gui.main_config as main_config
	import qshot.config

	# First initialize the application
	appi = qshot.application.QshotApp(parent, name='qshot')

	# Initialize the gui
	#gui = main.QshotWindow(parent=None)
	config_global = main_config.GuiConfig(None, appi)

	gui = Page(None, appi,
               project = qshot.config.default_projects['NO_PROJECT'],
                projectname = qshot.config.default_projects['NO_PROJECT']['code'],
                config_global = config_global
                )
	gui.widget.show()

	# Build the gui
	gui.buildPage()
	appi.window = gui.widget
	appi.gui.apply_dark_scheme()

	# Show it
	if splashscreen is not None:
		splashscreen.hide()
		splashscreen.deleteLater()

	gui.show()
	return appi, gui

if __name__=='__main__':
	import qshot.application
	qshot.application.EntityWindow.task(has_sidebar=True,
	                                    #has_notes=True,
	                                    auto_load=True,
	                                    has_subtabs=False)