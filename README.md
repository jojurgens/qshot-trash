qshot
=====
**New in 2024**: New and improved bugs for more spectacular crashes.


# 3.16.10

* MegaNice OmniPlan importer
* Infinite Projectal pain 
* Started QShot Deadline jobs: Send mail via Deadline, using new Job table
* Task Status processor (not finished)
* Cleanup submit Rvio movs; 
  - Use Deadline REST; tests
  - Pass jobdata/plugindata overrides, tests
* Cleaning Explorer
  - Added VersionExplorer (also used on PlayList page); 
  - Made a class of explorer_paths (not actually in use)
* QSshot 4 backporting
  - QLoad Beta fixes, works in Maya/Py3
  - Start supporting QLoad Beta in Maya (qshot-stable)
  - API: Clean filters functions
* Deprecated old Google Sheets exporter, renamed and cleaned a few tests


# 3.16.9
* EntityForm fixes
* Clean Note loading a little bit, lots of tests
* MySpace loading via app.context_changed
* Deprecated old ShotPath class
* Fixed bug that suddenly showed up when trying to iter empty EntityList (shot.tasks)
  make sure empty list is inited with empty=True
* Api 2, some sync from Qshot 4, test fixes, fun fixes from QShot 4
* Fixed retiring notes - some relationships (movies, takes, scenes) have been removed
* Fixed Cfx tasks on FullGass playlist page
* QClock week combo goes all the way back to 2021

# 3.16.8
* Save task status from PlayList page
* TagFilterBox colors; tag color fixes
* Fixed retiring notes - some relationships (movies, takes, scenes) have been removed
* Projectal fixing
* Extracted `fileSavedDialog()`
* Some menu cleaning'; accellerators & hotkeys
* Fixed export html commands on Shot and Seq pages
* get_entity_thumbnail_path() bugfix
* qsd write qshot metadata command; added qshot.programs.houdini
* Bulk create tasks - updated, ran on FullGass, tests
* Disabled saving metadata when scanning versions
* Use same steps on Sequence as on Shot
* Fixed incredibly annoying py3 QGrid show/hide columns bug
* Show Task code in Hours page
* listWidget iconMode experiments on version sidebar
* Start moving sidebar boxes: Extracted ListFilterBox, TagFilterBox



# 3.16.7
* CfxManager
* Projectal - first round of syncing
* Deprecate lots of `fm` columns and add `pj`
* Added `auto_replace_session` option to sql.execute_query()
* api2 typehint fixes (Nuke 12 incompatibility) - deploying api2 to all Qshot releases now
* Docs cleanup, moving
* QLoad:
  - Qload Legacy cleaning; Starting to deprecate old QLoad
  - Major cleanup of filelist loading; set attrs explicitly on AssetVariant; docs
* resolve_versiondata - added support for colorspace in filename; cleanup tests
* Scan Versions:
  - Fixed versions with color space in filename
  - Restored 'beauty' in filename
  - Option to only scan versions that already have versions of given step
  - Fixed setting Version code & name
  - Tiny bit of cleaning
  - Don't raise on exr/jpg mismatch errors
  - Started imseq validator
  - Added versionfixes to maintenance jobs
  - Fixed versions with color space in filename; fixed setting Version code & name;
    not setting code and name attrs on on FileSystemVersion, tiny bit of cleaning
  - New, clean refactored extract_renderpasses/aovs with tests,
    handles colorspace in filenames, generallya lot cleaner and deuglified
* Improved Qgrid Task cards; some related fixes and card html cleaning

# 3.16.6
Oops, seems I skipped a version...


# 3.16.5
* Fixed showing correct Create Files & Folders qsd dialog
* Less noisy `save_hostinfo.py`
* Fixed clipBoard.mimeData error in Python 3
* QGrid: .    Currently lots of ugly debug code

* QGrid cleaning↵↓
  - deprecated _subtabNameHack
  - removed model, sortBy, groupBy arguments to ViewManager
  - deprecating some stupid trash
  - getting rid of Model.sourceData, itemData - use rowData!
  - cleaninhg GroupItem - inherits TreeItem, not RootItem; ensure passed data is GroupingRow
  - replacing `item.getRowInfo()` with `item.rowObject.getRowData()`
* Gui build cleaning: Renamed contextmenu `addItems` methods
* Rename app argument to Page; renamed app18; use _pageApp not app for easier code seacrh
* Gui build cleaning: Auto detect toolbar module
* Synced QTemplates
* SQL format_query() - format BooleanClauseList
* Improved Tags query - respect and/or; Shot page tag filterbox



# 3.16.4
* QSettings: Fixed saving Qt.SortOrder
* ProjectForm fixes - added lenth, render date custom columns; hide Edit Project option in toolbar;
* EntityForm support custom columns, date fields with checkbox to clear
* Better option form with presets for Submit Cache gui (with QCache 2 on FullGass)
* Note textWidget height fixes, html replies
* Cleanup note ui
* TaskStatus mega refactor
* TaskStatus: removed bid days, worked
* Task.status_changed - Don't register changes between Approved and Final - they're pretty much the same, and we need to track the date that it was initially set to either
* Plotly render burndown
* Starting to implement new version loading options
* Deprecating Version.master


# 3.16.3
* api custom_query: Find shots/versions with date mismatch between steps
* Pass path_template to get_subdirs() when scanning versions, formatting
* Split SQL statements into list to ensure they show up complete in RollBar
* Option to not show hours in length columns
* REST api: Allow passing query params as kwargs or as dict; use dev server when running qshot beta/dev; docs
* Deprecated some project properties (show_in_old_projects_menu), some cleaning, docs, comments
* Date formatting: Show number of days as well as weeks/months/years



# 3.16.2

* submit_cache
  - Auto build options gui from list of flags
  - Works with fullgass/qcache 2
* Don't use old Version.get() when resolving thumbnails.
  This should stop thumbnails from being unnecessarily regenerated when scanning versions
* api
  - taskwork: Avoid sending stupid RollBar reports for EVERY taskwork with wrongness - only report at the end
  - update `recycle` argument
  - SQlite fixes
* Bid days: Only update specific sequences
* Show multi-edit first in contextmenus (before playback in shot menus)
* QApi credentials cleaning & docs; better error catching/reporting on failed requests
* Qt:
  - QWebView/QtWebEngineWidgets compatibility (disabled in Qt 6)
  - Cleanup/rename `_init_qt()`
  - PageTests logging, try to figure out crash while running tests; avoid _lastLoadARgs error on subtabs
* Fixes:
  - Deprecate some TaskGroupDefault columns (fm, errors)
  - Don't fail setting random Create Project values when missing defaults in database (resolution)
  - Qt Desktop screenGeometry
  - qshot.request()/_api_request() (delays importing funky wrapper)
  - Don't die if fetching columns for none-existent project
  - Lower RollBar level for pesky note bug
  - qt darkScheme setSolidPattern
  - Disabled editing version layers.
* QGrid:
  - Cleamup Copy Data; toggle all/visible columns
  - Deprecating some old trash, cleaning
  - Standalone prefs saving

# 3.16.1
August 12, 2024
* Rv
  - New Rv cutlist builder for PlayList with better handling of handles.
  - Updating PlayList to use api2.
  - Refactored reader to also fetch shots.
  - Some careful and polite cleaning of main playlist class
* GUI
  - Cleaned VersionSummary a bit
  - version code colors
  - deprecated old qgrid.data.Cell class
  - Launch PlayListWindow from shot page
  - Fix Note save; app messageBoxes, active users in taskwork page
  - Fix Shot details spacing of boxes; moved some old SM comment boxes
  - Fail correctly when dragging shots with no versions (deferred)
  - Fix qdead import wrongness
  - Fix note replies height
* Render Page:
  - Updated to use qgraf code for finding bathes
  - Grafana links in render page
  - some cleaning and fixes all over
* Sql/Api
  - api/model repr
  - Better version resolver for 2023 paths
  - QApi/Mac submit hours
  - Backport Qshot 4 api to Qshot 3
  - Schema: Removed primaryjoin_str
  - Schema: Radded primaryjoin2 on m2m relationships for compatibility with api2
  - Unittest database init fixes - ensure using SQLite
  - Updated bulk_create_tasks.py
  - Added Note.closed_by

# 3.16.0
First official Python 3 release
Replaced QSettings with JsonSettings. Mega refactor of lots of prefs saving>

Note app cleaning:
  - Start using newer core app
  - NoteApp._createNote() alias method  -
  - Dividing NoteWidget.buildPanel() into several functions
  - Formatting & docs  -
  - NewNoteBox inherits qtwidgets.Frame
  Fixes:
  - Enabled DEBUGMODE
  - Clean Sabeltann2 status config
  - Enforce sidebar_seqlist2 in most places    -
  -  Hide Version status column in playlist page   -
  -   Use qpurge-dev   -
  -   Added Hot&Keys to some shot menus   -
  -   patobject hack for cfxsim cache   -
  -    qtwidgets.Frame   - JsonSettings Qt.Orientation fix   -
  -    Start implementing cleaned up playback page baseclass
save_hostinfo
 - use regex for extracting version;
 - add py2/py3 to `last used` string
Different py2/py3 splashscreens based on Python version.
Added -reset_settings argument PyQt4 settings bugfix (orientation)
Fixed data copying in getCardHtml - task cards work.
Grid load
 - agressively deprecated old version loading options;
 - increase instaLoad limit to 100
 - simplified version loading
 - cleanup timing; deleted old timing code
Restored old taskmenu date widget
  Task page Explorer
  Added TaskWork.hours_updated, status_updated
  Clean credentials
  Don't import VLC when not available; MediaViewer still works without VLC
  QLoad fixes
   - get_asset_variants() helper function (used by QPurge)
   - Moved/renamed AssetVariant etc (cherry picked from old branch - QPurge needs this)
   - repaired save/restore window prefs; store as dict, not using QSettings begin/endGroup()
  Cleanup window save/restore settings; ensure window is possible if it was on a monitor that's been detached

# 3.15.4

* QSettings fixes, compatibility fixes before switching to Py3.
  - repaired save/restore window prefs
  - store window prefs as dict
  - not using QSettings begin/endGroup()
  - fixed default window sizes
  - Cleanup save/restore settings (pos and size).
  - Windows can track their children and close/hide child windows when parent is closed/hidden.
  - Default size and position
  - hiderOnClose argument
  - Cleanup windowId/objectName
  - Renamed CreateActivityDialog
* QClock comment required
  - Show gui warnings on taskwork entries that require a user comment
  - Added 'comment_required' column to TaskGroupDefault and TaskGroup tables.
  - Magic TaskWork.comment_required and comment_missing columns calculated by SQL queries
  - TaskWork.comment_missing calculated by gui
  - Show dialog with combo for selecting target when merging TaskGroupDefaults
* RollBar:
  - Better debug info
  - optimize entity lists sent to RollBar
  - allow safe_repr on qshot, qscripts, qcache etc objects
