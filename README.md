qshot
=====

Now with new and better bugs

3.4

Merge branch 'dev'

* dev:
  dev
  Sync fixes
  Added Qa_hours form
  Retire taskwork/timelog
  Sync fixes
  Sync hours error reporting
  dev
  SQL Model: Moved default colums to EntityBase, so that tables that only inherit Base can have any schema
  QA Hours table & page + syncscript
  Filemaker db - use charset utf8 on connections
  Added qa_hours page type and table
  Qa_hours SQL table for testing
  QClock: Show warning when working too hard
  3.4-beta6
  Fixes from dev branch  - Exclude activities with no Qshot step  - Min/max date on DateEdit in Qclock  - Various KeyEvents don\t work properly in FunkyFloatEdit  - Avoid problems w qa_activities table and SqLite
  Fixed dragging from Qshot
  QGrid: Display floats with comma, to help people remember to write it with comma as well - as '.' won't work with Norwegian keyboard layouts. How can this still be a problem in 2021?
  3.4-beta5
  Gui ClickTest
  FUCK QT
  Gui ClickTest
  3.4-beta4
  QGrid: Use standard DoubleSpinBox for float delegate. Too much magic at this point otherwise
  QGrid: Display floats with comma, to help people remember to write it with comma as well - as '.' won't work with Norwegian keyboard layouts. How can this still be a problem in 2021?
  Of, fuck this
  Revert "QGrid cleaning; fixed multilevel grouping"
  Revert "QGrid: Cleanup updateRows() methods..."
  Undo chnages to QGrid - sorting and updateRows. May cause crashing - 1: Revert "QGrid sorting - fixed passing default sort"
  dev
  Disable auto copying slate values to takes (lens etc)
  Slate maintenance: Fix missing lens info, etc
  3.3.4-beta3
  .
  QClock syncing - activities mostly work
  Added qa_activities sql table & page
  3.3.4-beta2 (dev)
  QCLock: Don't show asset and shot widgets at the same time
  FunkyFloatEdit - a QLineEdit for floats. Unlike QDoubleSpinBox, this can handle decimals with comma, and has keyboard modifiers for setting increment size when using the scrollwheeel. Values written in a hour:minute format are auto converted to floats.
  QClock bugfixes (releasing beta)
  3.3.4-beta1 dev
  dev
  QClock gui syncing
  Sync FM seq hours; write info back to Qshot. QClock user & date widgets; Separate asset & seq widgets; reload when switching project
  QGrid cleaning; fixed multilevel grouping
  logwindow
  Moved FileMaker stuff to a separate class
  Fm hours sync
  Mega FM Sync Party
  Merge from master
  Import bid on HeltSuper - also creates missing assets and tasks
  Sync hours
  qclock
  Sync TaskHours to FM
  Renamed api.task, api.note functions
  Cleanup injecting Qshot gui into QClock gui
  wing
  taskWork/QClock fixes
  Qdebug debug hotkey actions
  merge fixes
  Merge branch 'clean/logging' into alpha/3.4-qclock
  Split up args to subtabs; fixed disabling grouping on LinkedTasksTab
  Fixed hiding toolbar
  Added TaskWork tab to Task page
  .
  QGrid: Cleanup updateRows() methods... * Deleted all versions on Page and GridUpdater/GridInject. * Support adding new rows with _gridUpdateRows() - auto select and scroll to new rows * All calls now go to Controller.updateRows()/_gridUpdateRows() now * Deprecated pageGrid.insertGridRows * Renamed GridInject > GridUpdater
  QGrid: Option to hide view switchWidget
  QGrid sorting - fixed passing default sort
  qclock
  Qclock, TaskWork fixes - addeed TaskActivity table
  TaskWork works
  QClock: Create TaskWork entries - api/gui kind'a works
  QClock API: Create TaskWork entries
  TaskWork add entry widget
  Clean UserButton, LoginDialog; renamed signals
  Added TaskWork table
  QClock - Added TaskWork page
  QCLOCK start - Refactor Date filters box. Removed support for old task filterbox; base DateBox can filter on single columm; moved some methods up from VersionDateBox



  QCLock
  TaskWorks
  
  FunkyFloatEdit - a QLineEdit for floats. Unlike QDoubleSpinBox, this can handle decimals with comma, and has keyboard modifiers for setting increment size when using the scrollwheeel. Values written in a hour:minute format are auto converted to floats.
  QClock bugfixes (releasing beta)
  QGrid cleaning; fixed multilevel grouping
  logwindow
  Import bid on HeltSuper - also creates missing assets and tasks
  Renamed api.task, api.note functions
  Split up args to subtabs; fixed disabling grouping on LinkedTasksTab
  QGrid: Cleanup updateRows() methods... * Deleted all versions on Page and GridUpdater/GridInject. * Support adding new rows with _gridUpdateRows() - auto select and scroll to new rows * All calls now go to Controller.updateRows()/_gridUpdateRows() now * Deprecated pageGrid.insertGridRows * Renamed GridInject > GridUpdater
  QGrid: Option to hide view switchWidget
  QGrid sorting - fixed passing default sort
  Clean UserButton, LoginDialog; renamed signals
  

