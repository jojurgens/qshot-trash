"""
Helper file used for type hinting.
Please do not import directly from this file, since it will be pretty slow.
"""

# if __name__=='__main__':
# 	from qshot import Path
# 	for f in Path(r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta\qshot\entities').walk('*.py'):
# 		if f.ext2=='py' and  '/page/' in f and '__init__' not in f:
# 			path = f.parent.split('/qshot-beta/')[-1].replace('/', '.')
# 			print(
# 				'from %s import %s' % (path, f.stem)
# 			)

if __name__=='__main__':
	import time
	tm = time.time()
	from qshot.qt import QtGui
	qapp = QtGui.QApplication([])

from qshot.entities.asset.page import asset_columns
from qshot.entities.asset.page import asset_menu
from qshot.entities.asset.page import asset_page
from qshot.entities.asset.page import asset_sidebar
from qshot.entities.asset.page import asset_toolbar
from qshot.entities.asset.page import linked_assets_toolbar
from qshot.entities.assetfile.page import assetfile_actions
from qshot.entities.assetfile.page import assetfile_columns
from qshot.entities.assetfile.page import assetfile_folderlist
from qshot.entities.assetfile.page import assetfile_menu
from qshot.entities.assetfile.page import assetfile_page
from qshot.entities.assetfile.page import assetfile_scratch
from qshot.entities.assetfile.page import assetfile_sidebar
from qshot.entities.assetfile.page import assetfile_sidebar_presets
from qshot.entities.assetfile.page import assetfile_toolbar
from qshot.entities.assetfile.page import assetfile_types
from qshot.entities.assetfile.page import gallery_viewer
from qshot.entities.candidate.page import candidate_columns
from qshot.entities.candidate.page import candidate_grid
from qshot.entities.candidate.page import candidate_menu
from qshot.entities.candidate.page import candidate_page
from qshot.entities.candidate.page import candidate_sidebar
from qshot.entities.candidate.page import candidate_toolbar
from qshot.entities.columnschema.page import columnschema_columns
from qshot.entities.columnschema.page import columnschema_menu
from qshot.entities.columnschema.page import columnschema_page
from qshot.entities.columnschema.page import columnschema_toolbar
from qshot.entities.computer.page import computer_actions
from qshot.entities.computer.page import computer_columns
from qshot.entities.computer.page import computer_load
from qshot.entities.computer.page import computer_menu
from qshot.entities.computer.page import computer_page
from qshot.entities.computer.page import computer_sidebar
from qshot.entities.computer.page import computer_toolbar
from qshot.entities.computer.page import computer_window
from qshot.entities.computer.page.form import computer_form
from qshot.entities.computer.page.form import computer_form_ui
from qshot.entities.config.page import config_columns
from qshot.entities.config.page import config_menu
from qshot.entities.config.page import config_page
from qshot.entities.config.page import config_toolbar
from qshot.entities.cutlist.page import cutlist_columns
from qshot.entities.cutlist.page import cutlist_menu
from qshot.entities.cutlist.page import cutlist_page
from qshot.entities.cutlist.page import cutlist_sidebar
from qshot.entities.cutlist.page import cutlist_toolbar
from qshot.entities.deadjob.page import deadjob_columns
from qshot.entities.deadjob.page import deadjob_delegates
from qshot.entities.deadjob.page import deadjob_explorer_panel
from qshot.entities.deadjob.page import deadjob_menu
from qshot.entities.deadjob.page import deadjob_model
from qshot.entities.deadjob.page import deadjob_page
from qshot.entities.deadjob.page import deadjob_sidebar
from qshot.entities.deadjob.page import deadjob_sidebar_boxes
from qshot.entities.deadjob.page import deadjob_toolbar
from qshot.entities.deadjob.page import job_properties_widget
from qshot.entities.deadjob.page.ui import shot_sidebar_deadjob_ui
from qshot.entities.deadtask.page import deadtask_columns
from qshot.entities.deadtask.page import deadtask_delegates
from qshot.entities.deadtask.page import deadtask_menu
from qshot.entities.deadtask.page import deadtask_page
from qshot.entities.deadtask.page import deadtask_toolbar
##from qshot.entities.element.page import element_columns
##from qshot.entities.element.page import element_menu
##from qshot.entities.element.page import element_page
##from qshot.entities.element.page import element_sidebar
##from qshot.entities.element.page import element_toolbar
from qshot.entities.gitlog.page import gitlog_columns
from qshot.entities.gitlog.page import gitlog_config
from qshot.entities.gitlog.page import gitlog_page
from qshot.entities.gitlog.page import gitlog_sidebar
from qshot.entities.gitlog.page import gitlog_toolbar
from qshot.entities.movie.page import movie_columns
from qshot.entities.movie.page import movie_menu
from qshot.entities.movie.page import movie_page
from qshot.entities.movie.page import movie_sidebar
from qshot.entities.movie.page import movie_toolbar
from qshot.entities.note.page import note_columns
from qshot.entities.note.page import note_delegates
from qshot.entities.note.page import note_menu
from qshot.entities.note.page import note_page
from qshot.entities.note.page import note_page_scratch
from qshot.entities.note.page import note_sidebar
from qshot.entities.note.page import note_toolbar
from qshot.entities.playlist.page import playlist_columns
from qshot.entities.playlist.page import playlist_menu
from qshot.entities.playlist.page import playlist_page
from qshot.entities.playlist.page import playlist_scratch
from qshot.entities.playlist.page import playlist_sidebar
from qshot.entities.playlist.page import playlist_toolbar
from qshot.entities.playlist.page import playlist_version_form
from qshot.entities.project.page import overview
from qshot.entities.project.page import project_columns
from qshot.entities.project.page import project_menu
from qshot.entities.project.page import project_page
from qshot.entities.project.page import project_sidebar
from qshot.entities.project.page import project_toolbar
from qshot.entities.project.page.ui import project_homepage_ui
from qshot.entities.qclock.page import activity_column as qclock_activity_column
from qshot.entities.qclock.page import hour_column as qclock_hour_column
from qshot.entities.qclock.page import qclock_columns
from qshot.entities.qclock.page import qclock_delegates
from qshot.entities.qclock.page import qclock_menu
from qshot.entities.qclock.page import qclock_page
from qshot.entities.qclock.page import qclock_sidebar
from qshot.entities.qclock.page import qclock_toolbar
##from qshot.entities.scene.page import scene_columns
##from qshot.entities.scene.page import scene_menu
##from qshot.entities.scene.page import scene_page
##from qshot.entities.scene.page import scene_sidebar
##from qshot.entities.scene.page import scene_toolbar
from qshot.entities.sequence.page import sequence_columns
from qshot.entities.sequence.page import sequence_menu
from qshot.entities.sequence.page import sequence_page
from qshot.entities.sequence.page import sequence_sidebar
from qshot.entities.sequence.page import sequence_sidebox_shotdata
from qshot.entities.sequence.page import sequence_toolbar
from qshot.entities.sequence.page.ui import sequence_details_ui
from qshot.entities.shot.page import nuke_menu
from qshot.entities.shot.page import shot_actions
from qshot.entities.shot.page import shot_columns
from qshot.entities.shot.page import shot_columns_sm
from qshot.entities.shot.page import shot_menu
from qshot.entities.shot.page import shot_page
from qshot.entities.shot.page import shot_sidebar
from qshot.entities.shot.page import shot_sidebox_shotdata
from qshot.entities.shot.page import shot_toolbar
from qshot.entities.skattefunn.page import skattefunn_actions
from qshot.entities.skattefunn.page import skattefunn_columns
from qshot.entities.skattefunn.page import skattefunn_config
from qshot.entities.skattefunn.page import skattefunn_menu
from qshot.entities.skattefunn.page import skattefunn_page
from qshot.entities.skattefunn.page import skattefunn_sidebar
from qshot.entities.skattefunn.page import skattefunn_toolbar
from qshot.entities.slate.page import slate_actions
from qshot.entities.slate.page import slate_cell
from qshot.entities.slate.page import slate_columns
from qshot.entities.slate.page import slate_menu
from qshot.entities.slate.page import slate_page
from qshot.entities.slate.page import slate_sidebar
from qshot.entities.slate.page import slate_sidebox_slatedata
from qshot.entities.slate.page import slate_tabs
from qshot.entities.slate.page import slate_toolbar
from qshot.entities.smlightsetup.page import smlightsetup_actions
from qshot.entities.smlightsetup.page import smlightsetup_columns
from qshot.entities.smlightsetup.page import smlightsetup_menu
from qshot.entities.smlightsetup.page import smlightsetup_page
from qshot.entities.smlightsetup.page import smlightsetup_sidebar
from qshot.entities.smlightsetup.page import smlightsetup_toolbar
from qshot.entities.take.page import take_actions
from qshot.entities.take.page import take_columns
from qshot.entities.take.page import take_menu
from qshot.entities.take.page import take_page
from qshot.entities.take.page import take_sidebar
from qshot.entities.take.page import take_toolbar
from qshot.entities.task.page import task_columns
from qshot.entities.task.page import task_menu
from qshot.entities.task.page import task_page
from qshot.entities.task.page import task_sidebar
from qshot.entities.task.page import task_sidebar_box
from qshot.entities.task.page import task_sidebar_debug
from qshot.entities.task.page import task_sidebar_load
from qshot.entities.task.page import task_sidebar_thread_load
from qshot.entities.task.page import task_summary
from qshot.entities.task.page import task_summary_delegate
from qshot.entities.task.page import task_toolbar
from qshot.entities.taskwork.page import activity_column as taskwork_activity_column
from qshot.entities.taskwork.page import taskwork_columns
from qshot.entities.taskwork.page import taskwork_datatree
from qshot.entities.taskwork.page import taskwork_menu
from qshot.entities.taskwork.page import taskwork_page
from qshot.entities.taskwork.page import taskwork_pivotpanel
from qshot.entities.taskwork.page import taskwork_sidebar
from qshot.entities.taskwork.page import taskwork_sidebar_boxes
from qshot.entities.taskwork.page import taskwork_sidebar_queries
from qshot.entities.taskwork.page import taskwork_toolbar
from qshot.entities.taskworkpivot.page import activity_column as taskworkpivot_activity_column
from qshot.entities.taskworkpivot.page import hour_column as taskworkpivot_hour_column
from qshot.entities.taskworkpivot.page import taskworkpivot_columns
from qshot.entities.taskworkpivot.page import taskworkpivot_grid
from qshot.entities.taskworkpivot.page import taskworkpivot_menu
from qshot.entities.taskworkpivot.page import taskworkpivot_page
from qshot.entities.taskworkpivot.page import taskworkpivot_toolbar
##from qshot.entities.user.page.ui import user_page_ui
from qshot.entities.user.page import user_columns
from qshot.entities.user.page import user_page
from qshot.entities.user.page import user_toolbar
from qshot.entities.version.page.form import version_form
from qshot.entities.version.page.form import version_form_ui
from qshot.entities.version.page import version_actions
from qshot.entities.version.page import version_cell
from qshot.entities.version.page import version_columns
from qshot.entities.version.page import version_filter_presets
from qshot.entities.version.page import version_menu
from qshot.entities.version.page import version_metadata
from qshot.entities.version.page import version_page
from qshot.entities.version.page import version_sidebar
from qshot.entities.version.page import version_toolbar
##from qshot.entities.work.page import work_columns
##from qshot.entities.work.page import work_menu
##from qshot.entities.work.page import work_page
##from qshot.entities.work.page import work_sidebar
##from qshot.entities.work.page import work_toolbar
##from qshot.entities.work.page import work_toolbar_qclock

if __name__=='__main__':
	print('Imported everythinbg in %.2f seconds' % (time.time()-tm))
	qapp.quit()
