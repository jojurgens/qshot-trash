''' Import most stuff at once. This is just to help us discover imports that
are taking too long.'''

import time
TM = tm = time.time()

from qshot.gui.splashscreen import SPLASH

# qt stuff
import qshot.qgrid.columns
SPLASH.showMessage('Loaded qshot.qgrid.columns')

from qshot.qt.color import Color2
SPLASH.showMessage('Loaded qshot.qt.color')

import qshot.qgrid.delegates
import qshot.qgrid.delegates_filmstrip
import qshot.qgrid.delegates_scratch
SPLASH.showMessage('Loaded qshot.qgrid.delegates')

import qshot.qgrid.data
SPLASH.showMessage('Loaded qshot.qgrid.data')

import qshot.qgrid.menus
SPLASH.showMessage('Loaded qshot.qgrid.menus')

import qshot.qgrid.view
SPLASH.showMessage('Loaded qshot.qgrid.view')

import qshot.qgrid.model
SPLASH.showMessage('Loaded qshot.qgrid.model')

import qshot.qgrid.menus
SPLASH.showMessage('Loaded qshot.qgrid.menus')


# sql
import qshot.sql.session
SPLASH.showMessage('Loaded qshot.sql.session')
import qshot.sql.model
SPLASH.showMessage('Loaded qshot.sql.model')
import qshot.sql._find.find_shots
SPLASH.showMessage('Loaded qshot.sql._find.find_shots')
import qshot.sql.helpers
SPLASH.showMessage('Loaded qshot.sql.helpers')

# qt
from qshot.lib.qpath import Path
SPLASH.showMessage('Loaded qshot.lib.qpath')

import qshot.qt.window as qtwindow
SPLASH.showMessage('Loaded qshot.qt.window')

import qshot.qt.icons as qicons
SPLASH.showMessage('Loaded qshot.qt.icons')

import qshot.config
SPLASH.showMessage('Loaded qshot.config')

import qshot.qt.widgets.stateful
SPLASH.showMessage('Loaded qshot.qt.widgets.stateful')

import qshot.gui.ui.qshot7_ui
SPLASH.showMessage('Loaded qshot.gui.ui.qshot7_ui')

import qconfig.environment.environment_setup
SPLASH.showMessage('Loaded qconfig.environment.environment_setup')

# --------------------------------------------------------------------
# qt
import qshot.gui.explorer_widget
import qshot.gui.explorer_widget_scratch
SPLASH.showMessage('Loaded qshot.gui.explorer_widget')

# datatypes
import qshot.gui.datatypes.status
SPLASH.showMessage('Loaded qshot.gui.datatypes.status')

# --------------------------------------------------------------------
# --------------------------------------------------------------------

import qshot.gui.main_pages
SPLASH.showMessage('Loaded qshot.gui.main_pages')

import qshot.gui.menus as menus
SPLASH.showMessage('Loaded qshot.gui.menus')

import qshot.gui.pages.entity_page
SPLASH.showMessage('Loaded qshot.gui.pages.entity_page')

##import qshot.gui.pages.page_mixins
##SPLASH.showMessage('Loaded qshot.gui.pages.page_mixins')

import qshot.gui.pages.entity_tabs
SPLASH.showMessage('Loaded qshot.gui.pages.entity_tabs')

import qshot.gui.pages.page_layout
SPLASH.showMessage('Loaded qshot.gui.pages.page_layout')

import qshot.gui.pages.page_layout
SPLASH.showMessage('Loaded qshot.gui.pages.page_layout')

import qshot.gui.misc as misc
SPLASH.showMessage('Loaded qshot.gui.misc')

import qshot.lib.helpers as h
SPLASH.showMessage('Loaded qshot.lib.helpers')

import qshot.qt.qthelpers as qth
SPLASH.showMessage('Loaded qshot.qt.qthelpers')

import qshot.config_tasks
SPLASH.showMessage('Loaded qshot.config_tasks')

import qshot.qgrid.controller
SPLASH.showMessage('Loaded qshot.qgrid.controller')

import qshot.gui.threads as threads
SPLASH.showMessage('Loaded qshot.gui.threads')

import qshot.gui.toolbar3 as toolbar
SPLASH.showMessage('Loaded qshot.gui.toolbar')

import qshot.gui.widgets
SPLASH.showMessage('Loaded qshot.gui.widgets')

SPLASH.showMessage('Script load: %s seconds' % round(time.time()-TM, 4))

# more shitbuggers

import qshot.entities.asset.page.asset_columns
import qshot.entities.asset.page.asset_details
import qshot.entities.asset.page.asset_menu
import qshot.entities.asset.page.asset_page
import qshot.entities.asset.page.asset_sidebar
#import qshot.entities.asset.page.linked_assets_toolbar
SPLASH.showMessage('Loaded qshot.entities.asset')

import qshot.entities.task.page.scratch
import qshot.entities.task.page.task_cell
import qshot.entities.task.page.task_columns
import qshot.entities.task.page.task_menu
import qshot.entities.task.page.task_page
import qshot.entities.task.page.task_sidebar
import qshot.entities.task.page.task_sidebar_scratch
SPLASH.showMessage('Loaded qshot.entities.task')

import qshot.entities.shot.page.shot_columns
import qshot.entities.shot.page.shot_details
import qshot.entities.shot.page.shot_details_scratch
import qshot.entities.shot.page.shot_menu
import qshot.entities.shot.page.shot_page
import qshot.entities.shot.page.shot_toolbar
import qshot.entities.shot.page.ui.shot_details_ui
SPLASH.showMessage('Loaded qshot.entities.task')

import qshot.entities.assetfile.page.assetfile_columns
import qshot.entities.assetfile.page.assetfile_menu
import qshot.entities.assetfile.page.assetfile_page
import qshot.entities.assetfile.page.assetfile_toolbar
import qshot.entities.assetfile.page.assetfile_types

SPLASH.showMessage('Loaded misc entities')
##
##
##import qshot.entities.project.page.project_columns
##import qshot.entities.project.page.project_details
##import qshot.entities.project.page.project_details_scratch
###import qshot.entities.project.page.project_menu
##import qshot.entities.project.page.project_page
###import qshot.entities.project.page.project_page_layout
###import qshot.entities.project.page.project_sidebar
##import qshot.entities.project.page.project_toolbar
##SPLASH.showMessage('Loaded qshot.entities.project')
##
##
##import qshot.entities.shot.page.shot_columns
##import qshot.entities.shot.page.shot_menu
##import qshot.entities.shot.page.shot_page
##import qshot.entities.shot.page.shot_page_layout
##import qshot.entities.shot.page.shot_sidebar
##import qshot.entities.shot.page.shot_toolbar
##SPLASH.showMessage('Loaded qshot.entities.project')

import qshot.entities.version.summary as summary
SPLASH.showMessage('Loaded qshot.entities.version.summary')

print 'Imported modules in %s seconds' % round(time.time()-TM, 1)