3.3.6

* TagEditor mega refactor 
* Editorial:
  - Added simple Rvio export mov command/dialog
  - Drag'n drop movies
* Create asset Maya files - refactor & cleaning
* Create seq/shot maya files command Deleted some qpath trash
* Started QClock
* Cleaning & refactor
  - Removed old beta configs
  - Cleanup header.py
  - py3 (main qshot imports), qsix
  - Moved copy of QDebug into Qshot
* Rearranging the furniture; deleted qconfig
* Allow custom shot names
* Fixed OmniBar

3.3.5
* Submit version movies
* Submit Rv session movies
* Suhbmit slate conform
* Sync Users, Computers and Projects with FileMaker
* Improved global argparse system
* Better slatepaths2
* Mov playback fixes
* Moving stuff to QDebug
* Cleanup Qt imports
* Py3 fixes


3.3.4
* EntityForm refactor (User, Candidates, Computer, Slate):
  - Removed all duplicate codes from various form implementations
  - Moved candidate_form to qshot.gui.form.entity_form
  - Deleted form_scratch modules and moved stuff into main form module
  - sync Candidate, User, Machine, Slate forms
  - Candidate form fixes
* Make qshot_projects.py file self update'able
* Deleted QCut
* Deleted sm_schedule (old schedule board & weekly output panels from Grini movies)
* Deleted sm/shotcards
* Fixed Open Slate Folder command on Shot page; added qshot.GRINIMOVIES
* Bugfixes: 
  - Auto set step to 'shoot' on Slate notes
  - Fixed Note popup message
  - Don't try to link Slate notes to tasks
  - Ignore more modules when refreshing code
  - Fixed slate script print error;


3.3.3
* IPython console; moved/cleanup Spyder Shell & ShitGun Console
* Added EntityCombo3 - A QComboBox that supports Qshot entity data. This is a 
  much improved version of `qshot.gui.widgets.EntityCombo` and fixes Beer Bug
  with User combos not restoring saved values in task filter boxes
* Run `sys.exit()` when closing Qshot (or some dialogs may not close properly)
* Added some FileMaker columns to sql
* removed som eold Grini SM stuff
  - shotform.set_widget_value_qtake(), create_take()  
  - Create take commands in Shot and take menus
* Patch PyQode to avoid encoding errors when reading files
  
3.3.2

* New OmniPlan exporter - added support for sequences
* Batch submit movies mostly ready
* Various tweaks to showing versions in gui - for better movie support
* Movie playback fixes
* Testing new HK database
* QTake: Hack to avoid saving empty values
* Some new database columns for better integration with FileMaker

 
3.3.1 
---------------------

