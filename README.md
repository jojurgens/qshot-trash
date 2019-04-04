qshot
=====

The pipeline that ate Tokyo

3.0 beta 46 fixes
-------------------

March 13, 2019
* Make WishList a default status on all projects
* Downported fixes from dev:
  - version_comp_output BooleanConfig
  - Gallery - self.toolBar.getGalleryToolbarFilters()
  - Gallery loader - don't die if no conditions
  - Shot toolbar: Fixed open_dir_command
  - Page._after_page_selected() no silly setUrl argument
  - SubTabs: Try/except self.signal_subTabSelectionChanged.emit
  - Fixed indentation error in lib.debug.wing()
  - Added setLevel() methods to FakeLogger
  - submit_qube use UNC path (\\qfile02\pipeline\pipeline\qscripts\studio\studio_1.0\studio)


3.0 beta 46
-------------------
March 2019

**GUI**
* Load tabPanels when shown and when tab selection changed
* Fixed error in Show History command and history query
* Added some widgets - radioButton, TextBrowser, DialogButtonBox
* Hide StepCombo on Seq page
* Mega update `copyData`, with dialog (merged from Master/2.7.7)
* Combine and use TaskFilters constant in box configs, and when getting filters
* `Page.addImage()` - use parent page selection when dropping on subtab
* Clean Task SideBar loading, applying prefs/bookmarks
* Cleaned Task SideBar loading
* Fixed auto-setting task filterbox height
* Fixed `selectRowsById`
* fixed loading Shot Details form
* Getting users by step is sloooow
* Secret arg to SubTab loadPanel()
* Qtray
  - Save/restore QLaunch settings
  - Added Maya Beta button (uses studio-dev)
  - qstart - use new system

**API**
* Started system fr processing events with plugins
* Deleted *api.activity*
* Cleanup Activity batch_update - gonna make cron tasks
* Started send_publish_mail.py
* Fixed filtering versions by shots/tasks
* Fixed filtering versions by shot tasks
* Getting users by step is sloooow
* qshot.config.gui
* Cleanup qshot.config.debug2/beta

**PATHS**
* Fixed `version['path_proxy']` error that killed Rv playback
* 5 digit padding on frame numbers

**QUBE**
* Use LAST qube_cache activity to get sync point (previous one got locked in db)
* Mega update Qube agenda statistics extractor genie

**REFACTOR**

* App code cleanup
  - Split application.App/Gui
  - Deleted old App methods.
    dbconfig, `__saveSettings`, `__restoreSettings`, `gui.register_app`,
    `gui.register_widget`, `gui.qapplication`, `gui.build_reload_button`/`wing_button`,
    `App.exec_()`
  - Moved *core/base_application.py* > *ms_project_sync/app_base.py*
* Renamed stuff
  - `FILTERS_CHANGED` > `filtersChanged`
  - ToolBar methods - `add_items_first` > `_addToolBarItemsFirst`,
  `add_items` > `_addToolBarItems`, `add_last` > `_addLastItems` (find usages helpers)
  - Renamed classes
* Deleted stuff
  - Removed trash from *qshot/lib* scripts
  - Deleted *lib/_qscripts_config.py, _qrender_config.py, _error_handling_test.py*
  - Extracted method getter to separate method
  - mdkir, mkfile etc unit tests
  - Improve/test path2str
  - *lib/error_handling.py*
** Debugging**
  - Cleanup `CatchErrorContext`
  - Added `DEBUG2` log level
  - Make Rollbar work when running *qshot_main.pyw*
  - core.support.DebugHelpers
  - Cleaning `SecToStr`/`TimeString` (Struggling with microseconds)
  - Cleanup `CatchErrorContext`

**Misc**
* Added `colkey` step
* Kongsberg thumbnail hack
* Versions/Rv/Qube
  - Removed QFile02 playback hack
  - Fixed `version['path_proxy']` error that killed Rv playback
  - 5 digit padding on frame numbers
* Mega update Qube agenda statistics extractor genie
* Qube requirements = 'host.os=winnt'
* TextDialog


2.7.7
================
February 2019

* Submit slap comp command
* Much improved copy rowdata, with gui
* Added some widgets - radioButton, TextBrowser, DialogButtonBox
* Add Qube id to version when avilable as env var (script run by Qube postflight)
* Shot/Nuke menu support multiple selected shots
* Purge frames cleaning - purging to qfile02