* Py3. Qt5/6:
  - WebView fixes
  - FunkyFloatEdit - takes either `.` or `,` as decimal separator.
    FunkyFloatEdit - Disabled broken funkiness
  - Fixed decimal points in hours group summaries and hour sums in QClcok buttom bar

* Fixes
  - Jump to page/selectSequences - cleanup and improve
  - Drag'n drop to Maya: Use 'latest' version, not 'v001'
  - Cleanup entity_grid.PageGrid()
  - Added improved timing to entity_grid_load.GridLoader()
  - Fixed bid days float inputBox
  - Cleanup TaskWork columns; deprecating compare columns
  - Clean qclock/api/taskwork.py a litle
  - Added sequence column tooltips
  - Added dict row support to PrettyTable
  - QClock constants
  - Renamed api.resolve_entity() > resolve_one()
  - Moved global Python exe paths to config.environment
  - Deleted SecPerDayContextMenu from shot page (update seq bid)
  - Enforce sidebar_seqlist2.py
  - Show restart/start new buttons in header
  - Deleted qgrid _updateRowsOnController
  - Fixed resizing QGrid thumbnails with control+scrollwheel



# 3.15.3
* Mega bid days update - apply_bid.py, sum_sec_per_day.py, transfer_bid.py
* Cleanup PopupMessage; added standalone popup message functions
* Remove app dependency from Explorer, FileInfoWidget, MediaViewer, Vlc
* Destroy VLC widget when parent panel is hidden
* Deleted slightly newer version  of Spyder Explorer that was never used
* `dialogs.showMessagebox()` - cleanup messageBox helper methods so the only ones used
  are `app.window.show_info`/`warning`/`error` and corresponding in *window.py*

# 3.15.2
* Mega refactor FileBrowser on Aset and Shot pages
  - Mega upgrading Explorer to use qtemplates for 2023 paths
  - QTemplates: Snazzy new PathObject, supporting cache and output
  - Separate Explorer and Toolbar for assets and shots
  - Use legacy Explorer for projects older than sabel2/fullgass
  - FileInfo widget imprivements; use same widget for legacy and new explorer
  - UsdView launch animcache/slaprender; SmartAss
  - ShotMenu: Updated FolderMenu for qtemplates/2023 paths; added Usd menu; cleaning and formatting