**Takes/Slates:**

  * Import Take tool ready for testing
  * Rotate slate command
  * Slate thumbnail hacking and fixing. Rotate thumbnails correctly. 
    Refresh Thumbnail command works on slates (very hacky)
  * Added slatename/slate_status columns + maintenance script 
  * Fixed status filterson Take page
  * Import Take: Sync slate/take values (camera settings, etc)  
  * Hide most of the stuff in Take menu - not used on Kardemomme
  * Bugfix on Dragon XML read when no cameraSettings entry
  
**Slate maintenance:** 
  * Don't auto set "new" on slates. Angel just finds it annoying
  * Only magically update the take camera values if no value has been set on it
  * Restored setting assets on slate when adding assets to slates
  * Optimize slate_maintenance SQL queries
  * Added set_shot_takes()
  * Fix shoot task status on multishotslates, sync rotate to versions
  
**GUI**
  * Start fixing NoteCount label. Miserable failure
  * QSettings:
    - Fix inital_project sometimes being saved as ProjectCache object
    - Force take page to never be initial page - causes bad Sql fail
    - Made QSettingsHack optional
    - Fixed bugs on setting/saving initial project
  * Create default Qshot user & demo project
  * Run gui with SQLite
  * Update bootstrap argparse - removed PargeArse
  * Gallery Folder Filters
  * XTreeWidget - Fixed expanding when clicking arrow; bugfixes on getting Qt.EditRole
  
**ProjectPaths:** 
  * use assetpath_from_entity() in task rightclick menus and asset 
  * Open Dir commands; deprecated old bloocy_mess.get_asset_paths() 
  * Get assetpath bugfixes and tests
    - resolve task
    - handle slashes at beginning of chunk when joining paths
  
**Movie Versions**
  * Mov batch - update Qshot - works in Deadline
  * Batch submit Rvio mov jobs to Deadline and update Qshot versions with callback
  * Added 'movie_outdated' to Version table
  * Show filetypes in version summary
  * Version page - show pretty metadata
  * More version columns in shotlist
  * api: 
    - Mega create_version() - downport from Qshot 3.5 
    - Method to add extra data to entities (version only for now - removed corresponding functionality from reader)
  * Version - standalone functiomn to get movie path from template,
  
**SQL:**
  * Optimize bunch'a queries
  * Reduced absolutely brutal query - find_dupe_tasks() > `_project_tasks_query()`
  * Tried moving database to HK server. Miserable failure
  * Use json for thumbnails
  * json audit column
  * json columns; use extractor - not eval
  * pecify mysql url on commandline 
  

3.3.0
---------------------

Major Rv refactor and cleanup. Works with new Maya mov blasting system

  - Added mov support
  - Handles improvements
  - Deprecate Shot.play_in/out; added Version.head/tail
  - Deprecated subshots
  - Deprecated playback range "all" option, do store playback range setting
  - Use debug classes for strings, ints, floats in some places for better debugging 
    (source path, frame numbers, audio offset)
  - Fixed Notes & Tasks playback (hacky)
  - Cleanup: Moved get_playlist_from_tasks()
  - Cleanup: Moved qshot_playlist > add_shot(), add_takes, versions to separate function

* Resolve movie paths
* Show data from linked slates in shot page
* Update & clean bulk_create_tasks - separating into fucmtions, gonna do gui next
* Movie blast - create movie versions
* Find slates with missing/too small usd
* Extracted Activity classes; show slate events on shot page
* Slate Activity
* Avoid error with some thumbnails w different name formatting (tifs on slates)
* Write project cache to studio when data is changed
* Project page fixes