3.0 beta 45
==================================================
January 2019

* Insane amount of cleaning and deprecating old trash code
* Bugfixes all over the place
* Projectpaths improvements
* Cleaned and improved Qube scripts, Qube job caching, Render page
* Maintenance/cron jobs

**Qube**
* Qube caching mega cleanup
* Shot Qube filterBox - also filter by render type; better combo
* Moved Qube delegate/colors
* Render page fixes
* Qube scripts fixes
* Updated extract_jobinfo for Qshot gui on Sabeltann;
  moved silly setting of names to set_memory_restrictions.py
* Combined Qube setting memory restriction and job name.
  Doesnt use extract_jobinfo.py
  Deleted set_jobname.py
* Updated scripts for resolving project/entity from Qube job name
* Rename qube/scripts/qube_set_memorylimit.py > set_memory_restrictions.py;
* Set Memory: Don't lower value on jobs with no completed frames
* Qube JobName: Pass either jobinfo (result from extract_jobinfo) or just job ids

**Gui**
* process_dialog - cleaning, RenderPage toolbar uses it for calling qube_cache
* ShotPage version filters - limit to step
* Week dataSetter
* QLoad in Qshot - hide bottom tabs
* Main Qshot app can init Qload app and pass commands to it (used for explorer Maya commands)
* App.context tweaks; show in Qshot window titlebar
* NoteCount column/delegate
* Fixed PriorityDelegate being horribly slow
* MainWindow._dialogs

**ProjectPaths**
* resolve_path function names
* Replacing things w assetpath2, resolve2
* projectpaths cleaning
* context tests
* context: Simplified _extract_from_path(); resolve_entity()
* Cleanup launching Maya files; deprecated bats
* resolve path: Replaced split_footage() with split_sequence_root()
* Deleted resolve_path3.py - stupid attempt at relying on config files in file system for resolving entities to paths
* Projectpaths tests

**Takin' out the trash**
* Deleted Qgrid 1, darkscheme_standalone, Subversion stuff, Shotgun stuff,
  maya_standalone, Gallery Qube functionality, Qube things from Elias,
  shameful_hacks.py
* Moved scripts to qshot.config, qshot.config.tasks, stylesheet stuff
* Removed MovieDrop, Hiero scripts
* Moved help/tooltips
* Thumbnail Party


2.7.6
================

* Notes
  - Show Shot notes on seq page
  - Note.set_task_step() - Change auto create default to True
  - Automatically reassign note to corresponding task when step is changed.
    Create a new task if no task exists with that step.
  - Fixed joinedload of replies on notes* Filter notes by date
  - Show shot notes on seq page
  - Show warning before closing Seq notes while on Shot page
  - Bugfix reloading info panel after creating note
  - Only show warning dialog to Jo about obscure note.id bug
  - Added Cancel Note Email button
    https://github.com/qvistenanimation/qshot/issues/54#issue-389725803
  - Fixed joinedload of replies

* Shot page version filters - also filter by step
* Disabled stupid hack from Solan2 to drag'n drop notes in order to move them
* Fun with Pandas
* Make ShotStatus work with sabeltann
* AssetColumn colors (vfx, vehicles, setdress etc)
* Cheap int sort hack - just convert back to int in Model.sort()

**2.7.6 updates**

* Allow unc paths when dropping to Gallery. Added projectpaths/hacks.py
* Added colkey step
* Kongsberg thumbnail hack
* TextDialog
* Save/restore QLaunch settings
* Added Maya Beta button (uses studio-dev)
* Logging
* qstart - use new system
* output/comp hack
* Knutsen ShotForm
* Added Nuke dev to launcher menu
* Optionally load footage from qfile02


* Support for clothsim, hairsim versions
* Show correct version of LogWindow
  (https://github.com/qvistenanimation/qshot/issues/56)
* Drag'n drop from Gallery
* Better db uptime display
* dbconfig.show_render_pagex


**Files & Paths**
* Fixed create Maya scene bug (https://github.com/qvistenanimation/qshot/issues/55)
* Use step-specific Maya startfile if one exists
* Use projectpaths.shotpath for Sabel shot folders in menus
* Added projectpaths.shotpath