* QClock:
  - Activity Panel: Avoid evil bugs with taskgroup and task widgets not clearing properly
    when switching projects (long story, but the restoreSelection function was initiating
    another context load in the middle of the previous ones, so widgets weren't populated corrrectly)
  - Clear context when top level items selected in project list (commercial, feature film, etc)
  - Better api.taskwork errors
  - Don't retire taskwork records that have hours
  - Disconnect TaskGroup when retiring tasks
* SQL:
  - When user passes id to constructor, we will fetch the record matching that id from the
    database rather than creating it
  - Deprecated Media, Work, ProcessedEvent, Thumbnail tables
  - Clean database.py; warnings; logging; deprecated old config file for running with test_database
  - Starting to clean up and deprecate columns
  - Set too long VarChar columns to Text
* Api:
  - Added resolve_one_strict()
  - Avoid error on EntityCache by skipping query if no project id or entity ids passed
  - Deprecated `declarative` argument to resolve functions
* Gui
  - *Hide Omitted* filter on asset page
  - Moved Qt gui/page tests, added menu tests, some cleaning
  - TextDialog fixes & cleaning
  - Avoid too many warnings about duplicate objectNames
  - TaskSummaryDelegate: Only show icon and user initials when task column very narrow
* Versions
  - Removed layout, block, anim, light options from version scanner gui
  - Version code colors
  - Scan versions: Better error message when duplicate versions
  - Added LightPrep step to playable steps on Sabel2; disabled *Search for New Versions* on layout, block, anim
* Fixes
  - AssetFile page cleaning
  - Removed lots of old trash from environment.py
  - ArgParse: Added -print_imports, disallow abbreviations
  - Added -log_all argument (enable all logging options)
  - Clean loggers.py; deprecate QshotLogger.RAISE(); deprecating loggers2.py



# 3.15.1
* 3.15.1e - Activity Panel: Avoid evil bugs with taskgroup and task widgets not clearing
  properly when switching projects (long story, but the restoreSelection function was
  initiating another context load in the middle of the previous ones, so widgets weren't
  populated corrrectly)
* QClock create_missing_studio_tasks() - error reporter had errors when finding tasks
  with no taskworks
* 3.15.1c - UsdView fix load SmartAss; Added LightPrep step to playable steps on Sabel2;
  disabled Search for New Versions on layout, block, anim

* Mac:
  - Rv playback
  - Mac project paths hacking
  - Add Mac projectdir path to ProjectCache projects
  - Show logfile; logfile path similar to Windows
  - Fixed sys.path vendor dir (dateutil); splashscreen
  - Qpath.selectfile()
* Rv
  - Rv path cleanup
  - Mac Rv playback path hacks
  - Moved rv session path getter to environment.py
  - Removed DJV option, other old trash, qshot_playlist_legacy.py
* Improve sys.path setting; works better in Maya and on Mac - works with Maya py3
* Cleanup Api credentials
* Fixed Qshot snapshot history dialog
* Fixed loading Shot Details (incompatibility with new CenterTabWidget)
* Show Editorial step in taskfilters
* Check for settings file on server and warn if unavailable
* Cleanup Api credentials
* Added support for REST query to ProjectCache
* Rv: Takin' out the trash - Removed DJV option, other old trash, qshot_playlist_legacy.py
* Rv path cleanup
* Move STORAGE and storage() to environment.py



# 3.15.0
QCLock submit hours to approval
Happy Hours page

* QClock
  - Show Hours page to everyone
  - QClock date fixes - ensure date is within the current week range. Use set date when creating activities.
  - QGrid force columns width (TaskWorkPivot)
  - Added QClock launch/version columns to Computer table/page
  - TaskWorkPivot submit to approval
  - Megaclean and combine QCLock/TaskworkPivot hour columns
  - Syncing TaskWork/QClock hour column: update colors, text color depending on status
  - Clean and combine QCLock/TaskWork toolbars, adding submit hours/set status functionality
  - QApi: Hard coded urls for now, since we will put dev in front of prod
  - Don't allow changing status when it is already set to review or approved
  - Fixed QClock form signals
  - QCLock: Don't allow editing hours when status is Review or Approved
  - Submit TaskWork to approval; show status in gui
  - Option to show QCLock hidden, in order to then only show the add Actvities panel
    inside Qshot. Then refresh hours page in QShot when TaskGroiups are added through
    QCLock.this way. Auto turn off Hide Zero when adding new taskgroups
  - QClock events - app/window emit signal `somethingHappened` after... stuff has happened.
  - Fixes; repaired TaskWork text search
  - Submit to Approval buttons

* Stuff
  query: Filter on id AND code when text search is digits only
  query: Better NULL/'' filtering on TaskWork
  Fixed opening USD asset files with 2023 template, using QTemplates
  Retire fixes; auto add include_retired argument to query when passing Table.retired==True
  QLoad 4.2.1 - Load USD command
  save_hostinfo fixes, added more stuff
  Help menu
  Quick py3 prefs hack - save under different name
  Page: getting rid of silly old debug names for app; add aliases for entities(), selectedEntities()
  QGrid: Make sure globalGridOptions has all defaults


# 3.15.0

## January-March 2024

### 3.14.2
* New date filters and Software tab on User page.
* Retirement of TaskGroups functionality.
* Enhanced Admin page navigation and UI updates.
* Retire TaskGroups
* Tearoff bottom panel
  - Pretty colors
  - Happy thumbnails
* Some filthy compatibility hacking when resolving versions
* Don't save events when setting task status after render has completed



### 3.14.1
* Scan Versions fixes & clean - updated to work with 2023 paths
* New version resolver for 2023 paths (Sabel2)

### 3.14.0
* Approve hours in QShot
* Lots and lots of improvement to TimeLog (taskwork) pages
* Totally new date filters box on TaskWork page

### 3.13.6
* Arnfinn's Monthly Dump - Jupyter export QClock month data

### 3.13.5
* Mega clean Create Activity panel, remove duplicate code, added 'Show Hidden' filter

### 3.13.4
* Upgrade QApi's version of Qshot
* Disable wheelEvent globally on QComboBox, QSpinBox etc
* QClock: Bugfixes on change from 2023 to 2024 - use date, not week

## 3.14.2
* Repaired TaskWork text search
* Clean LoggedInUser a bit, try to avoid bad bug
* Change namespace for qclock.config.columnkeys to _
* Better way of overriding wheelEvent on QComboBox, QSpinBox, QDoubleSpinBox
* Totally new date filters box on TaskWork page
* Don't capitalize combo display string (tag combo etc)
* Fixed SoftwareAssignment active/status (comment) - added Software tab on User page
* Group TaskWork queries by taskwor.task_id AND user_id
* Retire TaskGroups
* Adding django-like Meta configs to tables; custom/verbose/plural entity names
* Go directly to correct Admin page; added TaskWork page hotkey (Alt+L)
* Tearoff bottom panel


## 3.14.1
* Scan Versions fixes & clean - fixed bugs with 2020 paths; updated to work with 2023 paths
* New version resolver for 2023 paths (Sabel2) - gives us better name/code/layer detection on version scanner

## 3.14.0
* Approve hours in QShot
* Lots and lots of improvement to TimeLog (taskwork) pages
  - Pretty colors
  - Happy thumbnails
  - Edit hours in Month View (TaskWorkPivot)
  - Only show current month in TaskWork TimeLogs sub panel
  - Cleanup and make separate classes for hours and Activity columns
  - TaskWorkPivot pretty colors, activity column display
  - Limit TaskGroupDefaults list to those with version 0 and 2
  - Merge TaskGroups - use hidden status to decide what to merge
  - taskwork group summaries
  - Hours page month-selector & summary widgets
* QClock
  - Replace QClock app core with new one
  - Improve & clean TaskWorkPivot reader
  - TaskWork error checking
  - Totally raise exception on 'Task/TaskGroup mismatch'
* Communication between panels/tabs
  - Starting mega refactor of central tabs
  - Moved TaskWork and TaskWorkPivot tabs to new CentralTabWidget
  - Added `subTabBuilt and `pageBuilt` signals to page
* QGrid
  - Set columnVersion on ColumnConfig classes, in order to force restoring to defaults.
    Not enabled yet.
  - Pass full ColumnConfig to Controller and on to ColumnList
  - Specify model sortValue
  - QGrid columns - smaller minimum column width
* Gui
  - Fixed asset type/subtype menu bug
  - Tag filters toggle is/is_not (asset page)
  - Yellow In Progress status icon!
  - Page loading - passing args to pages and DetailsTab
  - Hide menu on StatusColumn when editable is False
* Qt:
  - Make Qt resource from icon/pixmap - PyQt4 hackfix
* SQL:
  SqLite in gui fixes
  Change some version columns to Text


## 3.13.6
* Arnfinn's Monthly Dump - Jupyter export QClock month data
* QClock: Clean ActivityPanel a bit, hide project checkBoxes
* Mega refactor logging setup
* Updating initial sys.path setting; deprecating usage of `imp`
* Rv session file formatting

## 3.13.5
* Mega clean Create Activity panel, remove duplicate code, added 'Show Hidden' filter
* Added 'hidden' column to TaskGroupDefault
* Show warning when tb not set on project; added project.tb to TaskGroup
* Moved Create Taskwork debug poopers to separate file
* Computer: Added print local disk space command

## 3.13.4
* Upgrade QApi's version of Qshot
* Cleanup schema writer a little bit
* Disable wheelEvent globally on QComboBox, QSpinBox etc
* QClock: Bugfixes on change from 2023 to 2024 - use date, not week
* Parametric queries
* sql.execute_query() - Added query names, inject_entity_type to sqh execute_query()
* Deleted old ProjectCache
* 'qvisten_assets' fixes (fake project for showing all assets across projects)
* Project webpage button
* Use api query, not custom AssetInfo class, to get types and subtypes for combos in
  Asset grids. Updated refresh methods
* Fixed query group_by
* Added Project.ik_cost,


## 3.13.3
* QClock:
  - Only update summaryWidget when refreshing flex; avoids evil crash
  - Add project to day placeholders
  - Show error when project missing tb; refuse to save taskworks
  - column colors on holidays
  - Log time in the future and next year
* QGrid Html column experiment
* Purge animcache command (qpurge 1.beta2)
* Updated ssh command; added qshot msg command
* Computer: Fixed username validator, restored tag column
* Hotkeys for Folders and Nuke contextmenus
* scan versions & menu path hacks; add Sabel2 slaprender, animcache render/files
* Explorer:
  - Cleaning & formatting
  - Button/menu for switching between different steps when showing output folder
  - Pass parent page all the way down



## 3.13.2
  * Switching to relay mail in QApi
  * Easier switch QApi server; switching menu
  * Don't allow retiring tasks that have taskworks connected
  * Override step names in gui; hide some steps
  * Added Sabeltann2 task step config; animcache & slaprender steps
  * Disable flex hours thread option (trying to avoid crashing)

## 3.13.1
Now includes new and improved bugs for more spectacular crashes.

* Version purge/restore commands
* Logging:
  - Better logging output
  - repr methods, type hints, cleaning, fixes, helpers, stdout logger
  - Optionally log extended error from report_exception()
* QClock
  - get additional user data (payment_type); cleaning cached user list
  - taskgroups: Cheap hack for freelancers vs employees
* Open folder fixes
* Funky colors in ProcessWidget
* Start QPath 2
  * Cleanup Qpath options
  * Clean Qpath backslash args & options
  * Maybe rename to Qpath, qpath or something
* Don't scan crazy amount of version folders when right clicking lots'a versions


## 3.13.0

**Create Projects**:
Completely redesigned GUI for creating and editing projects, including:
* New mega project dialog with Project form and TaskGroup tabs.
* Project validation
* Project emails
* ProjectMenu imprtovements

**GUI:**
* Fixed save/restore DateBox & ProjexBox settings (taskwork page)
* Console in Houdini
* TaskWork text search
* Command delegator: Look for method with same name on page
* Fixed showing TaskWork in Task pages; increase task count limit when loading taskworks
* TaskStatus GUI fix

**API and Backend**
* Api filter conversion scripts
* Retire: Don't die on partially retired record; enable retire seq only for superusers
* Include custom columns with rest/find queries
* `api.software` improvements and endpoints
* Check database name and show error if using outdated version
* SQL
  - Sqa record serialize()
  - Cleanup sql.model repr methods
  - Starting PostGres support (very experimental)
* EventLog:
  - Cleaning & formatting; cleanup `set_()`
  - Don't save events when setting default values, or old and new values are `None` or `""`

**Experimental**:
*  QLoad 5 alpha
*  Use json settings instead of Qt QSettings
*  Save and restore gui preferences in JSON format
*  pyi test
*  Feeble attempts at a more advanced Docker setup


## 3.12.4

* TaskWork page improvements - better filters, text search
* Extenderd TaskSummary info in tooltips
* Cleanup task model classes
* Launch qsd Create Asset dialog

### QClock/TaskWork
  * Merge TaskGroupDefault records
  * Show recent taskwork entries and versions in task tooltip
  * Disconnect TaskGroup when retiring TaskWorks
  * TaskWork/TaskGroup sidebar:
    - Better text search on TaskGroup and TaskWork pages - id, nfi number, etc
    - Added grouping to Projex boxes
    - Toggles for active user/project, ended taskgroup
    - Better text search
  * QClock: Show per-week flex hours
    - Cleanup api rest requests
    - Avoid crash by updating flex too much
    - Fixed deleting taskworks from TimeLog page
    - Select project when opening Create Activities window
    - created_at/updated_at columns in TaskWork page
    - Disable evil TaskWork/Task activity change hackfixes
  * Separate ended activities in TaskWork activity menu
  * Show NFI number in Add Activity panel
  * Added subtabs for Asset, Seq, related TaskWorks on TaskWork page
  * TaskWork debug data in DataTree
  * Fetch all hours from TidsBanken and show in panel

### Sql/Api
  * SQL
    - Switch to new model_task.py - moved task tables to separate file (Task, TaskGroup, TaskGroupDefault, TaskWork, TidsBiffen)
    - Cleanup Task classes - type hinting, column declaration
    - Experimenting with __new__ on SqlA classes, so that we can fetch an object by calling with the repr text
    - Better repr on SqlA objects - specify columns; use ('projectname/code', id) as default
    - execute_query() - Don't autocommit when only doing SELECT statements
    - Improve text search with list of ids
  * Api
    - Added SoftwareAssignment helper functions and endpoint for Retool
    - AVoid infinite megaload when empty conditions

### Gui
  * Launch qsd Create Asset dialog
  * DefaultPageConfig auto add data table (qadmin pages, taskgroup/work), clean qadmin pages a bit
  * Combine datatable modules into one (qadmin pages)
  * Added Project url column; UrlDelegate
  * Stupid Note reply height
  * Make what projects show first in projectmenu configgable
  * QGrid
    - Combine qgrid view classes; extract Box/List view to separate module
    - Re-enabled private columns
    - Cleanup QGrid ViewButtons
    - Track calls to model.layoutChanged(); avoid updates that messes with column widths
    - Experimenting with highlighting active cell & control-click top highlight column
* QT
  - Cleanup icon qrc
  - Removed custom wordwrap delegate
  - Formatting

### FIXES
* Get RollBarf tokens from studio.config2
* Override RollBar max reports setting when force=True
* Restored disabling stdout and domnt write it to logfile. Was getting Bad File Descriptors errors with pythonw
* Rvio export width/height bugfix
* Set version width/height maintenance script



##3.12.2

  - Create CustomColumn bugfixes (list columns), list column display & saving
  - Sync QDebug 1.2.1
  - QGrid Edit Selected: Set big limits on float fields, set same value if all rows have same value, select text
  - Trying to fix problems with assigning tasks correctly after taskgroup has changed on taskwork
  - Run Update Bid Days/Status from Seq toolbar
  - Added Stuff table
  - Page.thumbnailCommand
  - Computer page cleaning
  - Computer page text search
  - Page gui debug menu, type hints, cleaning
  - QMessageBox parenting (avoids PySide2 crashes)
  - Ã†Ã˜Ã… ï¿½ï¿½ï¿½
  - retire: Avoid error from EventRecord when detaching tasks from parents
  - SideBar search filter input pretty
  - Show seq bid calculations
* Show seq bid calculations

##3.12.1

* QClock:
  - Tidsbanken rightclick commands
  - Debugging TaskGroup.project bug
  - QClock/TasWork columns
  - Create TaskWork/Group debug & docs
* Sequence Bid Days
  - General claning
  - Print calculations
  - Ensure we only set bid on anim & layout tasks
* Sequence Status - Drastic refactor
* Startup
  - Added qshot.SESSION_NAME; include in logs, RollBar reports, EventLog records
  - Improved logging to file a lot
  - Ensure set_sys_path(), yaml hack, setiup_logging() called at startup
  - Avoid calling set_sys_path() getting called multiple times
  - VerboseSysPath hack
  - General cleaning.
* EventLog:
  - Removed description, meta columns - disabled description setters but keeping for reference
  - Fix validators (attribute_name etc)
* QDebug: Improved printing and added logging when reporting exceptions
* Improved `Copy Data to Python Dict` command


##3.12.0

###ProjectPaths
Mega refactor - use Qtemplates for most things
* BRUTALLY deprecate old ProjectPaths; replacing with filesys.PathTemplate
* Updated templates to match reality
* Query both ugly old system and QTemplates when getting paths
* New QTemplates template_2020_1 with basic version support. Works with projectpaths_new.
* Start using QTemplates for shot paths
* Only use vendorized qtemplates (qshot.lib.qtemplates)
* Scan versions: Update to work with new ProjectPaths/QTemplates; simplifuy getting render rootdir and render version dirs
* Deprecated assetpath2
* Use new system in Explorer and Shot Menu;
* Major cleanup - prepping for QTemplates refactor
* Split old/new projectpaths modules; auto select when importing
* Cleanup lots of paths, to make searching for ProjectPaths usage easier
* ProjectPaths keys

###QLoad
Bunch of improvements, compatibility with Qshot 4/QLoad 5. Uses Qtemplates
* Show old and new gui in split or tabs
* Main Explorer panel
* QLoad 5 beta backported from QShot 4

* Copied new app_2022.py from QShot 4 alpha branch - used by QLoad 5
* Stop scanning snapshot folders; fixed snapshot thumbnail
* Cleanup old/new gui settings, old deprecated readers, main panel layout
* Relative imports
* Old gui fixes
* Deprecate old gui class
* Use snapshot thumbnails when ProjectFile has no thumbnails.

###Stuff:
* SQL: Bugfix repr (py2/3 encoding issues)
* Formatting
* QLoad: Fixed task filtering (again)
* Added -print_imports flag; print SqlAlchemy/PyMysql info
* Scan versions unittests
* QCLock: Fix dupe tasks hack
* Submit Version unittests
* Qt QMimeData fixes, drag'n drop
* Qt logging
* QGrid: Maybe possibly fixed that resize/grouping bug in py3
* Disable TagEditor1
* Start replacing core.Application with simplified Application2
* SQL: Cleanup creating sessions - renamed _session attr; printing
* SQL: Removed old Flask session hack
* Cleaned _qshot_bootstrap.py, removed some redundant globals; removed qshot_deploy dependency
* Moved icons back into main QShot repo



##3.11.7
* Project form/Create Project improvements
  - Fixed Save thumbnnail (not on mac)
  - More validation
  - Check if code is in use, and if there are similarly named projects
  - Added Brand, Department etc to forms
  - Deprecated Project Details
  - Clean Project overview page
* Create Entities
  - Moved methods to main window > CreateEntities(), deprecated old create shot
* Misc
  - QLoad: Fixed reload after create files/variants
  - Store all pages on PageManager._allPages
  - Clear ProjectCache methods
  - Allow using int/float as value in combo
  - Execute method with matching name (if any is found) from Window._command_delegator()
  - Fixed page reload (signal from toolbar)

##3.11.6
* Qload fixes:
  - Better highlight of loaded files
  - Repaired task filters
  - Fixed grouping; added grouping options menu; fix highlight hovered
  - Use snapshot thumbnails when ProjectFile has no thumbnails.
* QT: Fixed PySide2 qrc


##3.11.5
Merge branch 'fix/login'

* Hide login menu from normal users
* Login: Deprecated login dialog; show warning if user not logged in
* Login: Disable save + various widgets when unknown user
* SQL: Disable event log on most Version columns
* qdebug: Fixed adding extra data (qshot version etc to RollBar reports)
* QTemplates/QLoad 'asset_latest_file' - reference latest on projects that support this
* QClock flexhours debug
* Fixed 'My Tasks' filter on task page
* QLoad: Add fbx on Sabel/look; ref latest mb; lowercase asset type in folder paths

##3.11.4
* Playlist page: Save task status
* Playlist page fixes
* Fixed adding rejection notes on versions
* Cleanup computer page & table a little
* Limit cached column values to retired=0

##3.11.3
June 20 2023
* save_hostinfo(): use REST only; works on Mac
* Submit mov: Fixed Deadline batchname
* Maintenance scripts fixes
* QGrid: Fixed group summary offset
* TaskWorkPivot: fixed status; display fixes, fixed query grouping
* Project page: Departments filter
* SeqList: Switch to new version, use XTreeWidget
* Scan Versions:
  - Agressive failure mode when running in Deadline
  - Don't die when version only contains exr
  - New py3 __main__, funky unittests
  - Type hints, docs, cleaning
  - Check arg types
  - Updated renderpass (AOV) regex
  - Return 'ExtractAovError' as str when wrongness
  - Skip very wrong version names
  - Disable RollBar
* ProjectMenu mega upgrade
  - submenus per department
  - ubmenus with all projects alphabetized
  - extracted projectlist sorting to standalone class


##3.11.2
May 2023

* QAdmin: New admin area in gui, with projects, user, QClock stuff and various Qore pages
* Improved TaskWork page for linje
* New and better Date filter box
* Lots of Mac fixes
* QGrid: Auto create columns based on db schema


* QClock
  - Create Activities
  - Show flex hours
  - Retire TaskWorks
  - Group by exact date
  - Change TaskGroup on TaskWorks in gui
  - Switch between db and various QAPi versions from secret menu
  - Show warning when editing hours and user not logged in
  - Show TaskWork selection summary in toolbar6
  - TaskGroup & TaskGroupDefault pages

* QClock db & api
  - Cleanup TaskWork mega query; added TaskWork grid columns; use mega query on TaskWork page; renamed query functions
  - Moved QClock SQL queries
  - TaskGroup SQL: Added debug columns, label & category validators
  - Create TaskGroups
  - Validate project data
  - Fix setting taskwork on TidsBiffen records
  - Bugfix adding TaskGroup on taskWorks when copying
  - Set TaskGroup correctly on TaskWorks
  - Do include taskworks with retired tasks
  - Query thread: Support multiple endpoints (used for both flex hours and tidsbiff sync)

* QClock Fixes
  - Deleted old QOre pages & models - Qa_hours, Qa_activities, Work and other Qore crap
  - Remove qshot._RUNNING_QCLOCK; show QClock as child of QShot window
  - TaskWork page pretty colors, Activity menu
  - Run tidsbanken trigger in QThread
  - Deleted injecting asset data into TaskWork._metadata
  - Doing Create Activity panel
  - TaskWork page: Set Activity menu; filter by missing activity
  - toolbar buttons, show database_settings path in QShot env info

* QGrid
  - Html headers, color highlight
  - Fixed private columns; made all silly Version mov columns private; fixed some duplicate columns issues
  - SimpleCellValueMenu: take callable as `values` argument
* Maintenance scripts
  - Cleanup sequence_thumbnails.py
  - Cleanup thumbnail maintenance
  - Task Maintenance: Fix and cleanup task_set_thumbnail_shot()
  - Task Maintenance: Trying to deal with none-qshot tasks when detecting duplicate tasks.
    This gonna need a major refactor and cleanup
* Scan Versions
  - Cleaning & docs
  - Scan versions: Combined get_dates and get_size arguments into get_stats - and actually respect it
* API
  - Allow returning default from ProjectCache.get()
  - Avoid prolems with calling __len__ while Wing is active
  - Central config for what user columns to fetch; leave out `fm`
  - Fixed add custom columns
* SQL
  - Cleanup replace_sessions(); added extra `disaster_recovery()` and `recycle_session()` helpers functions
  - Schema: Add `other_side` to relationship data
  - Support multiple locations for database_settings.py
  - When `code` is changed on `Project`, `Sequence` or `Shot` records, update corresponding
    `projectname`, `seqname` or `shotname` attrs on linked records.
  - Silly json column hackfix
  - Db credentials fixes
* Gui
  - Clean setPage(), start splitting up to multiple methods
  - Deleted old Project form
  - Page switching
  - Page switching; auto set project from selection
  - Shot SideBar save/apply prefs fixes
  - Show LogMenu hotkey, logging fixes
  - xtree Project box
* Fixes
  - Rv: Fixed bug where it would suddenly play movs instead of imseq
  - Cleanup disk and database checking during gui launch; hide splashscreen properly
  - Git `deletelocal` command
  - Don't die if qtemplates/pyaml can't be imported
  - Fixed ProjectPaths tests
  - Start implementing new DefaultPageConfig class; added pageConfig args to specify right panelsl linked activities tab on TaskGroupDefault
  - Startup/install fixes
  - Sync QDebug 1.2.1 and Qshot 3.11
  - fix/combo-createproject


##3.11.2
* QAdmin: New admin area in gui, with projects, user, QClock stuff and various Qore pages
* Improved TaskWork page for linje
* New and better Date filter box
* Lots of Mac fixes
* QGrid: Auto create columns based on db schema


* QClock
  - Create Activities
  - Show flex hours
  - Retire TaskWorks
  - Group by exact date
  - Change TaskGroup on TaskWorks in gui
  - Switch between db and various QAPi versions from secret menu
  - Show warning when editing hours and user not logged in
  - Show TaskWork selection summary in toolbar6
  - TaskGroup & TaskGroupDefault pages

* QClock db & api
  - Cleanup TaskWork mega query; added TaskWork grid columns; use mega query on TaskWork page; renamed query functions
  - Moved QClock SQL queries
  - TaskGroup SQL: Added debug columns, label & category validators
  - Create TaskGroups
  - Validate project data
  - Fix setting taskwork on TidsBiffen records
  - Bugfix adding TaskGroup on taskWorks when copying
  - Set TaskGroup correctly on TaskWorks
  - Do include taskworks with retired tasks
  - Query thread: Support multiple endpoints (used for both flex hours and tidsbiff sync)

* QClock Fixes
  - Deleted old QOre pages & models - Qa_hours, Qa_activities, Work and other Qore crap
  - Remove qshot._RUNNING_QCLOCK; show QClock as child of QShot window
  - TaskWork page pretty colors, Activity menu
  - Run tidsbanken trigger in QThread
  - Deleted injecting asset data into TaskWork._metadata
  - Doing Create Activity panel
  - TaskWork page: Set Activity menu; filter by missing activity
  - toolbar buttons, show database_settings path in QShot env info

* QGrid
  - Html headers, color highlight
  - Fixed private columns; made all silly Version mov columns private; fixed some duplicate columns issues
  - SimpleCellValueMenu: take callable as `values` argument
* Maintenance scripts
  - Cleanup sequence_thumbnails.py
  - Cleanup thumbnail maintenance
  - Task Maintenance: Fix and cleanup task_set_thumbnail_shot()
  - Task Maintenance: Trying to deal with none-qshot tasks when detecting duplicate tasks.
    This gonna need a major refactor and cleanup
* Scan Versions
  - Cleaning & docs
  - Scan versions: Combined get_dates and get_size arguments into get_stats - and actually respect it
* API
  - Allow returning default from ProjectCache.get()
  - Avoid prolems with calling __len__ while Wing is active
  - Central config for what user columns to fetch; leave out `fm`
  - Fixed add custom columns
* SQL
  - Cleanup replace_sessions(); added extra `disaster_recovery()` and `recycle_session()` helpers functions
  - Schema: Add `other_side` to relationship data
  - Support multiple locations for database_settings.py
  - When `code` is changed on `Project`, `Sequence` or `Shot` records, update corresponding
    `projectname`, `seqname` or `shotname` attrs on linked records.
  - Silly json column hackfix
  - Db credentials fixes
* Gui
  - Clean setPage(), start splitting up to multiple methods
  - Deleted old Project form
  - Page switching
  - Page switching; auto set project from selection
  - Shot SideBar save/apply prefs fixes
  - Show LogMenu hotkey, logging fixes
  - xtree Project box
* Fixes
  - Rv: Fixed bug where it would suddenly play movs instead of imseq
  - Cleanup disk and database checking during gui launch; hide splashscreen properly
  - Git `deletelocal` command
  - Don't die if qtemplates/pyaml can't be imported
  - Fixed ProjectPaths tests
  - Start implementing new DefaultPageConfig class; added pageConfig args to specify right panelsl linked activities tab on TaskGroupDefault
  - Startup/install fixes
  - Sync QDebug 1.2.1 and Qshot 3.11
  - fix/combo-createproject


##3.10.1n-3.10.1w
* Seq Bid Days fixes, cleaning
* Json bugfixes, error catching
* 3.10.1v - Thumbnail/json Fixes & maintenance
* Search for/play crowdsim
* 3.10.1t - Disable some stupid mov playback magic
* SQL: Add m2o relationship TaskWork > TidsBiffen
* QCLock: Log all trigger-tidsbanken-sync requests to RollBar

##3.10.1m
* Trying to fix stupid Note replies widget
* Fixed Note attach image
* Don't include Department, Role, Client, Software with project'able tables
* Raise HanledERror where appropiate
* Fixed save notes bug
* Fixed warning when trying to copy ended task
* QClock color fix
* Disable rollbar on mac
* Disable retiring Tasks and TaskWorks
* fix setting user_id on TidsBiffen records
*
*April 2023*
# 3.10

Too much stuff to list all changes
* QClock 3.0
* Qore almost deprecated
* Mac support
* Use database connection on Windows, REST only on Mac

* validate_install() helper functions that just checks if the most important packages required by Qshot are available
* Started implementing executing SQLa queries as parametric SQL queries
* Task Page: Fixed LinkedTasksTab, TaskWorkTab
* Fixed taskwork display on shot tasks in shotlist
* Cleanup QT imports; start testing QT 6
* Simplify LoggedInUser
* LoginWidget/UserMenu: Added OmniBar for filtering users, methods for selecting previous and next user
* Improve CellValueMenu; added SimpleCellValueMenu
* Project columns cleanup; added menus
* Set entity count on projects
* QGrid: Grouping int values; added data_setters.py
* PySide2 high DPI
* QT colors fixes
* Enable Qload tab on Asset page; fix loading
* Clean mov submitting
* QGrid: Preserve data type in rows (Qclock hours)
* Removed Qpath mixin classes - all one giant class now
* Ran py3 conversion scripts on QScripts
* Qt BlockAppSignals: Only print warnings when app already blocked
* OmniPlan
  - bizarre py3 error (__class__),
  - users on asset tasks
  - add date and subfolder to output
* Include worked on Seq hours in OmniPlan export
* Bugfix on Project custom columns


3.9.1
* Task Page:
   Fixed LinkedTasksTab, TaskWorkTab
   Don't show approved tasks when "Work Statuses Only" is checked
* Api REST custom columns hack
* Revert "LoggedInUser fixes" - This reverts commit 446a4bd40444d55c257a1cb93f170e86b67fa673.
* QClock: Hide UserCombo & debug panels by default
* Notes: Renamed files, some cleaning
* QT logging
* Cleanup QT imports; start testing QT 6
Survive json decode errors
Start implementing SQL parametric queries
Test REST query speed - slower in Py27. Don't care



3.9.0
------------------
*February-March 2023*

* Maya
  - Qshot 3.9.0 is the new default Qshot version in Maya. Deprecating qshot-maya package
* Python 3
  - Most of Qshot works with Python 3. Works with PySide 2 except for some evil bugs
* Asset paths
  - Replace asset paths with Qtemplates
  - Moved lots of create files functionality to `qshot.filesys`
  - New path system on Sabeltann
  - Start supporting variants on assets
* QLoad 4
  - Works with Qtemplates - both 2020 and 2023 templates
  - Variants support
  - Improved SideBar with Task step filters
  - Gui improvements
* Started work on QProject
  - Added a lot of tables that are synced with Qore - Role, Position, etc
  - Started integrating with ReTool
* Api
  - Rest: Create projects and users, works with QApi
  - Improve and streamline code for creating entities
  - Fixed bugs with new records that have no session yet when resolving; avoids DetachedInstanceError
  - Fixed passing columns to api find/query
  - Improved SqLite support, database config; manage.py
* QProject
    Added lots'a tables (services, client, software) and a lot of syncing
    Started implementing ReTool support
* Qt
  - ProjexUi cleaning; improve XListWidget
  - qshot.style: Mega stylesheet cleanup
  - QGrid: Removed most evil debug code
  - QGrid: Tried to fix problem with first grouping column disappearing in Qt 5, but failed miserably
* Fixes
  - Deprecated enormous amout of old poop
  - QDebug: Mega cleanup; replace old debug functionality with QDebug.
  - Folder navigator panel in Gallery page
  - Thumbnail json fix


Latest fixes:

  * SQL: Add param support to execute_query()
  * SQL: Separate function to create engine
  * API: Improve setting Task.link_type
  * SQL: Change some column lengths, and turn some very long varchar columns into text.
  * Qproject: Fixes, sync, added TaskWork table & page
  * Use qtemplates-master
  * Fixes from cleanup & relations branches
  * api rest create/update works with ReTool
  * Simplified DatabaseConfig, testdb
  * requirements.py caps SQLAlchemy version dependency at 1.4, Dockerfile fixes, Docker build debug output
  * API: Quick'n dirty rest updatecreating projects & users
  * QLoad: Fixed using publish filepath, not dev, when reffing pub
  * QLoad: Disabled funky grouping
  * QProject:
  * QProject: Renamed Role/Position tables; mega update schema and sync
  * Repaired asset drag'n drop to work with new path system
  * 3.9.0-beta9b - Skattefun shitty fun (tm)
  * Restored qshot.programs.maya.read_ascii
-------------------------------------------------------------------------------

QLOAD
  * Filter missing files, publsihed only
  * Remove dependency on old Qshot app
  * FileList pretty colors
  * Show varants/variations in filelist
  * Create variant/variation
  * Separate loading for 2020 and 2023 template projects
  * QLoad: Renamed action methods/constants
  * QLoad fixes
  * QLoad: Removing dependency on old Qshot app
  * QLoad: Pass variation, not context, to commands
  * QLoad context refactor
  * QLoad: refactoring loading - move load functionality to App/Api
  * QLoad: Mega refactor sidebar, add tasks/step box
  * Synced qload_old with current qload; uses QTemplates for 2020 paths
  * Split qload and qload_old
  * Qshot @ home fixes (sqlite etc)
  * Deprecated nuke sm stuff

-------------------------------------------------------------------------------

PATHS/QTEMPLATES
 * Deprecating some old resolve functions
 * Deleted qshot/programs/maya - moved `programs/maya/scene` to `programs/maya_scene.py`
 * Deprecated path columns on Asset page
 * Rearranging the furniture - added filesys folder and moved lots'a stuff there
 * Takin' out the trash
 * Replace calls to deprecated functions
 * Takin' out the trash - Deleted old QLoad functions for creating Maya files - qload.integrator.create_maya_scene(), create_files.create_mayafile(), create_files._get_maya_assetfile_paths()
 * Cleanup open dir commands
 * Completely replace tasks > create files/folders commands with new version that uses qtemplates
 * Trying to refactor asset path getting to work with both old and new systems
 * Merge most create assetfiles functions
 * Move default assetfiles getter
 * Refactor creating asset files from task menu
 * Rerouting calls to old assetpath functions (path_from_entity, default_assetfiles, default_assetdirs)
 * Rerouting calls to old assetpath functions (path_from_entity, default_assetfiles, default_assetdirs)
 * START PATHS REFACTOR - deprecating a lot of old ProjectPaths
 * Merge all extra QPath classes back into one class

-------------------------------------------------------------------------------

API
  * SQL: Removed Slate -> ShotGroup relation
  * API: Avoid tablename error on aliased tables
  * API: Fixed bugs with new records that have no session yet when resolving; avoids DetachedInstanceError
  * API: add_to_session arg when creating SqlAclhemy records
  * API ProjectCache: Refetch project if not found in cache, in case it's brand new
  * SQL: Removed Slate -> ShotGroup relation
  * API: Avoid tablename error on aliased tables
  * API: Fixed bugs with new records that have no session yet when resolving; avoids DetachedInstanceError
  * API: add_to_session arg when creating SqlAclhemy records
  * SQL: Improve auto setting created_at, 'created_by_str', retired
  * api: Added better repr, repr_object (moved from list base class)
  * api: better EngtityList repr, repr_object()
  * api: Added reader methods: Asset get_shotinfo(), Task get_work()
  * Funky new csv exporter. This provides data in the same format as when exporting CSV from gui, and is compatible with Kenneth's Google Sheets setup
  * SQL Department table; association proxy
  * Extract Project & User to separate package; working on Department and Roles
  * Added api.create, api.rest.create
  * Added qshot.api.rest
  * Fixed passing columns to api find/query
  * config.naming cleanup; moved get_versionname_from_path() to Version model
  * ProjectCache: Refetch project if not found in cache, in case it's brand new
  * Clean config.naming; moved get_versionname_from_path() to Version model
  * qt.window / qt.window2 cleanup
  * Simplify SqlAlchemy imports
  * Alias ProjectPaths.get() > _ppget()
  * Houdini fixes
  * Maya fixes; improve sys.path hacks

-------------------------------------------------------------------------------

**Qt Style:**
  * Optionally pass widget to applyStyle() - uses QApplication otherwise
  * get_status_color() optionally return QColor
  * QShot header stylesheet fixes
  * QClock header cleanup

  **QGrid:**
    * Optimize model.index() and a few other methods by reducing number of calls to item.childItems(). Added insane amount of ugly debug & timing code
    * QGrid cleaning
    * QHGrid3: Deleted most crashiness testing (old item deletion bug)
    * QGrid 3: Removed a lot of old model debug code that was used to deal with PySIde crashing
    * QGrid cleaning
    * QGrid: Fixed evil problem with first grouping column disappearing in Qt 5 (more or less, anyway)
  * Qgrid group sorting (Deadline batch) WORKS (py3 branch)

  * QClock ActivityPanel: Don't clear TaskList after creating TaskWorks
  * Create multiple TaskWorks at te same time - Multi-select tasks in ActivityPanel and pass list of tasks up to main QCLock app, loop through tasks and create those we need
  * QClock ActivityPanel: Improve DebugPanel
  * QClock ActivityPanel: Apply text filters on next load

-------------------------------------------------------------------------------

Fixes
  * SqLite fixes
  * Cleanup database config
  * Py3 bugfix + clean saving feed entry when syncing activities
  * qtcolors cleanup
  * QProject: Mega Qore>Qshot sync system - BaseRole, Role, Department
  * Added Department & BaseRole pages, moved Role page to QProject
  * Separate QProject header bar, with separate custom pages menu
  * Improved Qore sync projects
  * Import page modules from qproject folder
  * 3.7.7-beta1
  * Hide new project form from most users
  * Resolve path - pass list of paths
  * PyQt5 fixes
  * Mega qt.window refactor
  * timecode py3 division
  * Update ui files
  * Qt ui builder: Use only main one; fix py3 unicode, thumbnail path in ui files
  * START QPROJECT: Sync Qore Positions > Qshot Roles. Mega refactor Role table. Added Department and base Role tables. Sync script
  * sql roles/departments - deleted work stuff, renamed things
  * sql roles/departments - moved stuff where they belong
  * move boogers
  * ProjectUserRole, Department association proxy (mega dev)
  * Delete TagEditor3
  * SqlAlchemy 1.4 fixes
  * Repaired Qt ColorScheme editor
  * Sync qdebug
  * SqlAlchemy 1.4 fix - query.fetch_all().keys() has been deprecated
  * Extracting taskwork reading to separate function
  * Move taskwork reader functions to separate module
  * QGrid sorting - qgrid3 only on dev branch for now
  * RollBar - Removed support for Django, Werkzeig, Tornado etc
  * QDebug - updated refresh.py for Python 3; some cleaning
  * qdebug.widgets - Don't add widgets to Qshot's version of QDebug
  * Make qshot.database_config a function and delay importing SqlAlchemy, pymysql etc. This makes it possible to import qshot without loading all the database stuff, which is slightly faster and a bit cleaner
  * Added env vars 'QSHOT_MYSQL_URL', 'QSHOT_TEST_DB' to override database
  * Cleaning apps/export_data

-------------------------------------------------------------------------------

qdebug fixes
  * qdebug: Moved assert_raises(), run_test() to qdebug/helpers.py
  * Deleted lib/debug.py; deprecated functions that have been moved to QDebug
  * Deleted lib/debug.py, app/core DebugHelpers
  * Deprecating qshot.lib.debug - replace with qdebug
  * qdebug.widgets: Move and replace calls to build_logwindow_button(), build_debugbar() etc;
  * qdebug: Replace calls to lib/debug.py and core/support.py with qdebug
  * qdebug: Move most lib/debug.py and core/support.py into qdebug - old methods commented out and will soon be deleted - lib/debug.py:     wing, typecheck, swallow_stdout, show_stacktrace, list_callable  build_debug_button, build_debugbar core/support.py:    refresh, catch_errors, RAISE_HELL    report_message, report_exception Replace deprecation_warning with RAISE_HELL() Replace swallow with catch_error
  * qdebug: Some qshot specific hacks for Qshot version of QDebug - use Qshot project in Rollbar; also clear page module cache when refreshing code
  * qdebug: Cleanup calls to wing() and refresh() - deduplicate code
  * qdebug: Cleanup showTracebackDialog()
  * Merge QDebug branch to 3.7
  * Removing self.app from context menus


3.8.2
------------------
*December 2022*

* QClock:
  - Added subscribe/props functionality to app; replace most contextChanged
    with propsChanged on widgets
  - Recent Tasks/My Tasks dialogs in main gui
  - Cache FM user & project
  - Added app._running_gui - separate gui functionality as much as possible

* Show new alphabetized usermenu in task context menu
* Refacforing messageBox doialogs:
  - All messageBoxes are built by a single factory function.
  - Cleanup app.show_message(), show_warning() etc



3.8.1
----------------------
*November 2022*

* Send mails with QApi
* Works on Linux
* Deleted a lot of old stuff
* Refactor XTreeWidget
* Note panel and rejected task popup on Deadline page

### Deadline page
* Notes panel
* DeadJob page 'Go to shot' command
* Show Create Task Note dialog on DeadJob page; save notes on DeadJobs
* Cleanup saving tasks a bit.

### XTreeWidget
* Save/restore selction when clearing and loading tree
* Get/restore collapse state
* Moved a lot of methods to separate mixin classes, to make the main class a bit easier to navigate
* Emit items and data on selection change; making a nice demo

### QClock
* ActivityPanel:
  - Save/restore settingsQClock Activity panel -
  - api gets icon and grouping data etc
  - preserve selection, using what was actively selected by user, not just last displayed
  - Filter out ended activities
  - Recent Task/User tasks dialogs
* Refactoring the previous stupid `App.add_weekview_activity()` so it doesnt just
  add activities at beginning of week,
  which is useless for weeks where the month changes in the middle of the week

### Api
* `ProjectCache.get()`: Don'resolve project by path - that's overkill
* Guess project icons
* LoggedInUser - try to avoid disastrous SqlAlchemy meltdowns
* Fixes for setting code when creating new records; default code on CustomColumn records

### Fixes
* `scan_versions` works with AssetSim
* ProjectMenu: Use 'SubMenu' custom column for controlling how menu contents is organised
* Task Menu: Deleted old date widget
* Cleaning qshot.DEV/qshot.DEBUGMODE use; debug fixes


3.8.0
----------------------
*October 2022*
* Funky new Render page
  So much Deadline stuff, woohoo
* Rv
  - New mov playback option
  - Fixed shotlist Play Sequence command
  - Split Rv playlist into `qshot_playlist.py` (will be completely refactored)
    and `qshot_playlist_2021.py` (older playback system, for projects older than Momme/Super)
  - Simplify args to `get_playlist_from_shotlist()`
* Custom Columns
  - User ProjectCache2
  - Added `all_entities` argument to fetch cust cols more efficiently, for example on projects
* ProjectCache2
  - New cleaned up version of ProjectCache with several improvements:
    - Fetches ALL project data AND custom columns
    - No funky helper methods
    - Cleaner ProjectMenu code that uses ProjectCache2, getting rid of ProjectMenuButton2
* Date filters
  - Mega refactor Date filterboxes, some redesign
  - Version Date FilterBox: Removed Oldest/Newest/Either radioButtons. Keeping shoot start/end on Slate datebox
  - Version sidebar reset prefs for boxOrder, collapse - showing dates first
* Misc
  - All versions page - fixed loading, switch to other project, added projects filter box
  - Project: Added brand, campaign, qshot columns
  - Disable QProject on 3.7.8; load Project table from sql/user_projects/project.py
  - Fixed loading deprecated Render page
  - Fixed copying Asset thumbnails
  - Submenus in login UserListMenu
  - Cleanup Create Asset; dragn'drop; drag assets from Qshot into Create Asset window;
    Hide path widgets in Create Asset dialog, hide asset columns
  - Submit Cache: Moved gui to separate module. Moved submit_cache to apps,
  - Qt window/dialog moveToMouse()
  - Deprecated most of old Qube render page
  - Hotkeys for toggling Qshot window header, sidebar, panels


3.7.7
----------------------
*September 2022*
* Refactored EntityForm
* Adding new Project Form - fully functional (except Create Project), but hidden from users
* User Roles (basic functionality only in this release)
* Fixes:
  - Make Page._on_sidebar_filters_changed() take filters as argument
  - Overview page - new project form, ui tweaking, general fixes
  - Quick prototype of page showing versions from ALL projects
  - Qt: setStrictObjectName()
  - Project configs (column values & icons for statuses, techiques, project type etc)
  - Updated Skattefunn for 2022

3.7.6
----------------------
*August 2022*
* Mega clean scan_versions; split into multiple modules
* Totally new projectpaths.resolve
* QClock
  - Script to check for duplicate rows in Qore
  - QClock: Try to avoid duplicate hour rows
  - QClock: Set activity_number
  - Pass whole dict/entity - not just id; Renamed some methods; logging



3.7.5
----------------------
*August 2022*
* Gui splitter/subtabs
  - Collapse & expand tabs.
  - Save/restore splitter size
  - Deprecated SplitTabWidget - using stateful TabWidget instead for subtabs
  - Restore PageSet tab selection. Not really working, so testing only
* Submit cache when anim status is set to final
* Toggle sidebar/header/subtabs with hotkeys
* QClock:
  - Use Projex boxes in TaskWork page; hide zero option
  - TaskWork day entry bugfix - set id correctly
  - Set Qore hours value to None if it is zero
  - Zero all values in row, delete TaskWork row


3.7.4
----------------------
*August 2022*
* QClock: Step week buttons
* Fix clearing subtabs, so that subtabs are loaded when user reselects the same row in parent grid
* Improve and bugfix loading child grid in Shot Details
* TagEditor crash - disable TagEditor4 (crashes with Shot Details asset boxes). Added lots of debug printing



3.7.3
----------------------
*June 2022*
* QGrid updateRows:
  - Merged/deleted old trash and ONLY use `Controller.updateRows()`/`_gridUpdateRows()`.
  - Renamed `GridInject` > `GridUpdater`.
  - Moved `scrollToById()` to `ViewManager`.
  - Deleted `insertGridRows()`
  - constants + some general cleaning
  - Merged `_updateRowsOnController` (only used for updating thumbnails) with Controller.updateRows()
* QClock beta 15
  - ActivityPanel: Added recent/user task combos to Activity panel
  - Improve form save & reload
  - Moved evil save/sync code to separate class
  - Reload whole shebang when user edits a placeholder
  - Callback Hell - completely refactoring save & sync
  - Refresh context directly after save, rather than reloading all data
* py3
  - basestring, long, etc
  - imports
  - qshot.sql works, SqlAlchemy 1.4 compatibility
  - sql: Moved configs from sql/__init__.py to config.py
  - six.reraise()

* Export tasks hack for Kenneth - set remaining to 0 when task is done
* Bugfix scan_versions Version._filetypes

3.7.2 - QClock beta 13
----------------------
*June 2022*

* ProjectMenu: Put commercials in submenu
* Removed Submit QCache beta (was using qsubmit)
* QGRid selectRows - added option to NOT scroll to selected rows
* Qshot 3.7.2-beta6 - Shot Details: replace SetExt with SetDress; added Elements
* Syncing alpha & 3.7 sql maintenance - extracted cleanup_task_users()
* Choose return_type when creating entities. Sequence only for now
* MayaMov export
* Deprecated page fixes; deprecated qa_hours, qa_activities and gitlog pages
* Resolve unc paths pointing to storage.qvisten.no
* qdebug.widgets: build_tooltip_button(), build_exception_button() - added to debugBar
* Scan version - multiple steps bugfix
* Improved FunkyFloatEdit; inherits from QDoubleSpinBox
* Notes: Cleaning; fixed demo and deleted older demos; deprecated very old functions from note_scratch.py - set_step(), form_isCreating(), form_isEditing()
* api resolve: Refetch SqlAlchemy records when passed instance is unbound from session


3.7.1
----------------------
*May 2022*

* Cleanup qtwidgets2
* Cleanup saving and restoring sidebar settings & defaults
* Mov convert/playback fixes
* Submit mov fixes
* QClock old: Don't compare activities query result to old FileMaker query
* Convert Maya movs to image sequence, last mov playback hacks
* Submit version mov fixes - Deadline batchname; delete Deadline job when done
* QPath py3
* SQL: Renaming Activity table
* Renamed PageGrid._dataSavedSignal > `_dataSavedSignalFromPageGrid`
* Repairing GridCombo
* Takin' out the trash - Deprecated csv_widget.py, swagger demo, entity_lists.py
  (standalone Qload sidebar), old linkButton/menu and bookmarkMenu. usdView test
* ShotForm cleaning
* Fix ProjexUi imports
* QGrid imports
* Mov convert/playback fixes, Submit mov fixes


#3.7.0

----------------------

*May 2022*

* Repaired and improved CustomColumns
* Notes: Show shot notes on versions/playitems
* Elements: Added entity type, page and sql table

**Gui:**
* Fixed editDataTable
* Dayu widgets; Qt fixes
* Deprecated old Qube render page
* Refactor shot counting on asset page, show seqs in tooltip
* Deprecated old ShotDetails/ShotForm from the Grini stop motion movies
* Specify project or page (or use PROJECTNAME env var) when launching QShot window
* Qt.py compatibility hack; fixed Dayu Widgets
* Tweak Work columns visibility

**Fixes:**
* Hacky fixes to find vfx & anim2d imgseqs on Helt Super
* Added beta option for submitting cache with QSubmit
* Moved and cleaned submit_cache.py; added stichGroom, stichAssetsim flags
* Added ColumnSchema.list_values; fixed editing in dialog and display in grid
* Deleted 3.6 task reader code
* QClock: Fixed calculation erroro on tasks with days_adjust
* py3: Remove qsix, dicts
* Don't set QshotLogger as default class; use qshot.loggers exclusively almost everywhere
* Deleted SmUnitSetup
* Removed redundant/duplicate configs
* Connect app bugfixes; added connect_app(), get_app()
* Disabled release notes popup. Need to figure out a better way
* Scan Folders/Deadline fixes:
  - Synced code for setting task status when scanning versions to same as in QCache 1.8.6
  - Only store metadata for the last render submit on versions. Metadata gets too big otherwise
  - Restored old scan_folders_command_4.main() - needed for compatibility with older system
* Sync QDebug 1.1.2 with Qshot 3.7.0-beta1
* Repaired export_tasks.py -all
* Fix Gallery page reload error
* Added `_debug_info()` to Attachment button
* Fixed `_get_taskworks()` ailing when no tasks passed
* Fixed annoying qdebug.print_error() error
* Final attempt at cleaning up and refactoring resolve_path before we begin
  extracting it to a standalone package
* From Maya branch (3.5_alpha29f) - Switch QLoad to using qscript/apps/maya/qload_command.py
  for reference, import, open operations

* readers cleaning
  - Moved/renamed find_shots() > get_shots(), _get_play_cut_items()
  - Moved version and task functions

**Api**
* query order_by
* Some hacky bugfixes - api is returning record or entity when creating tasks,
* so we need to reread the task in order to inject bunch of extra columns
* DatabaseConfig fixes (alpha f7f4b83fda7fbe4e6ad4a1f4a4e33f2deaddd82b)
* DatabaseConfig sqlite bugfixes
* Cleanup db configs a bit, start reactor - added api.config2
* Cleanup sql.DatabaseConfig, renamed attrs
* Don't set note step to 'None'
* Don't retire notes when retiring tasks.


**QGrid**
  - Disable grouping when populating boxView
  - api.gallery: Error handling and some cleaning
  - QGRid: Moved all filmstrip functions back into class; fixed FilmStrip label widget
  - QGrid: Disable thumbnail refresh thread, print/count calls on TreeItem

**Thumbnails (dev):**
  Hackfix for converting files with ï¿½ï¿½ï¿½ in path. Fixed some api.gallery ï¿½ï¿½ï¿½ issues
  Added callback from convert function
  Avoid using movs for version thumbnails

**Movs:**
  - Execute Rvio & Qshot jobs locally
  - Submit editorial movs directly from gui to Deadline
  - mov paths: Use path_base if path_movie missing

**Startup**
  - qdebug sys.path and import fixes; synced with standalone qdebug package
  - Delay importing SqlAlcemy until api is actually used, to speed up initial Qshot import
  - qshot_command cleaning
  - Allow unkown args to qshot on commandline; set project when gui starts
  - Moved icons and splashscreens to resources folder
  - Clean qshot/__init__.py a little; removed some debug configs (alpha 43d099284098003921803079daedd2e5b862ed28)
  - Simplified global_argparse()
  - LoggedInUser: Get user again immediately after clearing
  - Add some Maya data to RollBar error reports
  - LoggedInUser cleaning and tests
  - Moved get_page_module(); cleaning imports

* QLoad: Avoid duplicate namespaces; don't use QTemplates
  - Random 3.7 Maya fixes, QLoad/QSnap fixes
  - QLoad & QSnap cleaning. Start extracting snapshot to new package
  - Fixed qshot/qstart snapshot & snapshot_log command

**QClock:**
  * Use day selected in gui when doing 'Copy from Previous'
  * Moved header to separate class
  * Filter recent tasks/user tasks by activity active/exists
  * Moving reader functions to separate Qore & Qshot modules in Qclock, rather
  * than having it spread out all over the place
  * Include Activity.task_ended. Show ended activities as disabled in Qore Activities
  * list and refuse to save.
  * Show Qshot actvities in mega activity list
  * Bugfix on fetching tasks from submit_to_core() - use correct user id when no entries passed to function

**Qpath:**
  * Fix more issues with imseq_fast.py always expecting ScanDir objects (see also c00e2cf6782b78454e168cc6fd99f06603656a93)
  * Use unicode when comparing paths
  * Fix *some* issues with imseq_fast.py always expecting ScanDir objects (from qpath standalone, 2020-02-14, 3e253d61928f7869ab1c3302cd8d6cf3c6282f2c)
  * Combined qpath1 and qpath2, synced with standalone package

#------------------------------------------------------------------------------

3.6.5
----------------------
*April 2022*

Total refactor of Scan Versions:
* Fixed multiple problems with identifying jpg and exr correctly
* Set versions and task status when scan_versions is called from QCache/Deadline
* Separate thumbnail job, when called from Deadline
* Scan specific renderdirs only
* Saving metadata fixes
* Versions metadata - added render info html; split version_cell.py and version_metadata.py
* Rv: Fix playing EXR versions
* Use new scan_versions in gui; deprecated old scanner (but keeping it for scanning
  stop motion takes as that has not been tested with the new scanner yet)

* Synced QDebug 1.1.3 with Qshot's version (3.6.5)
* Enable hidden QClock pages for a few users
* QClock: Show better error message when user does not exist in Qore
* Bugfixes; improve refreshing thumbnails
* Deleted old Qube mov exporter


3.6.4
----------------------
*February 2022*
* Note email mega update. Send reply mails; attach thumbnails and image fixes; refactor and cleaning
* Launch asset usd files in UsdView
* Cleanup and improve api.create_user(); added more fields to Create User dialog; added create user script
* Skattefunn
  - Mega Skattefunn page for logging hours
  - Qore/Tripletex import fix and cleanup. Dealing with confusing Qore columns -  Activity/Hours name and label
  - Added GitLog tab/page
* QClock:
  - Fixed adding 'Recent' and 'My Tasks'
  - Make 'Copy previous day' work on any old day
  - Task Reader: Inject extra `worked/remaining` columns on tasks with Tripletex hours only, as TaskSummary delegate expects them (3.6.4-beta4)
  - FileMaker: Adding new spaghetti to help us untangle all the old spaghetti
  - Cleaning filemaker.normalize_hours() - make filling extra days optional
* Gui
  - Disable 'Add Custom Column' option
  - Show Qshot gui in Nuke panel
  - SideBar box refactor: New Box widget based on Projex XTreeWidget; general cleaning
  - Fixed connecting TaskStatus row selection to updating asset/shot page task filters
* Qgrid
  - Don't activate singleCLick edit or set checkBox value unless clicking with left mouse button
  - Increase text right margins
  - Cleaning up system for definining class and module overrides for Qgrid and pages
  - Improve CellValueMenu; start removing app argument to context menus
  - Connect grid._dataSavedSignal to Page.gridSaved
  - Module load bugfixes - deprecate `modules` (actually, classes) argument to get_page_module()

3.6.3
----------------------
*January 2022*
* 3.6.3f - Show shot notes on versions/playitems
* 3.6.3d
  - Fixed loading versions on notes
  - Restored some deprecated methods on Version model, to avoid backwards compatibility
    issues with other packages that still use them
* 3.6.3b
  - Don't retire notes when retiring tasks
  - Repaired export_tasks.py -all
  - Fix Gallery page reload error
  - Added _debug_info() to Attachment button
  - Tweak Work columns visibility
  - Fixed _get_taskworks() ailing when no tasks passed
  - Fixed annoying qdebug.print_error() error
  - Don't set note step to 'None'

* Fixed LinkedVersionButton
* Cleaning seq stuf - thumbnails, columns
* Sequnce.seconds bugfixes
* Drag Drop assets to Maya
* Get serializable assetpaths
* entity_hash() - specify extra columns
* PlayList: Cleanup sidebar & toolbar - move some buttons to sidebar - 'Add Shots' button
* PlayList: Show version activities
* Add command signals from box/sidebar
* Cleanup opendir command - improve getting version path; moved open_takefolder(), open_slatefolder()
* Version path mov fixes - check if mov is set on path_base, fallback to editorial movs; movie_path() defaults to dnxhd and gets seqname from shotname
* PlayList notes; Fixed LinkedVersion button on shot page etc

* Submit mov fixes - stuff works
* Versions: Run mediainfo on new versions (scan_folders)
* Versions: Run mediainfo on all versions (maintenance script)
* Versions: Takin' out the trash
* Version.path() methods cleanup; deleted old pathXX()
* Versions: Store width/height, media metadata; added ImageInfo class
* 3.6.2c - HeltSuper anim2d step
* Movs: Lot more fixes
* Movs: Fixes to individual editorial mov exports, executing locally
* Movs: Individual editorial mov exports
* Movs: Submit editorial movs directly from gui to Deadline
* qshot_command cleaning, added submit_versions command
* Movs: Execute Rvio & Qshot jobs locally

3.6.2
----------------------
*January 3, 2022*
  * Fixed setting step on new notes
  * Submit cache: Grab versions and default from studio
  * Qore: Improved script for syncing Qore user to Qshot. Added interactive mode
  * QClock: Get activities for given asset type (char, prop, set),
    but ALSO any asset activities that DO NOT have asset_type specified.
    Usually, QClock will try to find an activity with matching asset type to write
    to, and fall back to prop for unknown asset types (vehicle, setdress, etc).
    However, we may have a single activity with no asset type specified for some steps - for example design
  * Fixed Shot Page 'Add Assets' command
  *  QDebug: Moved/renamed print_error()   Fixed setting step on new notes

3.6.1
----------------------
*December 2022*
* Gather RollBar debug info for delegate fails
* Added Qlaunch button to header
* Removed Qtray - it is now a completely separate package
* Updated purge_frames script for Kardemomme
* QLoad: Merged changes from api/3.7 branch
* Extracted snapshot to new QSnap package
* Nuke/PySide fixes
* QDebug: Sync qshot.lib.qdebug and standalone qdebug package
* Page debug menu


3.6.0
----------------------
*November 2021*

* Added ShotEditor
* Note fixes
  - Attach any kind of file to notes (for example movs, Rv sessions, Maya files)
  - Bugfixes on writing notes on sequences. Sequebnce otes are visible on all shots
  - Fixed playing version attachments (was missing playback settings)
  - Show warning when pasting image on unsaved notes
  - splitter orientation
  - Fixed status menu in NotePanel grid
  - Move step button and show step text; hide step combo when creating new tasks
    (auto setting tasks when creating new notes is broken at the moment)
* File Browser, file loading:
  - Explorer launch commands: When double/right clicking Houdini, Maya, Nuke. Usd files,
    they are opened in correct environment through qstart/studio.env
  - Explorer: Deleted old explorer2019; Copied new. clean Explorer widget from Spyder 3.3.6
  - FileBrowser: Double click in to launch with qstart; added browser to Gallery page
  - Launch UsdView/Houdini commands
* QClock
  - toolbar hack: We have different needs in Work Page and QClock gui, so just
    inject additional widgets into toolbar when running QClock
  - Exclude Helt Super 2dfx assets from AssetBar, subclass OmniBar asset loader
  - Exclude omitted seqs from SeqCombo
  - Work tabs on User and Task pages
  - qclock_gui.submit_to_core() from QClockWindow;
  - right click command to sync hours in TaskWorkpage
  - Add asset data to TaskWork entries

* Rv playlist: Avpid error when some shots have deferred versions
* PopupMessage: Don't show outside window boundaries
* Bug: QTreeView.indexAt fails when selecting lower part of a row
* Fixed saving tasks rom Gallery ImageViewer
* Clean fm sync users a little
* Split animatic imseqs into separate shots; export mayamovs to imseq; some animatic playback fixes
* PopupToolTip - Show popup above mouse
* qpath division, clean Path.renamefile()
* Added heltsuper animatic2d step
* qnuke sys.path hack
* Launch files with qstart when double clicking in Explore panel
* Launch AssetSim & Cache commands (houdini/usdview)
* Notes: Show step combo when creating notes
* SeqListBox: Avoid multiple selectionChanged emits when calling selectSequences()
* Playing img seq copy of mayamov versions; export movs to img seq
* Nicer database connections window
* Added 'Unknown Step', to avoid errors when no match found between Qore activity and Qshot step
* Submit cache: Added 1.8.3 and dev, warning if qcache older not found
* Moved AngryBobby to qdebug.widgets.TracebackDialog
* Merge Qgrid 2 / 3 - set qgrid2 as default
* Added Page.runCommand() - fugures out on its own which function in qshot.actions to call
* Mega clean Qshot's QClock/Qore pages - added date filtering and stuff.
* Added animatic2d step


3.4.8
----------------------
*October 2021*
* Added quick'n dirty Seq sidebar

* Movs, Rv
  - Total rewrite of shot loading, fixing handles and audio issues
  - Qshot Review - embedding Rv inside Qshot kind'a works
  - Quick Preview comand - show movs in VLC popupwindow
  - Quick Load - load movs on commandline. Rv sessions don't work well with movs
  - Convert/Load animatic image sequences
  - Avoid error when neither version or shot have audio
  - Set mov fastload to OFF by default (dev)
  - Use dates on versions to check if mov is newer
  - Improved Open Version command, showing movs and imngseqs in File Explorer
  - Fixed VLC movie loading in Info Panel on Kardemomme/Super


* GUI
 - Allow passing extra data that is set as properties on widgets
 - Added Qgrid 3
 - SeqListWidget:
   - Extracted menu classes; added more stuff to contextMenu

* API
  - Added limit argument  to query/find
  - Sequence set_length()

* Fixes
  - Set global default fps to 25
  - Improved Sequence set_length()
  - Updated bid days script from Tripletex to work standalone on Helt Super.
    Deprecated rest of Tripletex shit.
  - Bugfix + filemaker pymysql

* Maintenance
  - Don't generate seq thumbnails unless versions have changed; some cleaning
  - Cleanup and move update_seqs > sequence_summaries.assets_timeofday();
    maintenance.update_sequence_summaries() > sequence_summaries.assets_shotnames_shotlengths()
  - Move & clean sequence_task_status.py; start new maintenance folder

* BugFixes
  - Restored task details columns (updated, updated by) on shot list
 - Fix ShotForm grid not painting assets column after paste/clear (Arnfinn bug)
  - Fixed silly old override on SHotForm columns - some task were hidden (Arnfinn bug)
  - Bugfix + filemaker pymysql


Qshot 3.4.7
----------------------
*October 2021*
* Play in VLC command for animatics
* Fixed VLC movie loading in Info Panel on Kardemomme/Super
* Basic Playlist beta
* QuickPlay beta
* Cleanup version columns - added bunch of mov and imgseq metadata columns
* Fixed Rv Compare Selected
* Ugly Hackfix playing versions when path_base is mov (frame range error)


Qshot 3.4.6
----------------------
*September 2021*

* Play animatic movs in VLC - dirty hack
* Fixed VLC movie loading in Info Panel on Kardemomme/Super
* Added Maya 2022 to QPuters
* Editorial: apply_shot_lengths()
* Submit cache: Combo for selecting QCache version (dev)


Qshot 3.4.5
----------------------
* Fixed a LOT of QGrid crashineess - mainly related to not clearing model properly.
* Based on qgrid3/main branch - since 9a588ee85fe0230f9449b9c77140bad6a133c1f9
* Editorial: apply_shot_lengths()
* Submit cache: Combo for selecting QCache version (dev)
* qgrid3/grouping2:
  - Delete previous model properly when clearing grid. Possibly fixes a lot of crashes
  - Cleanup grouping menu
  - Validate and clean saved grouping prefs
  - Separate flat store and grouped store
  - All grouping refreshes go through Controller.load()


Qshot 3.4.4
----------------------
*September 2021*

* Fixed Nuke open actions (wrong project argument to ProjectPaths)
* Generate simplified commandline string reflecting default args passed to Qshot gui, like -database. Append this to some commands that run scripts in external Python processes.
* Qload fixes and cleaning - repaired loading files on dev branch
* Move reader2 > gui/readers/relations, reader_new > gui/readers/stuff
* Move reader2 > gui/readers/task, reader_new > gui/readers/version
* Tasks
  - Task worked/remain columns
  - Removed Sylvia's hack
  - Updated Export Tasks/OmniDump to work with old and new hours
  - Task hours:
    - Merge values for Qore and Tripletex worked/remain values
    - Added debug columns for seeing both Qore and Tripletex values
  - Refactored Momme task step/status config. Add same render statuses to most steps after anim
  - Prefs: Force restoring task columns visibility to default
* Gui
  - PySide fix: Stupid default args on QAction.triggered
  - Qgrid import fixes
  - Updated all qgrid imports (dev/qgrid2)
  - QGrid relative imports
  - Gui: Gallery crashTest; page.gui._allPageTabs(), page.gui._paneContainer() cleanup; asset page sidebar selectByValue() clearSelection,
  - Export CSV/Excel: Fixed radioButtons to choose whether to export selected rows or all
  - Maya/PySide2 fixes
* Api/DB
  - Batch update chars, sets, time of day on seqs
  - Create db fixes, run with (almost) blank database; create bbb project


Qshot 3.4.3
----------------------
*June 2021*

* 3.4.3e:
  * QGrid fixes
  * Grouping fixes
  * Notes: Pass current_note when refreshing context (fixes wrong note showing after saving reply)
  * Avoid doubleloading subtabs
  * Deprecating App.api
  * Submit cache:
    - Run as subprocess or with os.system
    - Beta checkBox (use qcache-dev)
    - Preserve checkBox state in each gui session

* Added support for Qore activities to QClock
* Auto select first row when loading grids
* Options to load 'anim only' and 'render only' versions in shotlists

**Gui**
  * Select animversions, renderversions in StepMenu and load corresponding versions only
  * Refactoring SettingsMenu, PlaybackSettingsMenu
  * QGrid
    - Auto select first row after loading grid, and emit selectionChanged signal
      so that subtabs are loaded.
    - Changed how rows are selected and updating of ShotDetails, EntityForm etc.
    - Deprecated page.onControllerLoaded() and added finishedLoadingGrid()
    - ColumnConfig: allow config lists with visibility as separate entry as well
    - Delay selecting rows until all data has loaded (assets, versions etc).
    - Deleted some old qqgrid.View methods - `onColumnMoved()`, `printColumnWidths()`.
      `_printSelection()`- renamed `setGroupingOff2()` - removed some args to View classes
    - Cleanup `reloadGridFromPage()`
  * Enable asset tab on shot page for all projects
  * New QMenu base class for showing action tooltips on the side of the menu.
  * Fixed showCellToolTip

**QShot backend stuff**
  * A lot of thumbnail maintenance
  * Catch thumbnail errors and report to Rollbar; Restore folders submenu on Momme; open current versiondir command
  * Fix login error
  * Maintenance is no fun
  * Slate maintenance: Dry run options, disabled some scripts now that shoot is done
  * Retire sequence
  * API: Include `fm` and `code` in cached users query

**QCLock & Filemaker fixes...**
  * `fm.get_hours()` - Fetches all qa_hours rows with stuff merged in
    from employees and activities tables. Add Qshot user records where match found
  * Filemaker printing & logging
  * Always recycle connection before querying hours; reconnect database command
  * Batch sync TaskWorks script
  * `migrate_fm_hours` - Creates qshot Work entries for each row/day in Filemaker's qa_hours table
  * Refactoring `get_hours`, `migrate` hours - start supporting filters
  * Rearranging the furniture - moved/renamed fm sync scripts
  * Renamed qa_hours colums (sheet_day_, etc)
  * Sync fm emails

**QClock Activities**
  * Added Work table & page
  * Total QClock loading hackparty. Reading day entries directly from Filemaker database!
  * Show Work panel in QClock; moved Qshot stuff to separate classes
  * Very hacky way of loading activities without hour values for given day
  * Dirty hack to load live FileMaker data in Work grid, instead of the
    normalized Qshot data. This reroutes reader queries so that they go to
    `filemaker.normalize_hours()` instead of through `api.find()`
  * Work page loading, switch between production and test databases

Qshot 3.4.2
----------------------
*June 2021*
 * QClock
   - Tooltips
   - Added reload and date nav buttons
   - User fixes
   - Logging
 * TaskWork
   - Added combos for recent tasks and user tasks
   - Copy TaskWork entries from previous day
   - Just reload whole page - too much hassle with updating the grid
   - Toolbar: Moved gui stuff to separate class; renamed class
   - API: Added option to pass task rather than seq/asset when
          creating TaskWork entries
   - User is only set externally by QClock - too much hassle to set it on toolbar
 * Cleanup and improve syncing qa_hours and qa_activities table
 * Fix error with frame paths on filmstrips
 * Cleanup LoggedInUser...
   - Removed old deprecated code for setting user
   - Removed signatures
   - Added user data and hash
   - Deprecating username property
  Include shortname in user hash
 * Copy email command
 * get project icon


Qshot 3.4.1
----------------------
*June 2021*
* Start enabling Qore syncing
* QClock 2 FM sync for real
* Inject timelogs on linked tasks
* Update Task worked & remaining: Read timelogs on asset tasks and combine tripletexx and qclock hours - display correct data in task summary - hide tt columns on task page for now - some general cleaning of TaskSummaryDelegate
* submt_cache should work now
* Search for versions also finds new 'step_vs_spline' versions
* Changed submit cache gui to use actual qcache script, not a separate script that calls the real one. Added Groom checkbox
* Force using movie path on playblast versions
* Combined commands to open version folders into one OpenVersionFolderAction
* Save activity & metadata when syncing to fm
* Hide TimeLog and qa_hours/qa_activities from mere mortals
* Show right sidebar/activity panel on TimeLog page; FmSyncHours activities


Qshot 3.4.0
----------------------
*June 2021*

QClock
Filemaker sync
Repaired drag'n drop
Pathetic attempt at repairing MovieDrop

 * SQL Model: Moved default colums to EntityBase, so that tables that only
 * inherit Base can have any schema
 * QGrid: Display floats with comma
 * Gui ClickTest
 * FUCK QT
 * Gui ClickTest
 * Disable auto copying slate values to takes (lens etc)
 * Slate maintenance: Fix missing lens info, etc
 * Qdebug debug hotkey actions
 * Split up args to subtabs; fixed disabling grouping on LinkedTasksTab
 * QGrid: Option to hide view switchWidget
 * Clean UserButton, LoginDialog; renamed signals
 * Refactor Date filters box
   - Removed support for old task filterbox
   - base DateBox can filter on single columm
   - moved some methods up from VersionDateBox
  Import bid on HeltSuper - also creates missing assets and tasks

-------------------------------------------------------------------------------