* Recent commits:
  - Rv Console color & hotkey fixes - tk-multi-pythonconsole v1.2.4
  - Qshot in Rv fixes
  - Save gui prefs to cpickle file rater than QSettings (alpha)
  - Allow retiring slates with takes, but with extra warnings in gui
  - Rv: If both imseq and movie on version, check date on both and play newest. 
    (This is just a temp fix while we're switching from img seq to mov based playback)
  - dev ... Fix wrong resolution on Traktorbanen, Version._metadata column length,
  - Add techFix, TechCheck statuses to Slate, restored editorial columns, 
  - html in SM comment columns, disabled old Shotgun Qt debug system (old PySide crash)
  - Show Sec per Day etc columns in shotlist (scheduling stuff)
  - Fixing movie thumbnails on versions
  - Show data from linked slates in shot page
  
  

3.2 
---------------------

* Show Sec per Day etc columns in shotlist (scheduling stuff)
* 3.2.0h - added vfx as default step, fixed date widget bug
* 3.2.0f - Open Slate folder commands; fix Explorer panel in Slate page; machine filter; hide slate filter box on take page
* 3.2.0e - bugfix om LoginWidget userlist; disconnect slate when retiring takes
* 3.2.0d - Fixed error on error message (!)
* 3.2.0c - Bugfix on Create Light Setup; only show form on shot pages
* 3.2.0b - Mov export: Kardemomme resolution hackfix; include microseconds in command file; hotkey

* Refactor date search; slate date filters 
* Page load: Force default filters on pages that have none (Seq page)
* Page load: Deprecated some Page load methods: mangerReload, reloadPanel - loadRowLimit argument
* api.find() - include ids argument: Forces including matching records regardless of what results the filters/conditions will yield
* Purge frames on Knutsen2 and Kutoppen2
* api.retire: Restore shots, versions - improve restoring tasks
* Renamed/privatized `_qshot_bootstrap` globals
* py3 print
* LogView: Deleted Qshot's version; cleanup loading LogWIndow
* QTake logging
* Sync qpath1 and qpath2 - use qpath2 in dev branch

**Slate naming**
* Slate: Moved merge / rename commands
* 3.2-beta1 - Merge branch 'develop' into fix/slate-naming
* Slate naming fixes
* Rename slates w dialog
* Mega refactor slate naming - new system implemented in most places
* api: Renamed slate methods
* Starting refactor of slate naming; clean slate_maintenance.py;
  moved functionality for setting shot.slatenames





3.1.26d (Janbuary 15)
* Fix assigning seqs to slates
* Don't ovewrite take assignments wen creati8ng slates on shots that already 
  have a slate with takes
* Don't retire slates that have takes; update slatenames on shots 
  when retiring slates


3.1.26 (January 6, 2021)
* Slate maintenance: 
 - Added set_take_status()
 - set_slate_dates()
 - make set_name_and_count_columns() much faster
 - added fix_take_thumbnails()
 - set slate names/count on shots
 - added disconnect_orphan_slates()
 - moving set_slate_dates()
* scan_scene: 
  Major cleaning and takin' out the trash
  - Deleted scan_denoisedir(), scan_cleanupdir(), _resolve_things()
* Gui: Disabled double load prevention on subtabs
* SQL: Set code first on records - to avoid problems with `RequiredFieldMissing` 
  being raised by `before_insert` event
* TimeDate: Added new and better 'time ago' function
* Deleted/moved a LOT of old, deprecated crap 
* QTake: Option to switch between old and new style take.xml
* SlatePaths class
* Seq tasks: 
  - Added Seq.current_step to db
  - Mega refactor and cleanup for Kardemommeby




3.1
November 2020 - Kardemommeby

3.1.25 (Dec 14)
* Slate.shot_tags
* Slate takes tab: Filter by slate_id. not just shotname
* Added Slate.shot_tags, Shot.slate_count; renamed Slate.name/Slate.shots in grid
* Dragonframe 4 take.xml for Kardemomme
* Query: Deal correctly w clauses that are full gui dicts (bobby). This will be deprecated bigtime
* Angel's box works (filtering slates). Improve filtering by multiple values, using AND queries
* EventLog maintenance / TABLE_IDS
* Disable Task toolbar TripletexLabel
* Scoped session
* Angel's box (slate search)

3.1.22 (Dec 4)
* Auto set version number on LightSetups
* QTake: Added scan_takedirs to app; dry_run option for update_take_metadata_files()
* Rv: Play locally cached footage for perviz & animatic on Krsand machines
* Fixed launch Dragon command
* Fetch rotate column with versions on shot page, so things show correctly in Rv
  and make sure to add it to the Rv session entries
* shoot_callback: Send email when shoot_server not running
* Mail is to bloody slow, try with Rollbar
* Shoot server: Rollbar reporting
* Added shoot_server_monitor.pyw
* Shoot server cleaning on KR-SM02 (such a mess)
* Traktorbanen Tripletex, new Shot  Details
* Repaired drag'n drop assets to shots


3.1-beta19 (Dec 2)
* Auto set version number on LightSetups
* Added USD file to slate paths template
* Don't run old auto system for setting Take status on Kardemomme
* SM footage: 
  - Lots of cleaning of scan_scene for Kardemomme
  - Deleted old code for scanning plates on SM movies, using scan_plate_footage, scan_scene_denoise
* Slate filterbox on Take page
* Fixed take page om Kardemomme (filter by Slate.seqnames)
* Fixed `_getPixMap()` on FilmStrip[Button
* QTake: Added 'Copy Path' command
* Slate: Added focus pull to db & gui
* join_projectdir() - Refactor + cheap hack for resolving UNC paths
* Fixed copying RvLink

3.1-beta18
* Slate Rv: Fix playing single shots (when no takes)
* Rvio jobs: Verify that mov was written, and raise exception w detailed error message if not

3.1-beta17 (nov 24)
* Enable editing Slate.code in gui for Jo, Angel, LarsPetter (danger zone)
* Go to Slate command in Shot toolbar
* Recreate Kardemomme slates; improve deciding Slate.code; improve merging; tests;
* Merge slates with drag'n drop
* api.slate cleaning & unittesting
* Slate maintenance: Cleanup shotname, shotcount, slatenames, etc

3.1-beta16 (nov 23) 
* Rv playback from Slate page
* Jump from shot page to slate page - added Page.setTextSearch() and goToPage signal 
* Slate text search: Filter by multiple shot/slate names
* Replacing signal_reloadData with reloadFromMenuSignal. The latter can pass args as well
* Slate maintenance 
  - added sync_slates_assets, set_name_and_count_columns
  - Set status on shot/shoot tasks
  - added slate/take sync, thumbnail syncing. make new slates for new shots
* Show slatenames on shots
* QGrid: 
  - Local thumbnail cache bugfixes
  - Deprecated old filmstrip delegate
  - Moved `_getPixMap()` to ThumbnailBaseClass
  - Check date on locally cached thumbnails vs thumbnail on server
* Set any column value when creating slate
* ShootServer Benjamin Fix: Remove some minor errors + fix for a bug that never triggered before
* Update qshot.json metadata files in each take folder when certain slate data changes (lens, camera, hdri, setup)
* Import Edit: Make auto_rename_shots False by default; some cleaning (fixed importing q065.7 on Kardemommeby)


3.1-beta12 (nov 12)

* Added slate maintenance script
* Show warning when trying to create slate with existing name
* Kristiansand: Print db connection times
* Thumbnails - local caching if on Kristiansand machine
* More problems in Kristiansand
* Thumbnails: Restored threaded loading
* Trying out local thumbnail cache
* Benjamin fixes to shoot_callback/shoot_server
* Use local checkout of studio-master in Kristiansand
* 3.1-beta8b - Slates rv & notes fix
* Fixed Slate notes
* Rv: Cheap slate playback hack
* UnitSetup works

* Bugfixes on render page/tab
* QGrid: Improved including specific entities when reloading grid; added reloadSIgnal w args on toolbars
* QGrid ColumnMenu: Show all items alphabetically in "All" submenu


* Improving drag/drop functionality
  - Open entities of dfferent type in sub-window. Used for drag'n dropping entities to link them
  - drag/drop assets into shots
  - shots into slates; separate receiveDrop methods on each page



3.0.2 
August-November

* Funky new ShotForm, used on Kardemommeby
