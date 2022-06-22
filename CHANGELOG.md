qshot
=====

The pipeline that ate Tokyo




##3.8.0 alpha

**QClock 1.x**
So much happiness

**QGrid columns**
Combine all ColumnConfig classes

**Entity Form**
Mega improve stuff

**Qgrid store**
* Subchildren test
* Renamed TreeItem methods; count calls
* Renamed properties on GroupDefinition, GroupRow
* Commented out timing and logging code. 
  Collapsed commented stuff to a single line. Looks ugly, but it was too much
  in the way, and we'll need it later
* Renamed some classes, added more classes to make things clearer
* Cleaning and removed old trash


**QtWindow**
* FunkyWindow - new default window class.
  Qshot, QCock, TaskStatus, QLoad windows inherit from it
* Copied most methods from qshot/core/gui.py to FunkyWindow
* Replace calls to app.gui methods with app.window
* Qt/app applyStyle()
* Added demos; DebugMenu
* Cleanup qtwidgets2
* QtWindow: Deprecated old qshot/qt/window.py - renamed to windowDeprecated.py


##3.8.0 beta

**Drag'n Drop**
* Drag assets to Maya. Asset Builds a Python file with data containing the relevant 
  entity data and paths to dev and published versions of all standard Maya files. 
  This file is eval'ed when the user drops it on Maya's viewport.
* Setup drag
* Cleaning
* Moved drag'n drop functionality for all entity types; deprecated Page.receivedDrop(). 
  Split things up nicely in separate handleDroppedFiles() and handleDroppeEntities() methods.
* Moved qgrid.View._getDragImage() to setup_drag.makeDragPixmap()
* Improved drag dropping entities on to other entities. Link assets to shots,
  shots to assets, etc
* Mega refactor
* New qshot.actions.drag_drop package. Starting to gather all drag'n drop 
  functionality there. QGrid supports both old and new systems for the time being.
* Options dialog
* Starting megarefactor! Cleaning up various messy old stuff

**QGrid Update Rows**
* Method name aliases, cleaning
* Merged `_updateRowsOnController` (only used for updating thumbnails) with `Controller.updateRows()`
* Constants + some general cleaning
* refactor...
 - Merged/deleted old trash and ONLY use Controller.updateRows()/_gridUpdateRows().
 - Renamed GridInject > GridUpdater.
 - Moved scrollToById() to ViewManager.
 - Deleted insertGridRows()

**Thumbnails**
* Don't raise in production use when adding items to gallery and
  the thumbnail conversion failed. It's better to still have the gui refresh
* Divided CreateFilmstrip.__init__() into multiple methods
* Filmstrip: 
  - Extract methods for getting length and output paths
  - Count files in gallery image sequence; Assetfile filmstrips work
* Spaghetti cleanup
* Extract calls to subprocess
* Double number of frames in filmstrip!
* Thumbnail configs




# 3.3.6
*May 2021*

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
-------------------------------------------------------------------------------
*April 21, 2021*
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
-------------------------------------------------------------------------------
*April 7, 2021*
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
-------------------------------------------------------------------------------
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
-------------------------------------------------------------------------------
*March, 2021*

* New OmniPlan exporter - added support for sequences
* Batch submit movies mostly ready
* Various tweaks to showing versions in gui - for better movie support
* Movie playback fixes
* Testing new HK database
* QTake: Hack to avoid saving empty values
* Some new database columns for better integration with FileMaker

 
3.3.1 
---------------------
*March 16, 2021*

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
  

---------------------
#3.3.0
*February 9, 2021*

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
August-November 2020

* Funky new ShotForm, used on Kardemommeby

3.0.2 
August-November

* Funky new ShotForm, used on Kardemommeby

Fixes:
* 3.0.2c - New CellValueMenu - Kardemomme time_of_day etc
* API: Bugfix on like queries
* Added 'enable_runup' flag to submit_cache.py (script used by Qshot to submit qcache jobs)
* Avoid genereating thousands of EventLog entries when scanning movies
* Bugfixes on render page/tab
* CellValueMenu - shows menu with default values and values found for column in db
 * Create Projet bugfixes
* Deleted old MsProject sync system
* Deprecated old Qube page
* Disabled storing project cache locally
* Don't log events for changes between None and empty string
* Grabbing stdout caused a number of problems in Rv 7, that have never happened before.
  Just running straight Popen instead and not worrying about the output
* Page - Reload subtabs after reloading page; added new reload mehod; 
  cleanup afterGridSelectionChanged(); deleted som sucky detailsTab() methods and disabled others
* Paint focal length and moco on thumbnail
* QGrid: Fixed setting GridLoader._currentFilters - reloading grid works as expected
* Rv clean branch - removed silly old BETA clauses
* Rv, Maya, Qshot version columns; tryimg to get Rv git update to work
* Rv: Audio path/offset debug & cleaning
* SQL: First pass at SchemkaColumnDefault, hooked up to CellValueMenu - this will need more work
* Set runup=True as default when submitting cache
* ShotForm popup: Only show undo button when we atually need it
* Fix fps calculations in Qshot statusbar

55 
June-July

* TagEditor fixes
  - Copy paste tags
  - Moved tagEditor
  - Add multiple tags by separating each with a comma
  - Clear tags option in dialog
  - Removed a lot of trash
* Multiple Shot Details improvements for Kardemommeby

54y-z
* Fixed Rv playback from Task page
* Fix Version tab on Task page (kind'a)
* Fixed Gallery tab on Task page (load & save - auto set step on Gallery items)
* Fixed showing CheckBoxCombo value on initial load/first select
* Improve adding to gallery - better Rv support, copy non-image/movie file types to cache; more filetype icons
* Fixed *Show Selected Only/Hide Selected* functionality 
* Fix setting QGrid header names
* PathColumn fixes - Show UNC paths with backward slash when double clicking (for easier pasting in Windows Explorer)
* SQL: Added some project columns - projectunc, maya_version; deprecated some old ones
* Write project cache
* Tripletex hack on Kasper hours for Sylvia


54x
* Fixed setting render task statuses for Kutoppen
* TaskStatus gui
  - Updated for Kutoppen2
  - Use dbconfig/properties query to decide which projects to show
* Print log statements if logger instance has `_print` >= level
* Show Versions panel in Deadline  - more hassle with PyQt5 compatibility
  
54 
p q r s t u v w

* RELEASE 3.0-beta54v

* Tripletex: 
  - Improved printing, added colors, moved warnings
  - Don't die when employee_id is missing
* Check deleted Qube jobs
* Nuke 11/12 launch commands
* ArntzenSync 
  - hack to run "\\storage01\commercial\wiseguy\2020_partnertrailer\editorial\export_dailies.py"
  - Save activities; some cleaning
  - Continuous version numbers, save Activity info
* Export mov
  - WiseGuys dailies hack
  - dry_run option
  - Added option to execute in main thread, not separate process

* QPath walk dir_pattern, selectfile() linux command
* OmniPlan: Docs & unittest
* Clear thumbnail cache
* QPuters: SSH command to update Qshot and switch branch. Added qshot_branch column
* Renamed branch: 3.0_master > master
* Repaired Project Details form
  a bit buggy, but doesnt matter. We're switching to the Arntzen FileMaker system - so this is just to be able to see stuff
  

55 - since 2020-02-03

May 2020
* ArntzenSync - export WiseGuys movs to dailies folder, for syncing with Frame.io
* QPuters: SSH command to update Qshot and switch branch. Added qshot_branch column
* QPath walk dir_pattern

THUMBNAIL
* Avoid annoying "Output file too small" print - had wrongness in it
* Fix for thumbnail.create_filmstrip being both a function and a module
* QGrid: Clear thumbnail cache

MAYA
  * PlayBlast
    - Run playblast Qshot update in separate process (dangerous!)
    - Playblast: Standalone qshot refresh works
    - Maya: Replace sql sessions before blasting and publishing shots
  * 
    - Even classier
    - Improve reporting; synced with Maya, made it a class
    - MAYA publish shots: Improve creating seqs and scenes - mega unit testing
    - Merged new publish_shots from Maya branch


## QLOAD

* Total refactor of most gui stuff - uses SgGroupedView and XTreeWidget instead of QGrid due to PySide2 crashing
* Uses new QTemplates functionality for getting default paths
* Added Recent Files, Favorites, References
* Batch register projectfiles
* openFile() - Create NEW file before opening a new one
* PySide2 signals sorting problem in Maya

### Lots more Qload fixes...
* Save recent_files, favorites to json files
* QLoad standalone app hack, to register all existing files
* Sabel snapshot fix
* Make creating snapshot optional when registering files
* Sort PublishEvents, newest first
* QLoad Maya fixes
* QSnap: Fixed integration with QPublish
* ProjectPath: Updated, cleaned ap2_default_files2() - will be replaced by Qtemplates, but using in QLoad for now
* Context.default_files() - deprecated stupid oldness; now using assetpath2. Will be replaced with QTemplates
* Launch Maya files properly using studio.env
* Maya: Separate scene.py & scene_operations.py
* Maya: Change deprecated flag - file -q -amf > file -q -modified
* Filter by multiple steps
* Fixed Spyder form
* Use proper StepCombo in toolbar
* Clean setting enabled actions; show separate ref ma & mb actions in toolbar
* window.setProject()
* Clean/fix PublishEvents contextMenu
* Use qload.requests.execute_query() - don't use api directly
* Removed api 2/3 query debug
* Extracted ProjectFile page/fileList and GroupedView to separate widget
* QLOad: Just use file -o, not performFileAction
* QLoad GroupedView - context menu, signals, delegate tweaks - most stuff works
* QLoad/Maya: Use PyMel less


* RELEASE 3.0-beta54j, 3.0-beta55-dev11, 3.5_alpha16 - 1.0-beta10
* Set max session age to half hour
* UsdView hacking - kind'a works with PyQt4
* SQL: Auto replace db sessions agressively

* Fix odict.pprint()
* ProjectCache.clear()
* Project.properties; use properties to decide contents of ProjectMenu
* write_qshot_projects.py
* 3.0-beta55-dev6 (deploy 1.0-beta6g)

* PySide2 QtWebKit bugfix
* Different versions of PySide2 have different names for the web modules, just to make everyone's life even MORE miserable than it already is.
* CheckBoxCombo - blockSignals option when adding items
* QGrid: Cleanup column header tooltips
* Shotgun grouped_view works more or less
* Ceanup ProjexUi qt imports

* Apply _preference_defaults from app and/or Preferences class
* 3.0-beta55-dev4
* Mega Preferences cleanup - separate class for QLoad prefs; refactory party
* Qshot deploy 1.0-beta6c/Qshot 3.0-beta55-dev3
* Clean, log, fix
* Maya fixes
* 3.0-beta55-dev4
* Maya: Fixed some William bugs on plublish shots, playblast
* Maya: Added old crap gui script from Qscripts
* 3.0-beta55-dev3
* Qgrid grouped view: Multi selection
* Setup dialog/srt test for Benjamin w gui support
* Setup dialog/srt test for Benjamin w gui support
* Dialogue column
* Make gui work with SqLite unittests
* QGrid: Model.parent() - return empty QModelIndex() when parentItem is None
* scan_movies.py - `others` arguments to scan movies on other projects than default
* qputers: More user friendly primary_owner_name - use location, etc
* Cleanup qshot.loggers - repeat the same code in order to avoid the calls to  `self.isEnabledFor()` and  self.getEffectiveLevel() that the default logging methods make. This is to avoid extra method calls, as this can can make a certain amount of diference speed-wise when emitting thousands of log statements.
* Stress test changing Project.code - had to do it on kardemommeBY
* User friendly error messages if find_one() matches zero or multiple
* Deprecated Bug Report/Create Git Issue
* Cleaning: Deleted outdated Note reply mail
* Moved LogView
* LogView PySide2 fixes; upgrade PyQode version; patch pyqode.qt
* Cleanup -style, SCHEME, GUI_STYLE, stupid_gui_config.py
* LogView: Rename widgets, some cleaning; separate demo.py


54 
* 3.0-beta54n
* Tripletex: Fixed Days Adjust/Days Remaining bug
* Unittests
* Search Versions: Toggle step checkboxes
* Smarter qpath1/qpath2 selecting - make qpath2 default for dev
* Project icons fixes
* Refactor shot sidebar asset filtering
* Simplified version of AssetCache
* Remove scratches
* Clear thumbnail command
* Change imagemagick/montage gemoetry argument - trying to get thumbnails to work correctly in Maya 2020
* Maya 2020/PySide2 - errors with signal/slot ordering (works in 2018/2019)
* Maya 2020/PySide2 bug: QApplication.mouseButtons() method has been removed
* Filmstrip debug/reporting. Suddenly got "Access is denied errors" when calling imagemagick/montage from Maya or Qube - but NOT from Python standalone. This is with code that hasn't changed since 2016! Changing to `shell=False` fixes the access error, but then the filmstrip is cropped wrong! # Changing to shell=False fixed it
* Make adding traceback to RollBar messages optional
* Nuke crashfix - use new studio version when launching Nuke (studio-qshotdeploy)
* Fixed sys.path.pop(0) stupidity
* pop passPage argument when not supported
* Fixed first item being popped from sys.path
* 3.0-beta54g3 / Qshot deploy 1.0-beta6h - Kardemomme steps
* 3.0-beta54g - CSV dump of assets/shots on Kardemomme
* Store scene_id when retiring shots
* RELEASE 3.0-beta54f (deploy 1.0-beta6d)
* RELEASE 3.0-beta54f (deploy 1.0-beta6d)
* Gui: Enable shotcount, asset/shot tabs on kardemomme
* Gui: Vary sleep between version checks
* Kardemomme shotform
* PySide2 compile ui
* Qshot deploy 1.0-beta6c


53 - feb march 2020
* 3.0-beta53m2 - ShotForm bugfix
* RELEASE 3.0-beta53m
* EDITORIAL: Updated animatic importer for new feature folder structure (Kardemomme)
* EDITORIAL: Simplified args in Jupyter script
* EDITORIAL: Just one version of import_editorial.ipynb, with version history
* Set default qshot loglevel, env var for propagating log (needed by QScripts)
* Only add studio to sys.path if it isn't set alreay
* 3.0-beta53k
* Hide some silly debug stuff from gui
* Bulk crate tasks script


3.0 beta 53
=====================
 *January 23, 2020*
 
**Summary**
* Improved Rvio movie export
* Start upgrading Maya system
* Implemented main parts of QShot/OmniPlan roundtrip
* Started new Qshot deploy system; extracting Qpath and QLoad to separate packages
* Mega cleanup db execute query functions, to avoid connection errors
* Qpath2 - better handling of backslashes
* Refactor & bugfix gui preference saving


beta 53 - a to j (February 2020)

**QPuters/Qube Groups gui**
 - Use SG tag widget for Qube groups in QPuters form (not quite working yet)
 - QPuters app; separate window module; gui niceness & cleaning
 - save location from SpiceWorks
 - Write qbwrk.conf

**Qshot Deploy**
* A lot of deployiness!
* Use docs, splashscreen and icons dirs in main deploy folder
* Avoid errors when attempting to import qload and we're not using new QShot deploy system 

**QTemplates/QPath**
* Ugly UNC hackfix (kardemommeby/feature)
* Added qshot.DEBUGMODE (show various helpers in gui, but not full blown qshot.DEV)
* Incompetent hackfix for backslash argument to QPath1 - let's try without QPath2 for a while!

**Gui**
* Qshot in Rv works
* SetProps in shotform - https://github.com/qvistenanimation/qshot/issues/119
* Backported LogView from dev
* Make Arnfinn happy
* Make Sylvia happy
* Show count in statusbar for correct SubPage (Arnfinn request)
* Fixed replacing text + setting cursor position in QLineEdit. 
* Fix restoring Create Asset gui after save fail (https://rollbar.com/Svinehuset/Qshot/items/6681)
* Possibly fixed bug with Clear Filters button -_emit_filters_changed() wasn't getting called
  Appearently, something has changed in Qt's api. (https://rollbar.com/Svinehuset/Qshot/items/6624)
* MegaClean gui - panels; debug menu - trying to fix revealing noteTab
* Renamed EntityPage_Gui methods
* Clean page, page gui classes
* Clean ScriptEditor - setting globals & message
* Clean the Debug menu -- removed switchCSS, Spyder Shell (if Pyside), app.windows(), app.orphans(), showTimingInfo(),
* USD View in QShot - quick'n dirty test
* Added Qube filters, tag box to Computer page

**Api/Db**
* Added `api.db._select()`, `_insert()`, `_update()` helper functions
* sqh.execute() is EVIL. Added default commit() call to avoid at least SOME problems.
* Replace old sqh.execute() with api.db.execute_query()

**sys.argv**
* Tweaking qshot.SYS_ARGS - passing args to studio.Environment through -studio_args flag
* sys.argv > qshot.SYS_ARGS global; Added studio argument - import alternative version of studio
* SYS.ARGV DISABLED! @93483027u - Need to figure out way of dealing with unknown args. Using parser.parse_known_args() fails when flag starts with -h. Using dirty sys.argv parsing hack for now (qshot.lib.helpers.extract_sys_argv() doesn't work either)

**Movie export/scan**
* scan_movies.py - Get animatic movies as well
* Rvio bugfixes: Fixed exporting to custom path; stupid fps bug
* Rvio movie export: Ignore versions that aren't master

**BackEnd**
* Logging
* Fixed late binding variables bug
* Run Export Tasks to OmniPlan cmdline
* Absolute path to RoboCopy
* Run Qube batch jobs on Stasjon70
  (https://rollbar.com/Svinehuset/Qshot/items/6686/)
* Restored _qshot/programs/qube/_qube_bootstrap.py; fixed Qube cache scripts

**Rvio Movie export**
* Rvio: Use argparse for args to exporter, not any stupid hacks
* RVIO: Read template file, rather than importing it
* Rvio: Fixed running jobs locally. Cleanup env vars/flags

**Maya stuff**
* Manual merge from Qshot-Maya (Qshot 3 branch)
  - Logging & cleaning
  - Fixed snapshot dialog ok/cancel buttons
* QLoad
  - Start QLoad/Qshot3 compatibility
  - Moving db queries to qload/requests.py
  - Use Qpath (separate package)

**QPath 2 refactor**
* Cleanup / test Path.splitroot()
* Removed methods from QPath 2 - slash, emptydirs, walkdirs, walkfiles, walkfiles2, zipfiles, expand, images, movies
* Improve Path.equals methods - deal with case and slashes
* Takin' out the trash
* Windows win32file functions (samefile, hardlink)
* mega backslash refactor
* All tests passed for qpath1 and qpath2, fixes & cleaning
* Copied backslash arg to old QPath, mainly for easier diffing
* Rename old QPath
* handling backslahses & equals operations

**Core**
* Start new Qshot deploy system - various path hacking
* EXTRA_LOGGERS loglevel
* Qshot Deploy - start supporting external QPath package
* Heavy duty hacking - moved setting sys.path from qshot.startup to _qshot_bootstrap; 
  adding qshot35, qshot/packages; qtemplates, qpath etc to sys.path
* Moved bunch'a helper functions from qshot.__init__ to qshot.core.support
* Moved RollBar from qshot.core.support to qshot.core.error_logging
* Remove N:/ & S:/ paths; some qvisten_pipeline/qshot_testing paths
* Cleanup qshot.DEV, config.IS_DEV
* Extracted QLoad & QSnap packages from qshot.apps

**API/DB**
* Mega clean sqh/api execute query functions
 - Replace calls to sqh.execute() with api.execute_query()
 - Rename api.find() > api._fnd
 - Rename sqh.execute > _sq_exe
 - Rename api.execute > execute_query
* 2019-11-22: Added `aliases` column to User; New & improved resolve_username()
* Computer: Sync SpiceWorks better - add more Qube info to db  
  
*GUI*
* Qvisten Assets page hack
* Added tk-framework-qtwidgets / views.grouped_list_view
* Removed has_filters()
* Hide new explorer in 3-b53 (dev) - new stuff is in explorer branch
* PySide2 fixes
* Gui preferences refactor
 - Cleaned setting pref values
 - Avoid unknown datatypes
 - Added set_preference_value(), check_type()
 - Cleaned filthy code all over. Renamed methods
* Dynamically imported modules must use '/' instead of '.' - otherwise we 
  get some strange errors when importing the same modules with standard Python `import`
  
*Qshot/OmniPlan roundtrip*
* Split writers into separate script
* Cleanup/merge different versions of `export_tasks`
* deprecate previous version (the one used by the GSpread script)
* TripleTex cleaning 
  - Mega updated TripleRow class - from tripleRowCleanup.py (deleted)
  - import Knutsen shots as well 


3.0 beta 52
=====================
*December 2019*

* Deprecating checkBoxCombo2015
* Doing new Qshot Deploy - moved lots of configs to _qshot_bootstrap.py

* TaskExporter
  - exports tasks with various data to Csv, OmniPlan and Excel. 
  - Based on from export_entities.py
* Gallery loading
  - fixed 'Related Images' tab in Gallery
  - removed a LOT of ugly old code
  - moved evil old shitcode to overview.py - that's the only page that needs it (for now)
* Gallery toolbar cleanup
  - Removed a lot of old seq/shot code
  - shot combo
  - fixed filters, loading
  - renamed methods/widgets
  - takin' out the trash; deprecated type combo; seq/shot combo, latest version checkbox
* QLaunch 
  - switch to studio-master (version 2.2) 
  - Show launcher in standalone window when double clicking QTray
* Qtray: 
  - Use config dict for ToolsMenu
  - gui tweaks
  - KILL old qtray
* Gui 
  - view.cellUnderMouse() sometimes getting invalid modelIndex. Not sure when or why
  - Only show VLC widget on Shot, Movie, Cutlist pages
  - Added ShotForm to Kutoppen2
  - Added Computer columns: last_login, env_paths, env_paths_main, pythonpath
  - Added Computer form (Quick'n dirty)
  - Fix stupid tab names
  - Set column defaults (Assetfile)
* Asset paths
  - Mega assetpath maintenance
  - Mega cleanup asset paths.
    New maintenace script; added root_exists, root_default, rig_exists, rig_default to asset table
  - resolve_asset_db_path - don't die when asset['path_ref'] not set.
* Asset
  - Mega refactor CreateAsset; moved to new script
  - Create Asset: Show resolve errors in gui
  - Funky new asset path columns on Asset page
  - Resolve asset path from data stored on asset in db
  - Deprecate Asset.technique; Asset.animatable
  - Restore Asset path_root/path_ref columns
  - Fixed ShotCount on asset pages
* Misc
  - Multiple bug fixes on scan_movies.py - pass project as string or entity
  - Reduce Qshot entities in RollBar messages - only show hash
  - Load project icons from qshot_storage
  - Fixed Path.write_bytes() error
  - RVIO outgamma=1.0
  - Fixed filtering Gallery by path, filename (code), assetname


* SQL: Replace session agressively (when adding page, loading)
* Option to kill database connections only on current machine
* TripleHell: Fixed kutoppen2/design step


3.0 beta 51
=====================
*October 10, 2019*

* Fixed importing editorial - creating cutlists suddenly broke. Wtf?
* Activity batch update:
  - Respect DRY_RUN
  - pass project entity to all functions; use project_id in queries, not projectname
  - printing & cleaning
* Run scan_movies on all active projects
* New statuses and icons
* Miserable attempt at fixing CinemaScope thumbnails (Knutsen2)

**GUI**
* Fixed setting image status/task status from Gallery viewer panel
* Hackfixed Task header icons
* Show Computer page in main Qshot gui. Added Computer SideBar, tweak loading, filter support

**Qshot/Qube**
* A lot of cleaning and updates to make stuff work with Qube 7
* Use PostGres for db queries
* cleanup cache scripts
* cleanup different jobinfo() functions
* deprecate pfx_jobfacts

**QLaunch**
* Fixed Qube launching
* Use studio to launch Nuke

**API/SQL**
* Set defaults on bunch of columns. Partially updated db by hand
* Import assets AND tasks from csv
* Update bulk_create_tasks.py - ran on Kutoppen2 assets
3.0 beta 50
=====================

**Fixes - September/October 2019**

* Just hide grid card view button - html templates are total shit
* Close database connections when shutting down Qshot (just to be on the safe side)
* Set SpiceWork.current_user as Computer.primary_owner_name
* KNUTSEN: Added Redo status to all shot steps. Removed hairSim and ColKey steps. Added Qube statuses to Comp step
* QLaunch - use studio/qstart for starting Nuke
* Fixed setting image status/task status from Gallery viewer panel
* Show Computer page in main Qshot gui. Added Computer SideBar, tweak loading, filter support
* Use correct framerate when running Rv jobs locally
* Avoid KeyError when thumbnail entry has no filmstrip data
* Don't mess with sys.path in Nuke
* Added Reven Tripletex command; removed Sabeltann
* Fix BAD 'Search for New Versions' bug. Suddenly QFile02 started returning files in none-alphabetical order!
* Replaced cache/cloth checkboxes w assetsim in Submit Cache dialog
* Fixed double submit cache bug
* Added qshot.report_message(), report_exception()
* Set defaults in Jupyter import_editorial_01.ipynb to Knutsen (helping Otto)
* Bloody annoying database connections


**September 2019**

* ClearFilters button
* Candidate page fixes - finally works in Qshot 3.0
* Added User form - based on Candidate form
* Check types when saving QSettings - goddamn QVariant pickling errors making everyone's life miserable
* Major combo refactor. Got rid of stupid item class - just use dicts!
* Deprecating `qshot.programs.nuke`
* Append '-dev' to `qshot.__version__` when running from dev folder
* Maintenance: cleanup_tasks_linktype(), cleanup_tasknames()
* PageSet tabs
 - Show text and '+' icon on Add Tab tab
 - Changed tab position (experimental)
* Fixed Database Connections dialog
* Stupid line endings
* Some reven stuff - tripletex, task statuses etc
* Fixed Database Connections dialog
* Show correct version label on Maya button menus
* Qshot debug works (logging fix)
* QTray fixes, fixing Qshot launching
* Start supporting `studio.env`.
  - This works with Studio 2.1-beta3 - lots of ugly Maya hacking.
  - `studio.env` Environment wrapper class
  - Use studio.env  to set envs which are then used by the QCache submit script
* QCache submit
  - A lot of fixing to make executing external commands work in a better way.
  - Extracted submit_cache to separate script. Use studio.env for choosing qcache version
* Alternative `split_sequence_root`/`split_footage`; alternative `split_sequence`
* Simplified ShotForm config; added Reven
* Deprecated Page methods: `copyLink()`, `setUrl()`, `selectRows()`, `_toggle_views()` -
  moved to qshot\gui\gui_deprecated.py. Also removed some totally dead methods...
  `Page.panels()`, `details()`, `build()`. Removed `Page.hasCustomFilters()`- only used once
  Changed Rvio bitrate from 2 to 12
* Cheap PyQode EditorPanel hack
* Fixed fail on deferred versons - Added `qshot_playlist._add_placeholder()` - some bugfixes
* Playback don't die when version is deferred
* tripletex: Show another warning when employee_id is missing
* Cleanup `QT_VERSION` and other Qt globals - only set `QT_VERSION` in *_qshot_bootstrap.py*
* export mov:
  - Cleaning, Logging
  - Improve passing Rvio flags as environment variables with Qube jobs
  - FPS fixes
  - Avoid submitting same movie over and over again when no version exists - was using latest existing version in those cases

**Maya Fixes**
* Maya branch beta15d (2019-06-11)
  - QCut - use EDITORIAL_IMPORTDIR env var to set xml import folder for current project
  - Playblast wireframe
  - Cleanup huds - restore correctly after playblast
  - Moved `qscripts.sceneState` to Qshot
  - Don't set filmFit & overscan while blasting
  - Added maya/scene/sceneState.py

**Qube scripts**
* UPGRADE TO QUBE 7
  - Replace all qb imports with qshot's wrapper. Mock Qube if not available
  - Qube 7 upgrade went south. Completely disable Qube connection for now
* Removed functionality for setting memorylimit and checking deleted jobs
* Attach Rollbar to Qube batchscripts
* Also filter by `updated_at`
* Ugly hack to set batchscript name as user on events, `task.status_changed_by`
* Separate activity entry for tasksync
* Use `qube_cache.SYNCPOINT_GROUP` to get latest syncpoint
* The new Julija
* Megaclean agenda_info.py
* Ugly `sql.events` username hack, to show batchscript group as creator of events
* Updating Jupyter/Pandas renderstatus scripts for Sabeltann
* Limit resolve SQL queries to id > 299000
* Bootstrapping, mega cleaning Qube batchscripts
* Qube batchscripts use syncpoint everywhere. Moved get_syncpoint(), set_syncpoint(); support different group names (SYNCPOINT_GROUP)
* Deleted old Qube scripts
* Don't joinload versions
* dry_run option
* DONT identify ALL renderjobs has production, you eeeediot
* Deleted old set_rendertype.sql

**Info/Activity Panel**
* Show simplified purged version activities
* Task & Version activities
* Make `activity_html` a class
* Deleted tiny NoteBox - used by InfoPanel in Qshot 2.x
* Moved InfoPanel - entities.movie.page.movie_sidgets > gui.widgets.infopanel
* Deprecated code for showing Quicktimes in Movie page's InfoPanel - using VLC
* Deprecated tiny NoteBox - used by InfoPanel in Qshot 2.x, not yet implemented in Qshot 3
* Separate classes for ActivityView, StatusView, MovieInfoView
* Renamed MoviePanel > InfoPanel
* INFO PANEL: Separate tabs for activities and status summary
* TaskStatus cleaning
* TaskStatus type checking - fixed error with Status/Steps objects as dict keys vs strings
* Stupid Rv frame padding fix
* Bulk create tasks; set status to wtg on tasks w no status
* TaskStatus: summary_status dict must have string entries, not Status objects

**Misc**
* Fixed showing task history menu item
* model.flags() returns Qt.NoItemFlags - not 0 - when not index.isValid()
* Ignore slap & colkey tasks when setting seq statuses
* Cleanup/bugfix main menuBar, 'Create' menu
* Renamed ErrorLogger methods: report_rollbar_exception > report_exception,  report_rollbar_message > report_message
* qshot.rollbar() function
* ErrorLogging error fixing
* Deprecated old TaskStatus pivot csv export thingy
* Don't pass objectName as positional arg to qtwidgets2
* SubTabs auto grouping - Only use grouping when showing data for more than one parent entity (was calling none-existant method on qgrid.Controller)
* Subtabs debug ugliness
* Subtabs debug ugliness - use obscure attr names on SubTab classes (for easier debugging in the future)
* Fixed expand/build subtab on click - isVisibleEnough() takes default value and checks that *both* height and width are over treshold


3.0 beta 48/49
================

* **3.0-beta49r** 2019-08-28

* Choose exr versions when playback is set to fullres. Was working on shots, not on versions
* `scan_folders4.py` - yet another backslash fix. It couldn't find AssetSim on Knutsen

* **3.0-beta49p** 2019-08-19

* Cheap PyQode EditorPanel hack
* Playback: Fixed fail on deferred versons
* Tripletex: Show another warning when employee_id is missing
* Export movs:
  - FPS fixes
  - Improve passing Rvio flags as environment variables with Qube jobs
  - Avoid submitting same movie over and over again when no version exists - was using latest existing version in those cases
  - Logging,  cleaning


* **3.0-beta49o** 2019-08-07
* Removed butt ugly UNC hack in Rvio export system. Too much hassle with backslash when embedding command in a Python string etc

* **3.0-beta49L** 2019-08-07
* Knerten vfx/render tasks
* submit_cache_dialog.ui was missing
* version_path: Avoid silliness when both root and path are complete filepaths. If so, path wins
* qpath: Ignore empty args when constructing path
* reven & nissen task config
* Raising 'GuiConfig: Corrupt QSettings' exceptions
* Raising 'QGrid fuckfail' exceptions
* copyPythonDict command in menus; better copy names command

* **3.0-beta49n** 2019-07-04
 - Open cloud folders (cache, vfx)
 - Added tags to Sequence - override status on seqs by setting tag 'final' on seqs
 - Skip purged filter on Versions subtab
 - Less aggressive checking for 'remain' rounding errors - was confusing to users
 - Double checked goddamn Michelle tasks
 - Simpflified TaskSummaryDelegate timing - removed pretty much all of it

* **3.0-beta49L** 2019-07-01
  - TaskStatus
    - TaskStatus cleaning (copied from dev)...
    - Type checking - fixed error with Status/Steps objects as dict keys vs strings
    - Summary_status dict must have string entries, not Status objects
    - Added knerten5 / knutsen2 seq tabs
    - Just hide silly old detailsPanel
    - shot_status.py cleaning
    - Knerten5 fixes
  - Activity panel
    - Show on more pages; show VLC only on Shot and Movie pages
    - Made `activity_html` a class; general cleanup (from dev branch)
  - Group Summaries - show for anim_days (knerten), cut_duration, second, edit summary, etc
- Mega cleanup task_summary tooltip
- Added priority column to Renderjob table
- Push priorities from seq to shot and shot/task separately-
- model.flags() returns Qt.NoItemFlags - not 0 - when not index.isValid()
- Pass kwargs to h.subprocess > Popen
- Fix QRC icons - get path from the resource itself for status icons
- Use project's fps when calculating anim_days

* **3.0-beta49k**  2019-06-20/25
  - Don't refuse to create files if task doesn't exist
  - activity_html bugfix
  - qcache_command
* **3.0-beta49j** 2019-06-19
  - Knerten5 Tripletex
* **beta49i** 2019-06-17
  - Write log AND stdout to file; print logging to console
  - Group seqlist query by Task.id. Absurdly slow on Stasjon122 - and returns insane amount of results otherwise
* **beta49h** 2019-06-13
  -  Slap statuses
  -  Show Slap comp in taskfilters
  -  Get statuses for ALL steps - some steps may have different steps (Qube statuses on various render steps, for example)
* **beta49g** 2019-06-12
  - Bugfixes
  - Fixed showing task history menu item
  - Fixed expand/build subtab on click - isVisibleEnough() takes default value and checks that *both* height and width are over treshold
  - Auto-set layout bid days
  - Run update_bid_days on Knutsen
  - Rv frame padding fix
  - Restored loggers.py - we need it in a few places
* 2019.06.03 - 3.0 beta 49d to more people
* 2019.05.29 - 3.0 beta 49d
* 2019.05.27 - 3.0 beta 49c
* 2019.05.22 - Start releasing 3.0-beta49 to the usual beta testers
* 2019.05.14 - 3.0-beta48f released to Carl
* 2019.05.10 - 3.0 beta 48b Released to Knerten team
* 2019.05.02 - 3.0 beta 48b released to Petter and Steffen

* 3.0 beta 49e - 2019-06-03
  - Tripletex - import Knutsen shots as well, some cleaning
  - Log level menu
  - Pass traceback with all Rollbar messages
  - Deprecate `ViewManager.clear()`
  - Clean Playback classes a bit - deprecate export signal/slot; renamed StepCombo > PlaybackStepCombo
  - Logging
  - Create `qube_cache` activity if it's missing
  - Ignore light/prep job, killed / failed jobs
* 3.0 beta 49d
  - Ignore Tripletex entries by employee id; better error feedback
  - serialize asset column
  - Extracted `excludeColumns()` function
  - Send `qshot.RAISE_HELL` messages to RollBar
  - Avoid `log.exception` error
* 3.0 beta 49c
  - copy_data works with a lot more
  - Serialize QGrid columns
* 3.0 beta 49b (Excel export)
  - `qgrid.copy_data()` works
  - Limit number of columns/rows displayed. Use correct column order. Use save buttons, not radioButtons
  - Refactored column getting - use same list of columns for gui and extracting data
  - Export to Excel using new column config system
  - Moved export *edl/csv/excel* commands
  - Deprecated ugly old `export_excel` command
* 3.0 beta 49b
  - `constants.TAG_SEPARATOR`
  - Use dbconfig for showing/hiding render page
  - Removed `sql.base.exclude_omit()`, `find_columns()` - refactored `reader2.get_seqnames()`
  - Removed `query_include_retired()` method - use `include_retired` argument when calling `query()`
  - Split *export_data/export_tasks.py* and make it a package
  - Merged multiple showMessageBox methods
  - Combined open_projectdir commands
  - Fixed error in Versions foldermenu when tryig to show none-existant step
  - Show error dialog if Edl export fails


**Dev Branch**
* Multilevel grouping had died. Fixed it
* Try not to die when creating filmstrip and version has just one frame
* Fixed hiding omitted seqs in SeqListWidget
* Set tasks from render status kind'a works
* Updating set_rendertask_status.py for Sabeltann - check status weights before setting anything
* Deleted old task configs in main step_status_config.py file - all moved to old_stuff.py
* Mega cleanup create_takes.py - Made it a class and moved to editorial.
* Cleanup what projects show in ProjectMenu, elevated and old
* Knerten5
  - Take columns
  - Create Knerten5 TAKES
  - Show takes on Knerten5
  - Open takedir fix on Knerten - we need path_root and filetypes on to be fetched on take versions
* Refactor/BugFixes
  - Yet another funky ColumnConfig refactor
  - Renamed get_steps()
  - Removed NEW_STYLE_STATUSES - No idea what it was for
  - Deleted ugly old status icon path config - renamed STATUS_CODES_NAMES > STATUS_CONFIG
  - Moved status icons into main status config
  - Moved old task configs to old_stuff.py
  - SQL: Deprecate lots of take columns
  - Simplify entities display in Rollbar data, add more debug info
  - Include projectname in entity_hash
  - Cleaned CreateThumbnailFilmstrip._get_source_path (renamed from _get_path_ext)
    Use projectpaths.version_path for getting path when creating thumbnails - not ugly old sql.Version.pathXX()

**PlayList Branch**
* Import editorial
  - Import Knerten 5 editorial - lots of improvements
  - made create_versions a method on Importer class
  - Improve saving dumps & logs & activities when importing edits
  - Mega-merge Create Cutlist/Playlist functionality; doing Knerten 5
  - Editorial cleaning, deleted some old scripts
  - Use __eq__, not __cmp__ for FUCKS sake!
  - Cleanup Importer/Visitor set_attr(), setting `changes` dict
  - Optionally DON'T create versions

* Import Knerten meatdata
* Added sequence 'ignore' status
* Hide playlist from most people
* Mega-fix editorial import - most of Knerten works
* Show PlayList button in shot toolbar
* Merge branch 'develop' into playlist
* Create Playlist in db
* Moved createCollection(), addEntities()
* Moved load grid functionality to separate method
* Drag'n drop to Playlist/ShotGroup editors
* Add Playlist items to db
* Moved most of fillCombo to Dialog class
* Playlist/ShotGroup editors - make dialog child of controller
* Clean Playlist/ShotGroup editors
* Merge branch 'dragndrop' into playlist
* Moved qshot.qt.omnibar.shot_widget > qshot.gui.widgets.shotGroupEditor
* ShotGroups dialog - cleanup and bugfixes
* Separate CutList/PlayList


3.0 beta 47
================
*April 2019*

**3.0-beta47f** (2019-04-24)
* Fixed stupid bug that broke closing notes

**3.0-beta47f** (2019-04-23)
  * Deleted old loggers.py
  * Bunch of PySide2/Maya fixes
  * Context fixes

**3.0-beta47e** (2019-04-16)

**TaskStatus**
  * TaskStatus window works with Sabeltann, Knutsen
  * Signals from TaskStatus gui to Qshot gui - set task status filters
  * Load Elias db snapshots from qfile01/qarchive02
  * Removed functionality for preserving collapsed groups when reloading
  * Fixed TaskStatus history loading
  * Status column class
  * Fix grid selection
  * Option to not show details/history panel on TaskStatus shot tabs
  * Moved old task_status into new package as gui_asset.py
  * Use same task steps on Knutsen2 as on Sabeltann; added sequence steps

**Gui**
  * SideBar SeqList - menu for selecting by seq type
  * Delete/rename PageSet tabs
  * DialogManager
  * Cleanup subtab `loadPanel()` methods - all take parentPageData as argument
  * Cleanup subtabs `loadVisibleTabs()` - avoid new loads all the time. Simplified args
  * Paint unknown statuses, without text offset
  * Removed `spinBox.interpretText()` from `SpinBoxDelegate` - may have been deprecated by Qt?
  * Avoid Render page fail when importing Qube fails
  * Fix sorting of TaskStepColumn - Confusing ordering/weights for steps with same name on different entity types (for example anim on Take and Shot)
  * Auditing columns, nicely formatted thumbnail data column
  * Thumbnail id subfolders
  * Merged multiple functions for adding data to versions (paths, html summary data, parent shots etc)
  * Restored tabtabtab Completer
  * Removed experimental Qload subtab. It's suuper crashy
  * Set context on page; use entity.project on Context if project not passed
  * Clean signals - removed `somethingHappened`; PageSet emits signals from subpages
  * Deleted switch between new and old style `Page.__init__` - _refactor_page_constructor

**Qube/render**
  * More efficient version/render sync
  * Added *qube/_qube_bootstrap.py*
  * Run connect versions/renderjobs on jobs updated after given date

**Paths/File management**
  * Cleanup purge frames/ass script, works in Qshot 3
  * Use path_root for realz when resolving version paths
  * Moved Search/Replace Paths action, added to Version page

**API**
  * Disable Rollbar reporting in find_dupe_tasks() - won't work on Stasjon70 (the batch machine)
  * Better mail error handling
  * Removed Version._id_passes
  * Added `Sequence.sequence_type`
  * Deleted `api.version.get_path()` - only use projectpaths.version_path
  * Repair config_page.py

**Maya fixes**
  * Merge Maya branch into dev (3.0-Maya-beta15)
  * Qload - takin' out the trash
  * Takin' out the trash - Removed experiment with command methods on App, or App.cmd > AppCommands
  * Env var `BLAST_TO_OUTPUT` - playblast to output folder. Not in use yet
  * Don't load unloaded references by default
  * Hud fixes
  * Specify aspect ratio with `ASPECT_RATIO` env var
  * Copy xgen files; added `SnapShot.extra_files` list
  * Sabeltann snapshot fix - From September to December 2018 on Sabel, publishevents weren't registered on shots, so need to look for them in the actual snapshot folder
  * `create_asset_step_files()` tweaks
  * Store QPublish message with PublishEvents
  * PublishEvent thumbnail fix - put in project folder and have subfolders for every 1000 id
  * Show save prompt when registering files (Removed svnSave)
  * Store QPublish message with PublishEvents

**Debug**
  * ErrorLogger - print traceback on errors caught
  * ErrorLogger cleaning
  * Avoid errors in Qshot gui when qb can't be imported
  * What's up with idiotic `lazy` argument to qshot.Command?
  * Don't attach errorlogger by default when starting apps

**Misc**
* Use same task steps on Knutsen2 as on Sabeltann; added sequence steps

2.7.8
================
*March 2019*

* TaskStatus fixes
- Still a broken piece of shit
- Much improved status groups - use lists of Status instances.
  Use same code for taskfilters and TaskStatus window
- Avoid Render page fail when importing Qube fails
- SideBar SeqList - menu for selecting by seq type
* SQL
 - Deprecated buncha columns on Project, Sequence, Shot, Activity
 - sql.events - Don't put quotes around string values in old_value/new_value
 - sql.events - Disable meta column!
 - Get none-production seqs from database and ignore those;
   improved shot sql queries, respecting ingnore seqs & ignore shots
* GUI
  - Cleanup Project form a bit
  - Moved sidebar_seqlist.py
  - Move task grouping configs from gui to status.py
  - Avoid Render page fail when importing Qube fails
  - SideBar SeqList - menu for selecting by seq type
  - Fixed error in Versions foldermenu when trying to show none-existent step
  - Added Sequence.sequence_type
* QLaunch/QTRay
  - Cleanup Qshot menu; QWiki, etc
  - use Qshot 3 version of TaskStatus
  - Moved Restore defaults command; avoid gui hang
  - Check if bat exists when user clicks button
  - Red Maya
* MISC
  - Better mail error handling
  - Use path_root for realz when resolving version paths (downported from 3.0)
  - Carl fixed candidate script
  - Try not to die when creating filmstrip and version has just one frame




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
* Fixed loading Shot Details form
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

PLAYLIST BRANCH
------------------------------

* Auto add unknown page types to `PageManager.pages`
* ProjectNavBar class (based on deprecated `_HeaderButtons` class); adding
  Editorial and Review pages. The navbar contents are built along with Header,
  but we're gradually moving functionality to this class. This will eventually
  become a QWidget
* Sidebar fixes
* Editorial branch Sidebar incompatibilities
* **PUBLISH 3.0-beta42 to Carl (editorial hallelujah)**  (2018-10-26)
* Import editorial, versioning, create playlist/cutlist WORKS
* Show task columns in PlayList grid
* Show version and cutlist data in PlayItem grid
* Added Cutlist & CutItem tables
* EditVersion table
* Extracted main menu to separate class (hacky)
* import Edit bloody WORKS (update Sabeltan q014.0)
* Funky editorial import hooked up to PlayLists
* Merge branch 'editorial' into 'playlist'
* OpenTimelineIO test
* `_add_stuff_to_versions()` - Gather various behind-the-scenes setting of data
  on version in one place.  Used by ``ShotVersions``, ``READ_find_versions`` 
  and ``find_playlist``.
* PlayList Rv playback
* Load playlists with filters and merged versions and all
* Sidebar Seqlist - reuse on Playlist/Review. More generic naming (entities, not sequences, etc)
* SideBarGui.setBoxDefaults()
* Playlist
* Added findColumn, insertColumns methods
* Extracted editorial columsn to separate method
* PLAYLIST GUI (2018-10-22)

* START PLAYLISTS  (2018-10-19)

EDITORIAL BRANCH
* Start Editorial branch  (October 17 2018, merged with PlayList branch October 23)

* Import Editorial cleaning
* Versioning edits kind'a works (very basic)
* Added create_new_shots option
* ** MegaCleaned Export Movies
* Removed batch option (submit individual jobs)
* Deleted submit_rvio_to_qube()  - Submits individual Rvio jobs to Qube()
* Execute Rvio conversion locally
* Deleted submit_rvio_batch.py - some aborted refactor (I think)
* Deleted export_shots_to_mov_gui.pyw, export_shots_to_mov_ui.py,
  export_shots_to_mov.ui - apps/footage/scan_footage.py has much newer code
* Moved rvio session templates to separate file
* Import Edit - multiple versions WORKS
* Thumbnail cleanup
* Import Edit major cleaning
* Cleanup getting/creatting database records
* Logging / Jupyter tables
* qshot.STORAGE


2.7.7
================
February 2019

* Avoid errors on Qube Qshot jobs - Qube Job query requesting for subjob/work details is required to explicitly provide job IDs
* Submit slap comp command
* Much improved copy rowdata, with gui
* Added some widgets - radioButton, TextBrowser, DialogButtonBox
* Add Qube id to version when avilable as env var (script run by Qube postflight)
* Shot/Nuke menu support multiple selected shots
* Purge frames cleaning - purging to qfile02
* Support comp in output folder on kongsberg etc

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

Qshot 3.0 beta 43/44
==================================================

* Started qshot.actions
* Mega improved export_tasks (previously qshot_dump)
* ProjectPaths
  - Added projectpaths/shotpath.py - major improvement (I hope).
    Use for Sabel shot folders in menus
  - Moved lots of create/open files/folder stuff to qshot.actions
  - Cleanup open_dir() methods
  - Use projectpaths.shotpath for Sabel shot folders in menus
  - Tweak default asset files/folders (look, texture and stuff like that)
* API
  - Removing stupid old args from find & query
  - api.query - trashed some old methods: `add_text_search`, `__add_joins`, `_defer_hack`
  - create_note() - bugfix resolving project & tasks
  - Retire/restore Task - mega refeactor, classy
  * SQL Model: Removed validators for parent/subshots
  - CUSTOM_COLUMN constants; RELX
  - BooleanConfig - changing to make it take project id instead
  - Deleted Qshot Session functions
* GUI
  - Copy Rv Link in Gallery
  - Repaired Movie Sidebar getting filters
  - Repaired Take sidebar (removed gui class; updated to `_boxConfig2018()`
  - window.currentPage()
  - Deleted entity_tabs.py
  - Fixed creating notes on Task page
* Misc
  - Cleanup run activity batch script
  - Maintenance scripts - manual merge
  - Cheap hack to play sabeltann footage from QBeast
  - Show BusyCursor when launching Rv
  - Added cloth/hair steps on Sabel; knutsen step config
  - Manual merge from PySide2/Maya branch (1623f9b216b6d5ab42936fc4fbc089f4642e6d68)
* Moved commands to actions/run_script.py
* Damnit, Tripletex knutsen broke
* Better db uptime display
* Drag'n drop originals from Gallery


Qshot 3.0 beta 42
==================================================
**2018-11-19**
* Fixed create files & folders commands when right clicking tasks in Asset page.
* Fixed menu when right clicking files in File Browser panel.
* Fixed paste thumbnail and screengrab to thumbnail.
* Fixed dragging images to gallery.
* Set Sails!
* Save/restore SideBar prefs works
* Save/restore multipage prefs
* Maybe FilmStrip thread FINALLY works
* Repaired FilmStrip widgets
* Fixed CopyPaste (button in ShotDetails AssetBoxes)
* Apply scheme/style immediately - not after building gui. Big speed difference!

* Takin' out the trash
* Fred's Funky Flyer (tm)
* Fixed most EntityWindow methods
* Removed old copy_link(), paste_link() methods
* Merge branch 'master_3.0' into develop
* On develop: triple fun
* index on develop: d26a415fe OH MY GÅDD!
* Export webpage commands
* Fixed megabug on Statuses() - it wasn't inited in time, so Task Status filterbox was failing to populate
* Disable/remove lots of printing; logging
* Only apply Qt style *after* showing splashscreen
* Disabled pointless (?) OmniBar.showEvent() that was clearing lineEdit text
* Apply MultiPage prefs
* Added loggers.calltime()
* Cleanup Qt startup - renamed _init_qt() > startup()
* Show log warning when RAISE_HELL is called
* ShotDetails
  - incompetence - trying to sync selection
  - Save/clear assets, refresh gui etc - mosty works
  - Refresh gui after pasting assets in asset boxes
  - Fixed drag\n drop assets to ShotDetails grid
* PanelManager - private methods/public properties; isinstance
* Don't die when CustomColumn value doesnt match schema datatype

* Moved & improved PageDebugMenu
* Don't fail when only setting artist on tasks - not status
* Hacky repairs: Panel class helps us find all page panels, subtabs,
  Details tab's page, grid, form etc


* Custom Columns - Set default value when no column exists, cast to correct type
* Re enabled Shot SM columns - we still need'em om Sabel
* Fixed DateBox condition error
* Don't print error names - it kills Qube
* Separate Knutsen and Sabeltann Tripletex commands
* Unicode broke Tripletex


2.7.5
================

* Cheap hack to play sabeltann footage from QBeast
* Use projectpaths.shotpath for Sabel shot folders in menus
* dbconfig.show_render_page
* Show BusyCursor when launching Rv
* Added cloth/hair steps on Sabel; knutsen step config
* Tweak default asset files/folders (look, texture and stuff like that)
* Moved projectpaths.commands.create_files()/create_asset_step_files() to qshot.actions;
* Copy Rv Link in Gallery
* Made gui.actions a package, moved various file/folder commands


Qshot 3.0 beta 41
==================================================

2018-10-31

* Added Gallery sidebar
* Rv Notes (still alpha, but it works)

* Create Entities
  - Mega clean gui and reloading grid after creating done
  - Bugfixing create custom tasks. Still brokem, so disabled
  - Fixed drag drop folder to create assets

**GUI**
* Probably fixed SideBar prefs save/restore - much more happening in sidebar branch
* Fixed gallery loading on Overview page
* Hide Task sidebar date filterbox
* Fixed idiot QThread mistake
* Fixed populating user combos in TaskFilters box
* Access gui methods on `self.app.gui` - not `self.app` directly
* Show task summary for *all* loaded entities when none selected; clear rest of info panel
* Task Summary
  - Deprecate TaskSummary/Delegate start/end date display
  - Clean/deprecate a lot of TaskSummary/Delegate trash
  - Moved Task tooltip html; deleted silly tesfile in task/page/ui
* Fixed Gallery sidebar filters
  - load all when no filters selected;
  - auto-add project_id and link_type to filters.
  - Pass Page.getPageFilters() to loader for easier debug
* Pass `extraFilters` to `getSidebarFilters()` in order to inject more stuff
  that only page knows about, like step, project
* Dirty hackfix SM ShotGroup dialog
* DateBox mega refactor Version condition
* DateBox getGuiValues
* Remove `QshotWindow.bootstrap()` - all is done by `__init__` or `manage.py`
* Left/East tabs stylesheet
* Avoid pickling errors when saving prefs
* Version filter presets
* Hide sm_puppet_count, sm_passes combos

QGRID
* Disgusting condition hacking to get Renderjob query to work
* Restored `LinkItemDelegate`
* Removed `View.delayedSignal`
* Moved code for spanning multi-level groups back from scratch.py to view.py.
* Deleted stuff from qgrid/scratch.py:
 - Deleted old controller context menu debug code
 - Deleted GroupingMenuButton
 - Moved `treeViewPaintEvent` (experiments with painting on top of the whole view)
* Standalone methods for TreeView/ListView selectAll/clearSelection.
  Both emit selectionChanged signals
* Grid sort button/menu
* QGrid date columns - fixed sorting, better groping

**API/DB**
* Added status_changed_by to Assetfile
* Moved DatabaseConfig from _qshot_bootstrap.py to qshot/sql/database.py
* Database details are in one central file, so that all version of Qshot can switch db simultaneously
* Set `sys.path` for SqlAlchemy if not found (Rv)
* Allow passing project id to Steps3
* Swagger REST api demo

** Lotsa stuff**

* Refresh/reload_scripts command - also empty cached page modules
* Thunbnail cleaning
* Avoid annoying 'No handlers could be found for logger' warnings
* Log/print - optionally disable all printing when creating thumbnails
* Use local folder for thumbnails when on test db
* TimeDate
  - Started funky new timedate module
  - Pass better extra_data to RollBar; pretty uptime in minutes/seconds
  - Moved sec2str(),  seconds_to_string() from helpers.py to timedate.py
* Chop off seconds from string when more than a minute or whatev

* Deleted/deprecated a lot of old horror:
  - Deleted Dragon stuff from (2015.07), reader_deprecated.py from Dec 2016
  - Old Qt crap
  - Disgusting old checkbox combos/completers from 2015
  - Outdated TearoffWidget code
  - tabtab completer.py - completely broken
  - ugly_old_completerCombo.py and GOOD RIDDANCE
  - old seq combo (probably leftover from Qshot 1)
  - A lot of Qgrid trash - was deprecated in May 2016
  - Moved prettydate.py > qgrid2/formatters.py
  - thumbnail maintenance trash, etc
   `api._check_records(records)` - deprecated 2015
   `api.find_shots_by_task(entity_type, shot_query, task_filters)` - deprecated 2015
   `api.create_tasks(...)` - 2015
   `api.save_task(...)` - 2015
* Moved stuff
  - Clean gui/main.py
  - Copied `core.application.Gui dialogs` to qt/widgets/dialogs.py
  - Moved Qt/splashscreen stuff from `_qshot_bootstrap` to `_init_qt`
  - Moved `api.task.get_linked_entity` > `api.note._get_linked_task_entity`
  - Moved `get_user_task_count_by_step`, `get_users_per_step` from `api.task` to `api.request`

Qshot 3.0 beta 40
==================================================

**Custom Columns**
  * Add custom columns to Shot columnConfig
  * Added PropertySchemaCache
  * Inject properties into EntityList
  * Filter PropertySchema page by text in columns
  * Filter PropertySchemas by project
  * Insert extra projects in ProjectMenu (All hack for PropertySchema page)
  * PropertySchema page
  * Started api.properties
  * Create CustomColumn dialog
  * Shot page Asset properties (cloth_sim)
  * Add custom columns from QGrid rightclick

**Gui**
  * Create Asset dialog - mega clean & bugfix
  * Replace ClearableLineEdit with FunkyLineEdit; fix signals
  * Deleted searchField.py - almost same as FunkyLineEdit
  * Fixed Shot/Render tab (delegate colors)
  * Trying out callbacks and stuff on App when setting column values
  * Setting App on TagEditor and its completers (ugly)
  * Save/Restore prefs bugfixes
  * Separate action for creating entities
  * Qt widgets cleaning
  * Show Qload in Qshot's asset page subtabs
  * OmniBar:
	- Highlight search text in completer popup
	- Asset OmniBar - use 'char', 'prop' etc at start of search text to limit
	  results to given asset type
	- Fixed VERY annoying problems with resetting completer's QListView selection.
	- Fixed signals, focus - selecting contents on click. Remove delayedSignal
	- Solved issue with lineEdit not updating in time after completion
	- makeDroppable()  - moved dragdrop Qt methods inside function
  * Login: Use os name ONLY, not shortname or anything stupid like that
  * Disable tank.debug.monitor_qobject_lifetime (failing in Nuke)


**QLoad/Maya**
  * QLOAD CRASHING
    - Don't select first row when loading fileList - causes lots of crashing
    - Some crashing ppears to be caused by `projectfile.Page.pageLoadFiles`,
	  and getting wrong datatype on TreeItems...
  * Stupid SnapShot dialog Ok button keeps failing.
  * QShot in Maya: Use Qload app for Maya open/ref/import commands when right
    clicking files in Explorer inside Maya.
    Disabled QtCore.QMetaObject.connectSlotsByName in ui file
  * Compare to PROJECTNAME env var when resolving Maya path to project
  * Refactored seq_from_path(); added resolve_projectname() - raises if Maya
    scene is not in anim/light folder or projectdir does not match env var PROJECTNAME
  * is_referenced_in_hostapp() accepts a vanilla filepath as argument
  * Disabled saving Activity entries when referencing
  * Running outside Maya (for debugging)
  * Context/filepath passing stupidity
  * Context.paths2 - using assetpath2
  * Merge from Pyside/Maya branch - (90c6419d0a1c80c6728901eee24f0c89f4613b47)
  * Pass sourceData to loadSnapshotList(), not just file path
  * Always enable Update Thumbnail command - show sensible error when file not
	registered in db
  * Running outside Maya (for debugging)
  * Thumbnail/Snapshot timing

**Api/Sql**
  * Clean api.create functions
  * api.find() - map_entity; api._gui_find()
  * Renamed find functions (shot. gallery, project)
  * New EnityCache class, inherited by AssetCache, SequenceCache, ShotCache
  * Renamed api.create() functions
  * Checking for NO_EVENTS was added August 2018, and is TOTALLY wrong! Bad Bad Bad!
  * set_column_value() uses batch_update2()
  * Deleted api/config2.py
  * Cleanup return values from `_update_declarative`() + unit test
  * `_set_record_value`() - function for setting value on SqlAlchemy record
  * Hackfix validating value when creating event (set listener is called BEFORE validator)
  * EntityCache - accept only ids as argument; add project even when project_id not passed
  * Disable Shot.has_dialogue (need this as a custom column on kutoppen)
  * Asset text_search: Only search code. No string length limit
  * Filter by *any* and *none* operators are broken - removing from gui

**Qgrid**
  * Thumbnail fixes
  	  - instaLoadThumbnails - disable threaded loading in subtabs
  	  - Restored old slow FilmStrip loading
  * Cleanup gridConfig
  * Extracted Qgrid menu's grouping commands to separate function
  * Passing gridConfig to Columns menu. Throwing signals around all over the place
  * Merged methods and signals for showing/hiding columns into one
  * Disable QGrid restoreDefaults
  * Allow passing data to grid Controller when initing
  * Bugfix `_selectedOnMousePress` (I hope)
  * Save to custom columns
  * QGrid double tall header
  * injectDataIntoRows - adding extra data (or overrides) to Grid rows
  * InstaClick checkboxes (tm)
  * Act immediately when clicking checkboxes, rather than waiting for second click
  * Removed failed attempt at parenting the editor to the view instead of the editor
    widget, so that it can be bigger than the cell.
  * Removed redundant get_nicename() methods
  * Moved TagDelegate.createEditor() from scratch back to class
  * Don't show editor on tag column (ShotList.assets) when editable is False

**Unit Testing/Debug**
  * Added setup_test_environment()
  * Fixed setting LoggedInUser while running unittests
  * RollBar cleanup
    - Deprecating (?) report_errors decorator
    - report_exception() and report_message() can use ErrorLogger or rollbar directly
    - Context swallows exceptions

**Shit and Shat**
  * Renamed methods - page, currentPage, setPage, setProject;
	methods on PageLoader/PageManager
  * Rvio - pass env vars via Qube in order to set conversion flags
  * MovieDrop refactor mess
  * Added export_entities
  * Renamed apps.print_list > export_data; Renamed qshot_dump.py > export_tasks.py
  * Restored asset properties panel on Shot page
  * Create Asset/Task cleaning
  * Clunky csv importer (Sabel vfx assets)
  * Shot asset properties panel
  * Swallow/report pickle errors on activities
  * When seq tasks have statuses fin apr omt wtg rdy, set seq status to paused
  * Avoid recursion errors on sdict.__repr__()
  * RVIO REFACTOR - pass env vars via Qube in order to set conversion flags

2.7.4
=============
October 12 2018
* Fixed load versions by step
* Hide Version comment & errors columns
* Limit date search to selected playback step when it isn't Date
* strftime - 59, not 99, you eeediot
* Database details are in one central file, so that all version of Qshot can
  switch db simultaneously (not fully supported yet)
* Filter shots by Version date
* Fixed a bug that made Qshot sometimes select the wrong version when playback
  set to By Date (versions weren't sorted by date)
* Bugfix adding NEW tags with dialog
* Version/Gallery tags (playlist hack)
* Try to reload tag widgets after tags added. Kind'a buggy
* QGrid date columns - fixed sorting, better groping
* Grid SortButton hack
* Grid sort button/menu
2.7.3/3.0 beta 40
=============
 October 2018

**ShotList versions**
  * Mega upgrade to `add_master_version_to_shot()`
  * Select versions more intelligently
  * Exclude a few steps we don't want to show by default when showing by date
  * (vfx, assetsim, etc)
  * Massive cleanup & Upgrade
  * Toggle showing other steps
  * Paint transparent thumbnail/text on versions with other steps (HACK!!)
  * Paint gray text on versions with other steps
  * Search for versions - Added support for AssetSim step

**ImSeq**
  * MovieDrop cleanup
  * Deleted qpath/imseq2.py - __init__ takes more arguments, but looks like it
    is all unfinished, and it's older than the new imseq_fastwalk.py anyway

**Stuff**
  * Funky new dbconfig system
  * Removed toggle between imseq and imseq_fast - only use imseq_fast
  * Moved scan_versions_command() from versions/scan_folders_command4.py to apps/footage/scan_footage.py
  * Downported RAISE_HELL(), deleted fuckface(), cleanup swallow() and add stacktrace
  * Config cleaning
  * Fixed Nuke for Solan3/Nuke 10
  * Fixed setting focus on correct AssetBox after saving (Sylvia)
  * Added *Time of Day* to Sabeltann

3.0-beta39
==================================================

* **ShotForm asset boxes**
  - Improved adding assets to shots
  - Drag'n drop
  - Separate boxes for Fx, Vehicles, SetDress
* **Gui**
  - Bugfix attachment icons
  - Separate action for creating entities - disabled most in gui
  - Simplified Candidate page right tabs config
  - Enable RollBar when launching Qshot pyw
  - Always show wtg icon in Task Summary
  - Start implementing gui callbacks for thumbnail commands
* **Api/database**
  - Set Duration/RemainingWork to 0 on tasks with negative remaining values in Qshot
  - Optionally only use entity hashes for extract/serialize
  - Separate script to create db
  - Improve casting fetched relatives to EntityList
  - Maintenance scripts work on Sabeltann
* **Page loading**
  - show_all_when_no_filters
  - Do return text search if that is the only filter
  - Hacky getting selected entities
  - Avoid errors on empty conditions - just ignore them (user page query w Long Gone off)
  - Set extra data on versions with reader, not grid loader (project, path_roxy, etc)
  - Better thumbnail getting
* **Scheduling**
  - Syncing MsProject/Qshot kind'a works (Sabeltann)
  - Disabled verifying values after setting them in MsProject. Way too slow
  - Sync Tripletex Sabeltann seqs/shots
  - Task dependencies; set predecessors in MsProject
  - Started implementing App.prefrences for MsSync. Will have to wait
* **LoggedInUser**
  - Clear record from LoggedInUser when replacing session
  - Only use User.name_os for determining Login user + Birtles fix
* **AssetPath**
  - Refactoring Asset.path_roor/ref - don't set anything as long as value is default
  - Added assetpath relative_path(), expand()
* **QGrid**
  - Fix, cleanup sort groups. Use groupSortValue as set by dataSetter method
  - Re-enabled TreeView._mousePressEvent()
* **QGrid DragDrop mega refactor:**
  - Clean `_setMimeData()`
  - Stack thumbnails in preview image when dragging multiple rows
  - Removed a lot of filthy hacks to drag'n drop assets into Maya.
  - receiveDrop cleaning
  - Drag assets to shots
  - `_DragDropMixin` cleanup
  - Removed `_dragEnterEvent`, `_dragMoveEvent` -
    added simpler `_dragEvent` & `_dragAcceptable`
* **Misc:**
  - Send error report when using `App.show_error()`, `show_traceback()`
  - Mail bugfix - note data doesnt always contain project, so use projectname
  - Rvio submit bugfixes (goddamn Avid codec)

**2.7.2**
========================
August 28, 2018

**New features**
  - Right click to copy RvLink
  - Bugfixed Task History and Editorial History windows
  - Mega improved eporting Assets/Seq/Shot to Excel and Csv
  - Show sticky seqnotes on shots
  - Show task statistics in Activity/Info panel
  - Only use User.name_os for determining Login user

**Gui**
  - Qtray Maya/Houdini update
  - Upgrade QtAwesome
  - Priority delegate colors
  - Hacky selectedEntities() method that works with both grid and toolbar buttons
  - Copy text button in AngryUnicorn error dialog
  - Fixed setting status on Gallery items from the viewer window
  - Shot folder menus
  - Cleanup Animatic menuItems in Editorial Folder menu
  - Only show notes & activity in Info panel when just ONE entity selected

**ShotForm**
  - load/save assets works
  - Show CreateAsset dialog when adding new assets in ShotForm - works relatively  well
  - AssetBox fixes
  - Moved titsEdtor.py > shotform_assetboxes.py
  - Copy/paste buttons on all asset boxes in ShotForm

**Note Attachments**
  - Show annotated thumbnail in Attachment box
  - Open GalleryFile/Version in viewer/Rv from Note attachment widget
  - Cleanup LinkedVersionButton signals - pass scribble/revert/remove
    attachment to App.attachments
  - Cleanup painting tool icons
  - EventLog entries failing when values being changed are >2048 chars (Note.attachments)

**Stuff**
  - Seq/Shot/Asset priority
  - Backported normpath(), relative_path(), ap2_default_files2() from 3.0
  - Disable default Qshot logging - enable in Qtray

**3.0-beta38**
==================================================

  * **MsProjectSync**
    - Updating MsProjectSync for Sabeltann
    - Double rows for column names and values
    - Edit in Photoshop, save back to Qshot.
    - Moved Note widgets code to subpackage
  * **Schedule**
    - Sync Tripletex seq/shot data on Sabeltann
    - Added Sabeltann seqs to TaskStatus window
    - Disabled Sylvia's hack
  * **Api**
    - Starting Shot properties/ShotData
    - Started new m2m join query system
    - Separate function for relational conditions
    - Use sqh.setup_one_to_many(), not writing explicit relations
    - Set extra data on versions with reader, not grid loader (project, path_roxy, etc)
  * **Misc**
    - App save project setting; restore previous project in QLoad
    - Separate execute_raw method with no magic
    - Manual merge from PySide branch
    - Thumbnail paste/screengrab/crop buigfixes & streamlining
    - Moved note widgets to subfolder
    - Show commandline preview in batch movie submit gui
    - Cleaning/bugfixing Note page query
    - Fix QtGrid sort groups

**Maya/PySide branch**
==================================================

**3.0-PySide2-beta12** - 2018-09-12

* Load assets into scene based on Qshot assignments
* Qload
  - QLoad simple api
  - Context.paths2 - using assetpath2 (backported from Qshot3)
  - Improve running Qload outside Maya (for debugging)
  - Made is_referenced_in_hostapp() accept a vanilla filepath as argument
* Refactored seq_from_path(); added resolve_projectname()
* Raise if Maya scene is not in anim/light folder or projectdir does not
  match envvar PROJECTNAME
* Funky new TextDialog
* Works with Qscripts 2.2.2

**3.0-PySide2-beta11**

* Snapshot/thumbnail timing
* Strange/idiotic bugs made QCut fail
* Fixed stupid Create Thumbnail bug
* Pass sourceData to loadSnapshotList(), not just file path
* Fixed stupid bug that stopped QLoad snapshot list from loading
* Always enable Update Thumbnail command - show sensible error when file not registered in db

**3.0-PySide2-beta10**
* Added afterShotChanged command - calls qcache.applyCache when switching shots
* Updated QCut for Sabeltann
* More logging
* Works with Qscripts 2.2.1
* Fixed stupid bug that stopped QLoad snapshot list from loading

3.0-beta37
==================================================

**3.0-beta37b (July 3)**
  * Placeholder Nuke module for standalone debugging
  * Fixed saving prefs on Project Sidebar
  * Fixed submitting DNxHR job to Rvio
  * Fixed the Computer page
  * Set height on listWidget, not box
  * Save sidebar prefs with the rest, not separately
  * Pass desc/asc to QuerySet.order_by

**3.0-beta37b (June 21)**
  * Show text on HtmlBoxDelegate when no thumbnail (display placeholder)
  * Restore pixmap threading on startup (don't use saved prefs)
  * Fixed grouping when switching grid/box view
  * Repaired dropping images to Gallery; Shot Details panel

**3.0-beta37 (June 18)**
  * Don't include shots with status Omit when calculating total length and shot count
  * Added render_explorer_panel.py - filebrowser in Render page
  * Fixed sending Note emails
  * Fixed Qgrid sorting of groups
  * Coverage
  * Task sidebar load - cleanup & tests
  * API:
    - Start of major Query refactor
    - Deprecated lots of arguments to api.Query, lots of old methods
    - JOIN_OPERATOR constant
    - Unit Tests
    - Create current user (qshot.LoggedInUser) so that tests running with an
      empty SqLite db won't fail
  * Editorial
    - Visitors
    - Imported first bunch of Sabeltann sequences
    - Updated export audio, save activity, for Sabeltann
    - Qcut Sabeltann - each shot starts on frame 1000++
  * Tripletex Sabeltann fixing:
    - Better filters for Sylvia
    - Case INSeNsItIvE Tripletex comment parsing
    - Imported Sabeltann bid days from csv
  * Gallery:
    - Fixed refresh_thumbnail() on Galleryfiles
    - Bugfix on loading new Assetfiles into grid after they've been added
  QGrid imports cleanup
    - Deprecated NEW_STYLE_STATUSES (old progressbar hack)
    - Cleanup IconTextDelegate, ImageDelegate, CheckBoxDelegate - some overlap between these
    - Deleted duplicate delegates> CurrentStepDelegate, IconColumn, ImageDelegate, VersionMasterDelegate, ProjectDelegate, NoteIconCell
    - Grid.updateRows() use new style DisplayData.updateRows()
  * Misc
    - Deleted CurrentStep contexmenu - steps is set automatically and menu wasn't working anyway
    - Streamline Set, Status, Link columns, context menus
    - StatusColumn pass project/entity type to get statuses
    - Take sidebar has no sidebarSettings() method. Ignore and build page anyway
    - Note summary unicode errors (æøå in author name)
    - PlaybackSettingsMenu was missing setValue() method

**2.7.1**
========================
2018-06-27
* Fixed toggling GalleryViewer fullscreen
* Sylvia's hack
* Cleanup TaskSummaryDelegate
* Make new Maya startup system default in Qlaunch
* Subfolders in new Maya menu
* Sync TaskStatus selection with Asset page
* Assign other asset types on Sabeltann (vehicle, vfx)
* Fixed bug that would make Qshot load ALL tasks when hitting Reload button
  in a Task tab on Asset and Shot pages

3.0-beta36
==================================================
**3.0-beta36g (June 14)**
* Tripletex fixes - importing Sabeltann design

**3.0-beta36f (June 5)**
* Synced with Qshot 2.7e
* Restored project validator - was failing to set projectname on records
* Improving editorial import - cleanup, refactor and logging - visitor class
* Hacky Qube page demo stuff

**3.0-beta36e (June 4)**
* Fixed Gallery load issues (was showing all images for whole project, rather than selected asset)
* Fixed scrubbing filmstrips in thumbnail view
* Fixed 'Related Images' and 'Related Tasks' on Gallery page
* Simplified restart warning thread
* Moved playback settings to app.preferences
* Deprecated page urls, paste page link, page history, link buttons, stop motion QuickFilters
* SideBar:
  * Fixed save/restore tags filterbox settings
  * Apply box settings immediately instead of waiting for showEvent
  * Clean getting sidebar filters
  * Use project_id, not projectname, in task conditions
* Qgrid
  * Mega simplified updating tasks in grid; works with new RowData system;
    renamed method injectTasksAfterSave > updateChildTasks
  * Insane thumbnail load improvement with model.dataChanged instead of layoutChanged.
    But view.getVisibleIndexes() doesnt work all that well with grouping.
    And still a bunch of update issues. (Thumbnails not working in WingIDE)
  * Fix updating FilmStrip in ListView (emit dataChanged)
  * Fixed bug on subtabs visibleTabs() - was returning Note panel when empty
  * Some cleaning of progressive loadVersions()
  * Updated qgrid demos
  * Use grid.data.sourceData for grid/page.sourceData (gridRows18/ENTITY_LIST2)
  * Updated injectColumn2017() to work with new system; deprecated most of it
* Don't redirect printing to logger by default. Suddenly started crashing Qshot on startup
* TripleRow cleanup, testing

**3.0-beta36d (May 30)**
* Fixed height of Explorer panel

**3.0-beta36c (May 29)**
* Fixed clearing task users
* Repaired Qube page
* A lot of Note page display fixes
* Fixed setting task status from Gallery
* Added option to export movies at 25 fps (add tag with text fps:25 to shot)


**2.7**
========================

Qshot 2.7 is a mega major update, with a redesigned Note panel, VLC support, Gallery
improvements and a lot of stuff all over the place.

* Simplified and improved design of the Note panel
* Write notes on versions and gallery items
* Funky VLC playback for each shot
* Play Quicktime movies in Gallery
* Open the Gallery Viewer in a separate window
* BigTime improvements to the screengrab system
* Paste images to notes, gallery and thumbnails on assets.
* Show Gallery images as floating panels that can be moved anywhere
* Added a crop tool for thumbnails
*
**2.7g** - 2018-06-05
* Fixed Refresh Thumbnail command on Gallery files
* Don't include shots with status Omit when calculating total length and shot count
* Deprecated Page.get_info() - functionality has been moved to info.StatusBarInfo
* Cleanup project menu

**2.7f** - 2018-06-05
* Repaired Playback Settings menu
* Disabled 'Merge with currently playing' in Playback settings menu
* Removed Qshot 2.7 beta. It's the official version now
* Hide sizeGrip and scrollbar in QLaunch popup

**2.7d** - 2018-05-29
* Update Nuke open commands, fix for Solan

**2.7b** - 2018-05-22

* Don't show Notes/Activity on Project page
* Fixed years in Project page (filterbox & combo)
* Fix/cleanup setting task status from Gallery


**3.0-beta36** (2018-05-25)
========================

* A lot of bugfixes on adding gallery items
* BugFix dragdrop to Gallery
* Add/remove/update rows; inject thumbnails
* Mega simplify qgrid.data
  - Use original sourcedata dict for each row.
  - Use RowData class for source data - not just dict or sdict.
  - Renamed attrs for sourceData, columnConfig, cachedAttributes, gridRows; added qgrid demos
  - Made getRowData() a method on qgrid.RowData - no longer standalone function. Various cleaning
* QGRID: Add/remove/update rows, thumbnails.

**3.0-beta35-36** (2018-05)

* Screengrab and paste/grab thumbnail bug fixes
* Improved screengrab functionality; aspect ratio
* Gallery menu cleaning
* Simplified qgrid.DisplayData.rows
  Use RowData class for source data - not just dict or sdict.


3.0-PySide2-beta9
========================

* Fix playblasting to correct project folder
* QLoad 2.2.2:
  - Constants
  - Fixed actions enable state
  - Added fur, cloth, mockup to Sabeltann; setdress on Kutoppen
  - Only show actual task steps for each project
  - Fixed that referencing MB file bug that was driving everyone crazy
    (don't default to rig.mb)
  - Right click to reload assetList
* Fix playblasting to correct project folder (use PROJECTDIR env var)
* Copied Sabel and Kutoppen step/status config from 2.6
* assetpath
  - Return paths only for the steps that actually exist on project
  - Support any step, not just those for which methods exist
  - texture/_default/v001 folder

3.0-PySide2-beta8
* Try/except import Qt to figure out which version to use
* Use projectpaths.create_files() when creating Maya files, and create default dirs as well

3.0-PySide2-beta4
NEW QLOAD/SNAPSHOT

==================================================

3.0-beta30

 2017-09-22:
   * Merged 2.6.8 final, 2.6.9
     - Shot Sidebar refactor
     - Create subshots
     - Auto denoise
   * Merged app and PySide branches:


3.0-beta29
Mega much stuff. Started releasing August 2017

3.0-beta27
Nuke Knerten qread
A lot of cleaning and task sidebar improvements

3.0-beta26c
 * Nuke knerten replace denoise
 * Task Sidebar save/restore settings works

3.0-beta26
* Published to all. Nuke template



**2018-05-22** - 2.7 official release

2.6.13
=============

April 2018

* Updated and improved Qube filter.
* Qube and Qshot are synced every five minutes, so Render tab is almost up to date.
* Added a new Render page, which shows all Qube jobs, with some extra Qshot magic thrown in
* Improved the Render tab on the Shot pages.


2.6.12
=============

April 2018

* Improved creation of default files and folders in Qshot and QLoad.
* Create the texture folder along with model.
* Create an output folder when creating default folders for Look and Model.
* Open in Maya command will launch the dev file in Maya with the correct QScripts
  and project environment settings, as when you start Maya from QLaunch.
* The values in the TaskStatus window now reflect the expected number of shots and
  expected length of the movie.


2.6.11
=============

**2.6.11 d-c** 2018-01-19:
* Added Preview step to Kutoppen
* Added 'properties' column to Project (tags)
* Use qshot_3_0_pyside2, not old beta, for Eport Mov and Seq Thumbnails
* Randi bugfix (Task History)
* QLaucnh Qshot menu: Added 2.7 to menu; added icons, cleaned
* Reverse sidebar_seqlist Production Order sorting


**2.6.11b** 2018-01-12:
SeqList FilterBox sorting, Qtray tweaks

* Fixed File Explorer on Solan.
* 2.6.11 - Menu commands to copy Nuke file/folder paths to clipboard
* Kutoppen Qube cache
* 2.6.11 - Downported 2.7 logging (loglevel 'IMPORTANT')
* Downported LogView, error_reporting.py
* Moved scripts folder again
* ShotSidebar: Shot Data box on Kutoppen (tags only)
* TaskStatus:
  - Updated for Kutoppen
  - Logging, cleaning
  - How to calculate values over time when number of shots change from one week to another
* Nuke:
  - nukefile: Get Nuke version
- resubmit_comp_render
- nuke_filecommands - adapted from sm versions. Comp Folder and Nuke commands
- Backported Qshot 3 submit Nuke to Qube - updated to work with submits from Qshot

2.6.10 fixes:

* Added Vfx Sim task to Solan
* Task summary: Dirty red on final/overdue tasks
* Scan versions:
  - set name on cache_anim versions (hack)
  - cache_anim output folder hack
  - deprecated find_versiondirs()
  - added dirname_match argument
  - logging

* Better message when drives not connected
* Added new seconds_to_string() - old sec2str()got completely wrong results on microseconds
* Rv dont die when 'audio_offset_seconds' is missing
* PUBLISH 2.6.10c - fixed grouping bug with task/artist,status
* PUBLISH 2.6.10b (fix loginButton width)
* Username stupidity - hacky fix for multiple users with same first name
* Rv: Hack fix always play original framerange with animatic movie files
* SM: Auto-set Take status: Better feedback, skip Omit


2.6.10
=============

NEW CANDIDATE PAGE!
 * Much improved form widget
 * Improved TagEditor

 PROJECTPATHS
* Scan render versions on Kutoppen works with output folder system
* Updated projectpaths_template to work with the new output folder system.
  Added projectpaths/projectpaths_template_old.py - for use with older movies (Knutsen, Elias)
* ProjectPaths: Deprecated/deleted old stuff

* THUMBNAIL JSON REFACTOR:
  - Completely replace thumbnail on Assetfile and Version
  - Doing sync to new Thumbnail table
  - Replaced all sql._base.extract_thumbnail() with qshot._etract_thumbnail()
  - Replace calls to sql._base.extract_thumbnail() with qshot._extract_thumbnail()
  - SQL: Added Thumbnail_mixin class to all tables
         Added Thumbnail table
         Added _thumbnail2 column to all relevant tables

* STOP MOTION
  - Dont die if needs_conform() fails
  - Disable dirs_equal() on move jobs
  - Show camera, dop, lens, aprerture etc correctly in Take FilterBoxes
  - SUBSHOTS: Very hacky custom search
  - INDENTATION ERROR - completely ruined it for Carlos
  - Fixed ShotDetails clear-grid bug
  - GeoTrack path

* CONFIG
  - Start new qshot.config folder
  - Moved details_config to subfolder
  - Moving qshot._config (old package) to qshot.config.devoptions
    TEXT_SEARCH_DELAY, OMINIBAR_SHOTSEARCH, RV_FULLSCREEN etc
  - CONFIG default_projects
  - drives.feature etc - replaced all global FEATURE, COMMERCIAL, etc

* API: Funky new GigaCache class - get column values for lists etc in one standardized way
* Change Nuke Bat path
* Dont die when trying to group on none-existing column. Port to Qgrid 2
* SQL: Session - moved trash and test functions to _session_trash.py
* qtwidgets.Label - pass text or value
* 2.6.9 NOTE:
  - Don't limit text length on email comment (Eva request)
  - Add current user to list of recipients (Are request)
* Moved and repaired qshot_command.py - deleted gui/MAIN.bat
* Separated VERSION.txt and CHANGELOG.txt. Fixed setting qshot.__version__
* Moved kill_pyc, touch, touch_all, obfuscate to scripts/debug
* Strip PNG profiles
* Added some debug helper scripts - strip_png_profile.py, find_unused_py.py


*September 2017*


2.6.9 beta 8

 * Moved details_config to subfolder
 * Show camera, dop, lens, aperture etc correctly in Take FilterBoxes
 * SUBSHOTS: Very hacky custom search
 * Fixed GODDAMN Shot Details grid being cleared; GeoTrack path
 * INDENTATION ERROR - completely ruined it for Carlos
 * Fixed ShotDetails clear-grid bug
 * Improving prettydate yet again, merging 2x and 3x
 * SQL Added Take.oldest_frame
 * Remove setting Shot.shoot_week. It hasn't been used so far on Solan 3, and is COMPLETELY wrong since we've been using the Hakkebakke week numbers! Solan 3 just follows the normal week numbering of 2017
 * ShotPage: Restored shoot_week, shoot_started, shoot_finished columns
 * Rv: Fixed fps bug
 * Fixed Rv matte option
 * Note: Don't limit text length on email comment (Eva request)
         Add current user to list of recipients (Are request)
 * Moved and repaired qshot_command.py - deleted gui/MAIN.bat
 * Moved kill_pyc, touch, touch_all, obfuscate to scripts/debug
 * Separated VERSION.txt and CHANGELOG.txt. Fixed setting qshot.__version__



**Shot Sidebar refactor (3.0 compat):**
  - checkBox combo in Shotdata filters box (alvaro request)
  - sidebar_filters_compat._Box_FilterRows__getClearableComboFilters
  - Removed api.query_condition
  - sidebar_filters_compat.Box_SmShotData__getCondition
  -  MultiChoice filtering (filter refactor $2017-07-11-multiChoiceCombo
     in ShootData box)

**Create subshots**
  - Refactoring to support extra character in shot names
  - model parent/child works (kind'a)
  - improved api duplicate_shot()
  - show parent/child shots in gui
  -
**SM**
  - Auto denoise when completing shoot tasks (Alvaro request)
  - Solan scan footage fixes - avoid '_5k' in all denoise version names
  - Submit denoise with custom templates (clipping)

 **Misc**
* Moved some classes to gui.columns (3.0 compat):
  `AssetPathMenu, AssetPathCell, SecondsCell, EditSummaryCell, AssetCheckBoxDelegate,
  TimeCodeColumn, TimeCodeDelegate, TimeCodeCell`
* `reader_compat.load_takes()`
* Disable header `_setMemoryInfo()`
* Some random color cleaning and debug printing
* Clean imports - config_tasks
* Thumbnail path: Use test folder when running test db
* Repaired MovieDrop again
* RV play neighbours (alvaro request) - api.shot.get_neighbours()
* Unittest sql schema
* Added api.query_custom.py - moved/renamed m2m_query_hack() > filter_shots_by_assets()


2.6.8
=============
*May-July 2017*
*Used on Elias, Solan3, Knerten4, beginning of Kutoppen*

**NEW FEATURES**
 * Show anim comments in Rv - pass entity metadata in session
 * Qube Hammer (retry denoise jobs)
 * Mega Giga Qube improvements
 * QUBE: Giga refactor qube_jobinfo; added qube_cache
 * Split Shot gui
 * Knerten denoise
 * Denoise use Nuke 9 v9
 * Goddamn xsheets
 * Solan Nuke - update to new nuke3 folder, add Nuke 11

**SM**
 * Added Solan3 geotrack task step
 * Show Rv Comments column (sm_anim)
 * RV - backported Play Neighbors to 2.6.8
 * fixed Import Take
 * DragonFrame - export audio/xsheet finetuning
 * DragonFrame paths - cleanup get_db_audio()
   use .test folder for audio and xsheet if usingtest database
 * Solan3 vfx3d task* Carlos thumbnail bugfixes & cleaning; removed shotgroup
 * Adding Solan sm_custom_light - also to Carlos' window
 * Grini task status fixes
 * RV: Fixed matte/raw playback on Solan

**GUI**
 * signal_command 'reloadPage'
 * QGRID stupid selectRowsByKey() doesn't work on group children
 * 2.6.8 FuckDolly.setValue - allow none-standard version layer names
 * GUI header Qvisten/Kutoppen logo
 * Restore HieroPlayer/NukeStudio to QLaunch
 * Switch QLaunch to new Nuke version
 * Contextmenu avoid death when projectpaths fail
 * Shots folders menu - open ass
 * Version menu - Open Ass Folder command
 * Version sidebar - collapse bg layers
 * Render grid added Frames Done, Week, Submitted, Completed, Started
 * Render grid rewrite loading

**FIXES**
 * Scan folder> Stupid hack on extract_render_passes()
 * Fixed purge frames (oops)
 * Eva domain bugfix
 * Fixed App.report_exception()
 * Added qshot.fuckface() function for debugging

**API**
* api.resolve_entities_by_id() - quick hack
 * API movie refactor
 * sql.helpers.execute() - restore precommit option

**RV**
* submit_rvio_batch - updated to work with Knerten image sequences
* Repaired MovieDrop again

**QUBE**
  * Render page load - exclude deleted jobs
  * Render page: Open folder, play in Rv commands
  * Added render priority column (fuckit, use tags for render priority)
  * RenderTask Waiting status
  * Purge frames/water
  * Qube denoise reservations
  * Added Qube statuses on render tasks

**NUKE**
  * Elias drag drop readNodes to Nuke - Solan/Knerten fixes
  * Stupid cocksuker Nuke submit problems
  * Synced qube Nuke submit w 3.0 stable

**KUTOPPEN**
* Kutoppen Seq tasks; added Editorial step to shot task
* Kutoppen animatic playback

**MISC**
 * Changed step/status defaults; Redo task status on Elias; On Hold status
 * Added Reel column to Elias
 * Make shot task default layout, block, anim, cache_anim, light, render, comp
 * lib.error_handling fixes - mail not working
 * API query_condition.do_custom_search() for Qube renders
 * Note email error handling (not working)
 * Shot page: Added status changed/changed by columns
 * Shot page: Added Qube search filters
 * Seq statuses - applying on Knerten/Solan
 * Changed Task status shortcut filters in combo

2.6.6 - 2.6.7
=============

**TASKSTATUS MEGA GIGANTIC UPGRADE!!!**
Too much to mention. Giga rewrite of entire thing - snapshots, Elias render

**ACTIVITY**
  - Show to all users
  - Enabled on more pages
  - Added Dragon Sequence activity entries
  - Qthread load

* API
  - Refactor playable steps - separate config for Knerten
  - qshot._Constants (FPS_24m FPS_25 etc)
  - set_sequence_prefix bugfix

* KNERTEN
  - Knerten page
  - Hacky Knerten ShotForm, Take columns in shotlist (sm_notes, sm_passes, etc)
  - Hacky Knerten audio fix
  - Playback fixes; extracted _fetch_version_data() function

* RV -
  - Works with notes - passes metadata in session
  - session - dont set sRGB2linear
  - Playback: Added skip_omit option
  - Submit solan3 animatic quicktimes
  - 24/25 fps fixes
  - MovieDrop - some fixes and refactor
    scan and on_found_imseq moved to App. Works
    MediaInfo: Extract milliseconds (movies less than 1 sec)
    Repaired ui file; added Export Movie/ImSeq options
    Separate App
  - Restore SM stuff for Rv - matte, play raw
  - qshot_playlist - cleaning, moved shots code into function, removed old Odd quicktime hack

* COMPAT - Moved doGroupColSummary from shame to compat
* COMPAT - Shot SideBar, moved _getClearableComboFilters() Box_SmShotData__getCondition() _m2m_query_hack() _Box_FilterRows__getClearableComboFilters()   Box_SmShotData__getClearableComboFilters()
* COMPAT Asset path cell
* COMPAT Shot toolbar - extracted EntityCommandsMenu
* COMPAT: Moved grid drag/drop methods to _compat/qgrid_dragdrop.py; moved _compat.py to _compat/__init__.py
* ELIAS - Add cache_anim to ELIAS seq tasks
* ELIAS - ELIAS statuses
* ELIAS - Probably fixed ELIAS shot page filter by asset
* ELIAS - TaskStatus fixes - auto ignore some ELIAS seqs
* GALLERY - Asset files meta maintenance rectoring. Not wukte working with files, since weve changed that
* GALLERY - FILMSTRIP: fix delegate so painting Quicktime filmkstrip works on Assetfile
* GALLERY - FILMSTRIP: movie - much refactor and fix, still some issues
* GUI - AssetContextMenu set empty string, not NULL when clearing
* GUI - Bug report - show QDialog, not popup
* GUI - Fine tuning toolbar buttons (folder button; tried adding label to column/grouping)
* GUI - Fixed ShotGroup load button; shotgroups on Knerten
* GUI - Fixed tags on Take page; Take editorial column colors
* GUI - Make NEW_TASK_STYLE the default
* GUI - Movie page fixes - show date correctly
* GUI - Old projects in ProjectMenu (solan odd hakkebakke)
* GUI - Paste tags
* GUI - Qtray use new TaskStatus
* GUI - Render tab> Tried adding Qube plugins - failed. Made it nice instead
* GUI - Repaired Shot SeqListBox - sorting by status; solan3 fixes
* GUI - Restart check thread was running every 1 second
* GUI - Scale splashscreen
* GUI - Separate TimeCode columns; better shot/editorial column menu
* GUI - Shot Details on Knerten. HAcky refactor - moved hasMainTabs() to config.gui
* GUI - Show 'Status changed by' in task tooltips. Doesnt work everywhere
* GUI - Show ACTIVITY panel to everyone
* GUI - Ugly hack to insert tabs w webkit on Task page. Webpage didnt work anyway
* GUI GRID - Always call App.validator when setting values, although its only used on Asset.code now. Useless setValue validator for project_id, sequence_id etc
* GUI GRID - Both task summary versions work - bid days/worked
* GUI GRID - Qgrid: added path_2 column; columnGroups, lots of private columns
* GUI GRID - ShotColumns cleaning; put id columns in auditing group
* GUI GRID - Show custom thumbnails on Knerten take page
* GUI GRID - Starting column select gui for copying/exporting data, but that has to wait
* GUI GRID - Stupid SeqColorDelegate
* GUI GRID - Take columns in Shot page
* GUI GRID - Take tags fixed
* GUI GRID - TaskSummary - cache pens *same as 3.0, not as fast)
* GUI GRID - Version/Shot columns cleaning; use TimeCodeCell - TimeCodeDelegate editor show timecode, not framenumber. Deprecated switch timecode/framenumber (for the most part)
* GUI GRID - menu.getSelected() gets actual selection each time
* GUI GRID- Show Shot.sec_per_day on all projects
* GUI LOAD - Fixed sequence load
* GUI LOAD - Shot tasks in Sequence tab; raw query
* GUI LOAD - moved load_takes() to reader_compat.py
* GUI LOAD - reader inject refactored version path (projectpaths.version_path.get_path())
* GUI LOAD - reader2.add_master_version_to_shot() - use RAW query!
* GUI LOGVIEW - update to refactored version - uses qcode
* MISC - Frode still works at Qvisten
* MISC - deprecated stupid apps
* MISC - deprecated task_html_summary.py
* MISC - error_handling - local_args option
* PATHS - Big refactor of rename/change paths window and command - wont work with Assetfile at the moment
* PATHS - Downported api.version.get_path() to projectpaths/version_path.py
* PATHS - Explorer use refactored version path; show common ancestor on multiple selection
* PATHS - ProjectPaths: New expand_path() method for joining project root with entity base path
* PATHS - Stupid Solan/Knerten incompatibility hack (resolve c/qvisten/solan3/shooting folder correctly, including UNC path)
* PATHS: Fixed a new bug on solan3/qshot - we're getting the feed folder as argument
* QGRID - AutoCollapse groups
* QGRID - Deprecate Controller.signal_load_called
* QGRID - EditSummaryDelegate
* QGRID - Filmstrip: Fixed FilmstripButton delegate errors (has no index)
* QGRID - Fix injecting versions data in shotlist
* QGRID - Fixed auto collapse groups
* QGRID - Grid reload BUG: `_current_filters` may not be set on page if it's a subtab. It is also set on GridLoader. This caused Take subtab to load ALL takes ever!
* QGRID - Improve/refactor PathColumn
* QGRID - Model sort - avoid errors when sort value is int
* QGRID - More auditing columns
* QGRID - Moved qgrid_cells to misc_columns.py
* QGRID - QTreeView collapsed/expanded - compat.grid_onCollapse()
* QGRID - Refactoring that color horror - fixed ShotColumns.set_colors(); fontColors on cut/edit columns
* QGRID - editorial columns colors
* QGRID - grouping 2017 - Total refactor of grouping config; only use list of dicts
* QGRID - grouping 2017 - compat
* QGRID GUI - Redesigning task summary cell
* QT - Deprecated pcef
* QT: Fixed DPI issues (150% font size), more or less
* QUBE - Added Jupyter Qube statistics to QLaunch
* QUBE - Mega update Qube pandas ststistics
* QUBE - Nuke/Qube hostorder, omitgroups, job name (solan3, not hakke)
* QUBE - Olsen statistics
* QUBE - Pandas/jobinfo moved to Qshot
* QUBE - Qube pivot html page
* QUBE - RENDER TAB
* QUICKTIME - Starting MovieDrop refactor
* READER - add_master_version_to_shot - cleaning and add path_proxy/fullres
* SCAN - Stupid print bug broke scan_folders4
* SCAN - added scan_subdirs, passing renderdir args - Knerten 4 hacky
* SCAN - compare newest/oldest as strings, not dates (hack)
* SCAN - compare newest/oldest as strings, not dates (hack)
* SCAN - imseq_fast.py() use projectpaths/resolve_path - not ugly old hack shit
* SCAN - stupid Knerten hack broke the rest of the thing
* SM - Added Solan3 sequence task steps
* SM - Alvaro's vfx tags
* SM - Angel colors, time of day filter
* SM - Angel's bug on Carlos' window
* SM - Angel's width fix
* SM - Fixed stupid Beyond Compare path
* SM - Move to server/denoise appears to work
* SM - Playable steps doesnt work with Take
* SM - Sm move takes DIE on missing folder; pyCmdrange
* SM - Solan3 purge shots
* SM - Solan3 restore Shot animator/dop columns
* SM - Started reimplementing SolanAnimaticTab, but it's a waste of time
* SM - Todor's Solan playback bug (user version in/out)
* SM - Updated Nuke template paths for Solan3
* SM - Use Beyond Compare 3 if 4 not installed
* SM - Xml read error on G:/solan3/footage/q009.0/xsheets/xsheet_q009.0.dgn/xsheet_q009.0_Take_s010-0/take.xml
* SM - denoise omithosts
* SM DETAILS -  Copy/paste shot data works
* SM DETAILS -  Deprecated Shot shortname
* SM DETAILS -  Doing copy/paste shot data
* SM DETAILS -  Fixed Angel's save multiple bug
* SM DETAILS -  Paste notes
* SM DETAILS -  Stupid drag/drop copy button/label
* SM DRAGON - Cleanup/refactor export_audio() for Solan 3
* SM DRAGON - Damn Xsheet/audio export is just so FINISHED
* SM DRAGON - Export audio/xsheet on q006.
* SM DRAGON - Solan3 xsheet export seems to work
* SM DRAGON - Update paths for Solan 3
* SM DRAGON - Update take.xml template. Removed logicOut="" relayEvent=""
* SM DRAGON - Updated xsheet extract dialogue for solan3
* SM DRAGON - new get_db_audio2() - takes dragon paths as argument and exports to seq folder, not editorial
* SM GUI - Debug help text in Take menu (show whats executed)
* SM GUI - Depercated SolanAnimaticTab (almost worked in previous version)
* SM GUI - Enable Shot Details on Solan3 purgatory
* SM GUI - Fixed bug on Take menu Jump to ShotList (Shot>id no longer in use?)
* SM GUI - Hide Solan week day and week filters
* SM GUI - Show Nuke command in menu on solan3 tasks
* SM GUI - SmCuts page - more columns
* SM GUI - Vfx tag column
* SM GUI - smcuts toolbar open Solan xsheet/audio folders, not Hakkebakke
* VERSION - Update purging for ELIAS/Odd, etc
* VERSION - added tags column/filterbox
* VERSION - copy paths
* VERSIONS - Enable Wing debugging on scan_folders_command_4
* VERSIONS - Fixed drag drop versions onto shot; auto rename code based on step
* VERSIONS - Fixed open Version folder commands
* VERSIONS - Hacky fix drag drop versions
* VERSIONS - MOVE TAKE - run filecmp trees_equal()



3.0-beta23 - April 4, publish to Jonas, Arnfinn

2.6.5
========

**Hotfixes:*
* Knerten q066.0 playback fps hack
* QUICKTIME: Submit solan3 animatic quicktimes
* DRAGON: Updated xsheet extract dialogue for solan3
* Rv playback skip_omit
* set_sequence_prefix bugfix
* Add cache_anim to Elias seq tasks
* Broke the goddamn task cells - task.get('link_type') == 'Sequence'
* Unicode print error
* Solan seq editorial status
* AssetContextMenu set empty string, not NULL when clearing
* Angel's bug on Carlos' window
* Fixed open Version folder commands
* Angel's width fix
* API tetxsearch - dont forget % in LIKE queries
* Angel colors, time of day filter
* Version paths
  - Qgrid: added path_2 column; columnGroups, lots of private columns
  - Explorer use refactored version path; show common ancestor on multiple selection
  - reader inject refactored version path (projectpaths.version_path.get_path())
  - Downported api.version.get_path() to projectpaths/version_path.py
* Frode still works at Qvisten
* Old projects in ProjectMenu (solan odd hakkebakke)
* Todor's Solan playback bug (user version in/out)
* BugReport: Connect to Gmail in thread, show QDialog, not popup
* Playback whole range/handles on ALL projects; separate head/tail
* Show cache_anim task

--------------------------------------------------------------------------------

* Singleclick checkboxes
* Funky CarlosWindow - annotated thumbnails
* TinyBoard works with Solan 3 - updated weeks schedule
* Restart warning when new version
* GroupColSummary (frames, seconds, biddays, etc)
* Completely removed Quicktime support
* Added Water/AnimCache scan/playback
* Hacky add water to Exdplorer, FolderMenu

**Solan 3**
* Export_breakdown_shotlist
* Shot>Asset assignment columns (So Lu Re etc)
* AssetPage shot count per seq columns
* 'Not Puppet' filter
* Multi add to ShotCollection

**API/SQL**
* Duplicate_version() - duplicate gui
* Project._validate_code() -
  Update ``projectname`` value on all entitities linked to project being changed
* SQL added User.ms_project_name
* Days adjust works - model & Gui
* SQL Task:
  Added Task.days_adjust/asset_type;
  Asset.type>Task.asset_type validator
 'set remaining days' validators
  deprecate Task.duration/duration_str

**Fixes**
* Make Asset column copyable
* Knerten takes playback hack
* Tags
  Fix update of cached tags; refresh tag combo; CheckBoxCombo.clear()
  Use clearable checkBoCombo for tags; api support is/is_not
* Statusbar copy text
* WMI memory display
* Show Sec per Day/Anim Days on Elias
* Cheap filter by layers/sm_passes hack
* ContextMenus on Solan layers (sm_passes); fix mattepaint list

**Bugfixes**
* Repair Rv overlay
* Fixed TagEditor in thumbnail view
* qshot_command mostly works
* Ignore HtmlBox thumbnail not decoded bug
* Shot sidebar tagCombo width
* Shotcards: dont count empty lines as layers
* Fix search for Solan sets
* Use project's fps when extracting filmstrip from movie
* SQL: Stupid _validate_int was totally wrong
* QGRID: Group summary alignment
* Deprecate Controller.signal_load_called
* `_current_filters` may not be set on page if it's a subtab (reloading takes).
* Scan folders: compare newest/oldest as strings, not dates (hack)

**Behind the scenes**
* QPATH - store scandir.DirEntry on Path object
* Copy entity_grid.py > entity_grid_load.py
* Fix loading Asset Library page; dont load tasks on NO_TASKS projects
* SQL deprecate/defer columns sm_prop_special, sm_puppet, sm_cheese,
* comp_week, cut_data, screenplay etc
* Removed Elias Shots screenPlay tab
* Deleted some old projects scripts from hakkebakke, knutsen, rulletrappen
* SQL: Shot.anim_days property
       Auto update anim_days when changing sec_per_day
* Downported Qshot 3.0 color.py to 2.6.5
* SQL: Added sec_per_day, sched_setup_time - Anim Days column and auto calculation
* gui header: Deprecate SOLAN_KNUTSEN_HEADERCOLOR, setup_fullscreen_button()
* grid inject - if not highlight: self.model().layoutChanged.emit()
* Solan 3 task steps
* command_delegator: Takes `tm` argument for printing;
                     optional `highlight`=false when injecting
* Note email - lazy init userlist for completer
* api UserCache query takes extra_columns argument (email etc)
* Knarken
  ShotData filter box (hack)
  take page: filter by sequence id
* Enabled Paste Set on Solan ShotForm
* Asset.shot_count also show seconds/minutes (same as beta 18)
* Switch from entity_grid.py to entity_grid_load.py for load methods
* Shot.assets group summary
* SQL added Shot.sched_light_time
* Shot columns: Hide lots of columns (schedule etc) on Solan3
* Knerten playback hack
* Compare version dates by string, not datetime
* FilmStrip: Not +1 on mov (???), fetch versions by id, dont use stupid resolve
* Moved some scan_folders commands (not in use) to scan_folders_tools.py


3.0-beta18
------------------------------
3.0 beta 16 b-h
* Tripletex:
  New tripletex_import3.py
  Update IPython script for new TruckerTexer
  Bruker verdiene i sec_per_day
  tripletex_import2 - some cleaning; compat with tripletex_import3
  Added _get_shots()
  Moved/renamed _add_batch_entry()
  Renamed total_hours to total_task_hours/total_user_hours
  Added apps.schedule.tools - Shitty export csv/excel of seq tasks,
                              added shot_tasks/asset_tasks() methods
    Tripletex dump CSV, TaskList.shot_tasks(), asset_tasks()
  days_adjust, cleaning
  Manually merge Task model updates; _validate_float()
  anim bid days/sec per day
* TRIPLETEX set_default_remaining_days()
* TRIPLETEX: Cleaning, fixing seqs
QLoad beta 4
  Fixing register db
  tooltip setter (ProjectFile thumbnail tooltip)
  Show warning when pub file is newer
  lib.is_loaded_in_hostapp(), is_referenced_in_hostapp(), reference_is_loaded()
    takes whole ProjectFile entity, checks both dev and pub. Moved to lib.py
  Moved load methods to load.py
  added paths.py - moved get_projectfiles2(), get_default_paths(),
                   get_default_paths(), size_pretty(), setExplorerWidgetPath()
* NEW 3.0_stable branch - PUBLISH 3.0-beta16g
  Reference commands (load/unload/remove)
  Deleted old ProjectFile load functions
  Snapshot refactor - QProcess
  Stupid busySpinner not showing
  Doing threaded zip snapshot, w spinner
  Cleaning, fix backslash issues
* Batch Rvio submit - full path to Python, pyCmdRange
PlayBlast
  Disable submit Qube movie. Wasn't supposeed to be called, and it fails in any case
  Restore playback range after blasting
* Nuke render submit - pass -m 8 (threads)

2.6.4
=====

**2.6.4f**
* Fixed Knerten takes

**2.6.4e**
* QLaunch - add Houdini, cleaning, combine launch methods; fix ui building
* Clean get_environment()
* Hacky report_exception()

**2.6.4d**
* Status.datatype should be int, not 'status'
* Deprecating svn
* Fixed Gallery.reload issue - qshot.NO_VALUE
* Maybe fixed tasks being set to qshot.NULL

**2.6.4c**
* Fixed text display was lowercase
* Rollbar swallow stdout
* Add HieroPlayer to Qtray

**2.6.4b**
  * QGRID: Maybe fixed bug on VersionSummaryCell.__getattr__ when still deferred load
  * MOVIEDROP - lots of fixes. Works now. Improve file names
  * Qgrid - Dont raise TypeError when date columns have datatype 'str'.
   (Once again, Alvaro has to discover stupid bugs)
  * CutPage fixes
  * Paint days remaining when no status
  * Fixed Asset page double load
  * oops, sorting int was failwhale
  * Restore maximized before saving prefs when closing
  * submit_from_nuke **swallow

**2.6.4**

  * **Gallery:**
    - Checkable combo to search by status
    - Set Task Status - menu/contexmenu in viewer and page
    - Set image status from viewer toolbar
    - Only close viewer when closing Qshot window
    - Open unsupported filetypes in external program
  * **APP**
    - set_task_value()
    - Store PAGES_COMPLETE list; Page._setPageId()
  * **QGRID**
    - Mega improve date display
    - Mega refactor sorting - really seriously works - including on lazy cells
  * timedate.time_ago() - show 'long ago' dates as months, years
  * status.get_all_statuses()
  * Downported set_seq_tasks2 from 3.0
  * SQL validate int - set 0 to None
  * Deleted MAIN.pyw
  * Implemented qshot_core.ErrorLogger - RollBar class
  * CheckBoxCombo - mega refactor and cleanup taskBox status combo
  * SQL: Fixed EventLog bugs with _set_ids_names() on set_one2many, append_many2many, remove_many2many


**2.6.3 b-f**
* SQL set Version._errors hack
* That FUCKING date error on Elias as well - fix for preserving dates
* Cheap G/W drive hack
* Hakke scan folders detect date errors
* Swallow thumbnail errors
* Improve/repair Jump to ShotList comand - just use custom search
* Hakkebakke file date error - only play by step and sort by name, not newest
* rotate90 denoise takes
* Take version scanning had died
* SM: Fixed rotate/turn in submit denoise (load_take_denoise)

--------------------------------------------------------------------------------

2.6.3
=======

Restored, upgraded CutPage
hack 38292 - show most of ShotMenu in Cut page
CutPage filter by reel framenumber or shotname
Rv play Quicktimes hack (Cut Page) - playback hotkey in CutWindow
QUERY: Added contains (like) when value is single item list (hack)
Version sidebar ERROR FilterBox
Hakke scan - better error detection, cleaning
fixpaths - set_project_root() completely change to relative paths everywhere
Search/replace path on Assetfiles; relative paths on projects, lots of fixing
SCAN VERSIONS - SCANDIR REFACTOR - giganormous upgrade - TEN TIME FASTER
Hakke footage scan - removed imseq.group_ranges(), range_str() - only use the one in qlib helpers
Hakke footage scan - improving Version errors; show in gui
Doing Gallery FileBrowser - not released
Embed ImageViewer in MainWindow
Move all of Sm QuickFilters to single file - also refactored in 3.0 branch


3.0-beta17

* Merged whole Note branch - totally gigantic redesign of Note panel
* Restartable apps
* qshot_core ErrorLogger class (not in use)
* Hiero conform
* Activity panel
* Conform page

* API
  - Improved EntityList.to_dict()
  - Activity - improved a lot, added create_batch_update_activity()
  - Refactor - completely removed SOLAN_QUCKLINK_HACK
               it's being passed as normal filters now
  - Refactor do_condition; extracted single predicate (when condition argument
    is list) to new function
  - Refactor - merge fetch_one_to_many methods
  - query_condition cleaning  adding SingleCondition() class - not fully implemented
  - Moved shotdata_get_filters() to sidebar_filters.Box_SmShotData__getCondition
  - Moved annoying QuerySet debug checking of arguments to separate function
  - Totally refactoring _fetch_many_to_many()
  - Ugly errors when getting m2m by using relational table
    if one side is retired but connection not broken, and THEN another error when
    running set_sm_animator_dop() on solan2
  - fetch_one_to_many() - cleanup and careful unittest
  - Moved Entity._is_one_to_many() to sql.util.introspect
  - Query.do_condition - doing m2m filters
  - query: Pass `query_magic` argument *like if we want to apply project specific
    options, but not include project in query filters)
  - mega refactor Entity._fetch_one_to_many();
  - inspect - get_relationship_type() -- using a lot more introspection to get
     Entity relationships to work smoothly
  - Move/rename methods
  - gallery.folder_hierarchy()
  - Hacky Load2 Sequence - fetch tasks hack
  - do_condition() - rename field to attr (InstrumentedAttribute)
   - DBCONFIG refactor - started api.config2.Config2.py() for compatibility w 2.6x

* SQL
  - Version.pathXX() filetypes fix
  - remove_many2many event fail. Fixed but not tested (event.CHILD_ENTITY)
  - Move SM maintenace stuff to maintenance_sm
  - Lazy load replies on notes
  - Doing maintenance on maintenance - cleanup_task_users(), cleanup_projectname(),
    task_set_note_count(), task_set_thumbnail_shot()
  - set_seq_tasks failing when saving Activity - unkniwn column 'asset_id'

* QGRID
  - setGlobalGridOption(), _setEditTriggers()
  - Pass app to Controller, View
  - Grouping uses RowStore for childItems
  - Mega store refactor: TreeItem.childItems is RowStore, not list.
    Grouping not implemented
  - New model test
  - added ImageColumn/ImageCell - very simple hack to show images by path
  - store: Extracted _FlatGroupList() with methods _createGroupEntry(), getGroupValue()
  - Clean Store; remove useless sorting on groups
  - FilmStrip commented out most timing stuff
  - mousePressed signal
  - Moved FilmStripDelegate, ImageDelegate, HtmlBoxDelegate, FilmStripMixin
    to delegates_filmstrip.py

* GUI
  - AutoSizeTextEdit plasceHolder text
  - NoteCountLabel refactor
  - Tweaking colors; added gui.layoutPrefs
  - color config cleaning
* MISC
  - fixpaths - set_project_root() completely change to relative paths everywhere
  - Thumbnail maintenance; some error debug; option to skip rollbar
  - Cleaning set_seq_tasks
  - Move all of Sm QuickFilters to single file - also refactored in 2.6.3
  - Total _fetch_many_to_many() refactor - removed old stuff
  - Unittest - add users to tasks
  - Schedule - Added happy Elias statitics IPython script for Anja
  - Stupid fix QSettings QVariant errors
  - QTEST bugfixes
  - Config2 get_projects_with() - seq_has_tasks
  - Pass APP to CreateEntity, CreateAsset - use dbconfig
  - HAKKE: Cleanup duplicate shoot versions
  - Moved stylesheets to qss files
  - Lazy import model/api
  - dbconfig bugfix; add to App
  - APP saveSettings/restoreSettings - save window geo/state
  - ACTIVITY: Doing asset tasks
  - qshot.config.debug['sql_ignore_error_and_reconnect']
  - UnitTest cleaning, SqLite stupidity
  - MASTER Hakkebakke file date error - only play by step and sort by name, not newest
  - GIGA REFACTOR inject_column() lazy load Tasks, Versions, Assets -
    fixed initially displayed task cells remaining empty
  - QGRID cachedColors
  - 3.0: Beautiful csv import w Activity (Task bid days)
  - qshot.config.CATCH_SQL_COMMIT_ERRORS option
  - 3.0 Fixing Take submit move/denoise jobs

* TOTAL NOTE REDESIGN/REFACTOR

  - Notes kind'a works in Rv
  - Pretty delegate
  - Note grid look
  - Fixed check_for_unsaved_changes()
  - Hacky show/hide closedNotes checbox
  - Deprecate set_mode()
  - Fixed show Save button when editing note
  - Move note config stuff to entities/note/__init__.py
  - NoteDemo app/widget w asset toc
  - Cleaner load after save
  - qgrid fixed highlight row
  - press enter key to save
  - Variable grid row height
  - Step/Type menus in Note grid
  - Reply boxes left offset
  - save replies
  - Clean drag/drop
  - Thumbnail use original aspect ratio - no transparent background
  - load()/get_user_count() cleaning
  - Deprecated old Note copy/paste denbug hack (alvaro's bug)
  - Use QshotApp for note demo; remove NoteApp - app uses NoteEngineSomething for queries
  - Clean isEditing(), _onEditingStuff()
  - Fix check_for_unsaved_changes()
  - Clean save_note()
  - Deprecated find_note() - moved to app
  - gui cleaning
  - Removed _DEBUG, _DEBUG_C)OLORS
  - Renamed widgets
  - App.build_wing_button()
  - logging
  - Added Application and Requests classes;moved/cleaned find_notes_by_linked_entity()
  - Taking out the trash - DELETED note_widgets_scratch, notepanel_scratch;added qt.widgets.dialogs
  - branch - cleaning, logging
  - NoteWidget.setEntity()
  - Fixed auto-set step
  - NoteSubjectLineEdit fix 40 char popup; improve popup function
  - Show todo icon in Summary cell; better painting text
  - Taking out the trash
  - Hide whole editPanel on initial show (when no entity loaded)
  - Deprecated all old shitty height hacking - auto resize height works (I think)
  - Fixed save attachment, remove attachments
  - doing visibility, relies, saving etc
  - Saving works
  - Fix popup on step missing
  - visibility pretty good, pretty good
  - state_combo
  - clean gui; fixed attachment picture boxes
  - Fixed save Note attachment/thumbnail
  - Create note/Cancel visibility switching
  - isCreating(), isEditing(), debug colors, visibility fixes,
  - Renamed edit note text fields to f_subject_edit, f_content_edit
  - Removed all pre UI4/redesign code, remove commented code; remove several visibility methods and a lot of code
  - Delete `_note_edit_scratch.py`, `_note_sidepanel_scratch.py`, `_note_widgets_scratch.py`
  - Refactored visibility switching - everything ggoes through set_create_note_mode()
  - Moved` _check_subject_text()` to NewNoteLineEdit; show_popup_message() to note_widgets
  - Total refactor set_create_note_mode(); temp moved from note_edit to notepanel_vis
  - Renamed a lot of note widgets; using note_widgets QtGui override widgets (for debug)
  - REDESIGN UI4
  - Fixing show/hide NoteEdit; cleaning; lots of stuff
  - Lots of redesign refactor, mainly create/cancel Note gui state
  - New AddNoteWidget, BottomWidget
  - Cleanup widget classes - moved outside main NoteWidget class
  - Cleanup note_columns; show only summary in junior grid
  - EMAIL - starting work
  - Moved note_widgets_scratch stuff
  - Moved note_sidepanel_scratch methods into note_sidepanel
  - GIGA REFACTOR XXXX - moved all of note_edit_scratch.py into note_edit.py



MERGE 3.0 BETA BRANCH (QLoad) into 3.0 beta 17

* 3.0_beta:
  EXPLORER merge from 2.6.2: chdir() always go to nearest parent
  EXPLORER contextMenu - maya commands; Open Folder; console commands
  MAUA: Fix playblast resolution BUG; cleaning
  EXPLORER - Maya load commands; added Import
  EXPLORER: setExplorerWidgetPath() - improved setting folder in Explorer; jump up from dev to pub if no dev
  QGRID: methods.getViewIndexes()
  Much faster Maya ascii reading (only first 1000 lines)
  QLOAD: Rename load_multi() to load(); deprecating old load()
  QGRID: More sort fixing, cleaning. Task.status osrting is broken (empty items show first)
  QGRID: Pass sortConfig to Store - kind'a fixed Task sorting
  QGRID: Taking out the trash (stuff that's been commeneted out since Jan 2015)
  Removed EntityDelegate, FuckDolly delegate
  QGRID: Improve painting grid/box/card border lines
  MAYA: Added iImport Audi commands; switch shot audio
  QGRID: Card html textWidth, wordWrap
  QLOAD FILTERS
  Cleanup/fix card view, box html
  QGRID: cell.placeHolderThumbnail() - fix card view when no thumbnail (downport this to 2.6)
  SQL replace session - rollbar report; fixes
  QLOAD @faen3812 HACK - get file data for both dev and pub; use pub if dev doesn't exist
  3.0 beta - qload Spyder Form test
  PUBLISH 3.0-beta15c - scan_versions thumbnail fail
  PUBLISH 3.0-beta15b hotfix
  QLOAD: Register files directly without dialog when outside Maya (merge from dev branch)

--------------------------------------------------------------------------------

2.6.2

2.6.2c
* Restore animatic as step on Elias
* Hide Playlist header button
  And fixed api.movie VideoInfo
2.6.2b
* Funky asset path replace gui
* FolderMenu for stop motion
* Bugfixes:
  - Subtabs/Gallery page in Project page
  - Quicktime menu; added selectedEntities() methods to FolderMenu classes
  - Qvisten Asset/char, MayaRig, Blender demo pages etc


* Note email
* Activity panel - still testing; hidden from most users
* SmCuts tab for Elias audio.
  - Not fully implemented. Next movie
  - ColumnConfig add hidden to config definition
* ProjectMenu cleanup - `ProjectMenu_SeqList`
* ProcessWidget fixes
* qshot.sql.events_record - event cleaning; EventLog._set_ids_names()
* App.orphan_widgets()
* sql.model.TABLE_IDS
* Compile QLaunch with cx_freeze
* Excellent new FolderMenu & FolderButtonMenu
* Explorer Panel:
    Go to parent when requested path does not exist; improved contextmenu; etc
    chdir() always go to nearest parent
    Hide sidePanel tabs - only show FileInfo
    Downport App.showPopupThing() - used by ExplorerWidget
    bugfix shot folder loading - commercials seq/shot based anim dir
* Maya read_ascii
  - Only read first 1000 lines (much faster)
  - extract more camera data (aspectRatio, focalLength)
* TripleTex label in toolbar

* Hotfixes:
    - Tripletex commands in Tools menu, QLaunch
    - Config2 get_projects_with() - seq_has_tasks
    - backported api.config2.Config2()
    - Pass APP to CreateEntity, CreateAsset - use dbconfig
    - HAKKE: Cleanup duplicate shoot versions
    - elias steps: Added animatic, removed stbrd_1, edit_1
    - Bloody qshot.PRINT() error made thumbnails fail
    - Trying to fix duplicate column names
    - Rv huh? Fps error on Knutsen
    - Fetch Task.status_changed for shot/asset page tasks
    - Cleanup task_summary, works w new Tripletex format; added Task.status_changed
    - Shotcards weekly overview print: Fixed ae-oe-aa error; join extra_layers to string
    - User/login menu improved - show local users on top, separate task and none-task users
    - Goddamn asset type completer - better, but gets hidden in bottom of view
    - Removed redundant emit_filters_changed() methods from sidebar subclasses -
      main SideBar calls setAccordionButton
    - Deleted old files in qshot/work folder
    - Moved thumbnail maintenance scripts
    - Deleted annoying Django submodule
    - scandir benchmarks - better printing
    - Qgrid
      - selectRowsById(limit=666)
      - Finally fixed filmstrip drag in box view (you eeeeediot)

3.0-beta16 - Sync with 2.6.1n

  * TRIPLETEX GIGA REFACTOR
  * Import edl stuff
  * IPython
  * Stylesheet & colors
  * QLOAD: Doing multi-load

  **MAYA** Playblasting: - set range to each shot while blasting; fix progressbar

  **QLOAD**
   - Doing multi load
   - Register files directly without dialog when outside Maya

  **SQL MAINTENANCE**
   - Fixed `sm_set_hakke_shoot_week()`, `refresh_take_data`, `set_shoot_dates`
   - Restored `set_seq_tasks` to 2.6 version; updated slightly for compatibility
   - Fixed `task_set_thumbnail_asset()`, `task_set_thumbnail_shot()` - more or less

  **API**
   - Clean `merge_parents_children()`, `set_relationship_attr()`;
   - dont pass column names with underscore to `set_relationship_attr()`
   - Clean return from `sb._update_declarative()`

  **SQL**
   * Added `Task.master_task`
   * Fix EventLog record in separate file
   * Raise exceptions on session commits if dev
   * dont try/except and model reconnect when commit() fails
   * qshot.ASSETFILE - replace all use of 'Assetfile'

  **GUI**
   * Deprecated show_info_popup methods and signals;
     added Application.showPopupThing()
   * EntityPage drag/drop - actions.DragDropToAsset - WITH UNDO
   * toolbar DebugMenu
   * Clean/bugfix SideBar SeqList
   * Cleanup header buttons; LinkMenu
   * Removed SolanAnimaticTab
   * Restored memoryInfo to statusBar
   * ProjectPage bugfixes; updated reloading/injecting grid
   * **EntityPage_Gui PANE:**
     - added `_paneContainers()`, `_paneContainer()`
     - `hidePane()`, `showPane()`, `paneVisible()`
     - `hasPane()`, `togglePane()`
   * **COLORS/STYLESHEET:**
    - Cleaning grid colors, make settable by gui
    - Added `App.set_widget_stylesheet()`; fixing css gui (slider thing)

  **MISC**
   * Logging: Cleanup warnings;
     deprecated self.__critical,error,warn, remove self.__signal
   * Refactor/clean grid._afterLoad - select rows, Grid.scrollTo();
   * Refactor/clean set_seq_tasks
   * SeqListBox returne dict, not ProjectEntity
     probably fixes lots of preference saving errors - added CachedEntity._ID
   * qrender.submit.renderargs sys.path hack
   * removed thumbnail.all; deprecated thumbnail.thumb_hacks
   * scan_folders4.scan_shot() fix thumbnail
   * thumbnail refresh/seq thumbs works
   * warnings cleanup

--------------------------------------------------------------------------------

2.6.1n - 2016-08-05
* july hotfixes

2.6.1m - 2016-07-05
* helpers.list_unique always preserve order
* Save Rv session files in qshot_storage2/animando
* Trying to fix duplicate column names
* Added User.employee_id column

2.6.1k - 2016-06-28
* Yet another hacky Rv playback fix, for Elias animatic

2.6.1j - 2016-06-20
* Show bid_days on Olsenbanden

2.6.1i - 2016-06-20
* Solan 3 details config (asset combos)

2.6.1h - 2016-06-15
* Sync with 3.0-beta14b
* Change from Python26 to Python27

2.6.1g - 2016-06-15
* Sync with 3.0-beta14
* Georg's TripleTex magic
* Add QPuters to QLaunch

2.6.1f - 2016-06-09
* Elias tasks statuses; hakke textless
* Old RollBar hack came back to bite me in the ass
* Open thumbnail command works on Take page
* kongsberg thumbnails

2.6.1e - 2016-06-08
* Rename asset validator had a really BIG bug
* add _debug_info() to lots of classes (RollBar)
* Fixed ThumbnailMenu.signal_set_dirty
* Dont try to do Rv playback on asset tasks; fix No step warning
* DJV play movie

2.6.1d - 2016-06-02
* Undefer Shot.cut_data only on Solan2 shots
* Empty step menu in Note panel on custom tasks
* Avoid annoying rename asset warning when not doing anything
* Task.custom_task column

2.6.1c - 2016-06-01
* Scan take cleaning, making nice, better gui messages
* HOTFIX: repaired take_actions.check_conform()
* Major cleanup/bugfix creating thumbnails on takes
  (scan_takedir > _create_shot_thumbnail())
* Auto set Take.main; fix validator
* Fixed the Open in DragonFrame right click command in the shot page
  so that it works with takes that only exist on Smunits, not the server

2.6.1b - 2016-05-30
* Fixed ShotCards weekly overview print:
  - Fixed ae-oe-aa error
  - join extra_layers to string
* Refactor/cleanup:
  - Moved date cells
  - pretty_date functions to ONE module: qshot.entities.prettydate
* Bugfixes

2.6.1 - 2016-05-27

* Nuke submit
  - Hakkebakke resubmit comp renders
  - Hakkebakke dpx/exr fixes, resubmit
  - Submit qube, which Nuke version - added Nuke 10 to submit
* Implementing scandir. Insanely faster than os.walk
* User page: Add 'assign_tasks' filter
* User/login menu refactor and improvements:
   - Show local users on top
   - Separate task and none-task users
   - Use in Create Task dialog
* CreateAsset dialog - fill Type menu with types used on project
* Refresh Asset Type list after creating assets w new types (horrible hack)
* Improved(?) asset type completer - better, but gets hidden in bottom of view
* Fixed accordion highlights on Asset page (also Project page)
* sm.scan_scene - no events
* api.duplicate (solan1 textless)
* api resolve user takes dict
* Cleanup/refactor login menu -
* Taking out the trash:
  - qshot.gui.widgets
  - removed a bunch of stupid classes/commented out code
  - SequenceComboLayout, old ProjectMenu
  - Deleted old files in qshot/work folder
  - Moved thumbnail maintenance scripts
  - Removed Box_FilterColumn (think this is the old one w checkboxes)

--------------------------------------------------------------------------------

# 2.6.0e - 2016-05-25
* Goddamn fps fix
* Engine attach Rollbar
* qshot.PRINT() bugfix


# 2.6.0d - 2016-05-24

* sys.stdout.flush bugfix
* qshot.PRINT() - use for... eh... printing? Fixes Bad File Descriptor error
* launcher unc path replacement bugfix
* Version FileTypeBox.get_filters() return {} when nothing selected, not empty condition
* Add Shapes step, remove Fur step on Elias


# 2.6 - 2016-05-19

* Version sidebar:
  - Date and filetype search (beta users only)
  - Fixed Versions filter by Task.
* Fixed Qtake ui import custom widget errors
* API query: smaller_or_equal, smaller, larger, larger_or_equal operators
* API query: HACK!!! Cast datetime objects to string (sqh.format_query() may fail on datetime)
* 2.3 TASK SUMMARY refactor clean compat
* Compatibility and cleanup on TaskSummary, OmniBar, ProjexUi
* Added gui/entity_list - backport of AssetTocWidget.
* BugFix: movie.py broke on Carl's machine if Rollbar enabled
* BugFix: delegates.ComboDelegate doesn't have 'eeditor' attribute
* BUG: entity_type='status' being passed to get_steps3


2.6.0b - 2016-05-12
* Show project switchMenu on Movie pageLink button
* light/render hack on Movie too
* reader: Light/render hack for loading shotlist versions
* api.query: Version light/render hack; always filter for both
* movie.py broke on Carl's machine if Rollbar enabled

# 2.6.0

This is the first Animando/Elias Qshot version

**THUMBNAILS**
  - Gigantic refactor. Everything moved to new qshot.thumbnail package.
  - Works with Animando.

**CUSTOM TASKS**
  - Added custom tasks (not linked to entity); create task gui
  - Task NoteCount cell
  - Hide editorial step; wtg is none-working
  - Auto Show/Hide Task code column

**QSHOT 3 COMPATIBILITY**
  - Moved config to _config; config_tasks to _config.status, _config.step
  - Move a lot of classes around; task filter boxes, BuildBoxQuery, etc
  - Deleted filterbox_new, filterbox_old
  - Backported loginWidget, projectmenu - moved code from gui/misc
  - Removed gui/widgetss; gui.widgets.py; moved stuff to gui/widgets

**APPLICATION/ENGINE**
  - Downported main stuff from Qshot 3
  - Moved cmd_thumbnail_command(), cmd_open_dir() from EntityPage to Application
  - SIGNAL_COMMAND2 - signal with operation str only, no arguments
  - qtwidgets take APP argument, cleaning and backport from 3.0
  - Moved restart command; some cleaning
  - Movie Export/Scan Versions apps - mega nice refactor of gui
  - gui methods - build_gui, show, exec_
  - Moved ExportMovie gui from shot_actions to Application
  - Added lib/debug; moved stuff from gui/misc to Application, Engine and debug - list_pyfiles, wing, reload_scripts, show_logwindow, build_reload_button, show_stacktrace
  - Moved show_logwindow, wing_debug, reload_scripts, show_shell
  - Moved scan_versions() from misc to app; added debug option (don't run command line)

**DB SESSION**
  - Auto-create new session on disconnect/fail
  - Animondo use sql over vpn

**GALLERY**
  - Show info on hover; better missing file message
  - Toolbar - hide comment search field
  - Fixed dragdrop to Gallery in Task page

**BUGFIXES**
  - database_error dialog - fix if passed message is an exception
  - Odd bugfixes on scan_versions - set_master()
  - catch_errors only die if user is jo

**COPY/PASTE**
  - Implemented on Application
  - All editors set option.widget.isEditing
  - Still kind'a ccrappy with readonly cells

**VERSIONS**
  - Cleanup/bugfix
  - Version.master set layer and master correctly on comp renders
  - Purge Version files works w Odd
  - 2.6 VERSIONS: Cleanup set layer, set main
  - Scan Versions gui: Show cancel button; added qshot.PYTHONW

**QGRID:**
  - Dont emit layoutChanged() on mouseMove unless over filmstrip.
    Fixes annoying disappearing values on bottom row
  - Removed shitty piece of code that made Gallery INSANELY slow.
    Still slooooow though
  - Mega clean Grid._on_data_edited()

**STUFF**
  - obfuscate
  - TAGS mega refactor, downport
  - MODEL/QUERY defer, undefer; model.Base.query() cleaning; model.Base.query unittest
  - Fixed login for new user name system
  - Improve reload grid after creating entities
  - Improve clear grid - nothing left behind
  - Allow running test db on Carl/Georg
  - Don't show toolbar label/create button if page is subtab
  - Dont show right side panel in subtab (Task movie panel, for example)
  - Changed grid contextmenu arguments
  - Asset page file browser: Use assetpath.py if root folder not set on asset
  - QTest - move sub/right splitters
  - Text search: Multiple lines of code or id
  - Removed ProjectMenu from CreateAsset dialog
  - qscripts_jj2 - Updated to this version. Called by Qube/QRender to scan versions after arnold jobs done
  - shot details widgets: A lot of cleanup, remove/comment trash
  - Add cut_data column (solan2); show summary html
  - Step icons can be used for statuses with same name.
  - Do allow ae-oe-aa in asset names
  - Shot name search - MULTI SHOT SEARCH - comma or space separated
  - Removed a LOT of old Rv shit
  - Project fps/resolution
  - Rv FPS use project setting
  - Nuke 10/Assist - launch from Qshot and QLaunch
  - Gallery status_changed column
  - Task summary cell: Show days worked on final tasks; red font on overdue tasks
  - Avoid ugly printing error by create_thumbnail (bad file descriptor)




--------------------------------------------------------------------------------

# 2.5.6d 2016-05-09
* Olsenbanden fps quickfix
* Hakke exr writeNode - not dpx
* Added Nuke Assist & Nuke 10
* Swsedish fix denoise regex_outputPaths

# 2.5.6c 2016-05-02
* Use qshot_64 for scan denoise footage
* Added 'smhld' status ('On Hold' w pause icon)
* Bugfixes:
  - Dont die if CreateNoteDialog fails (happened on Smunit01)
  - Bobby.__getitem__
  - take_version may be missing from rv_options


# 2.5.6b - 2016-04-18
* Auto set Note step from subject line
* Bugfixes:
  - Version lightBlue
  - Enforce using render as step, not light
  - Improve batch setting Version layer
  - ScheduleBoard - goddamn unicode KNEKKEBROED
  - Elias status wishlist on all
  - retire ae-oe-aa
  - Finish Shoot Note box
  - setComboValue skipMissing argument

* PUBLISH 2.5.6 - Elias, Knerten...

* Knerten take page
* Elias fixes; screenplay, shot sidebar
* Solan 2 textless tasks
* Movie Age warning (shot details page)
* Doing Movie date info label for Odd
* CreateNoteDialog (Angel's request)
* Bunch of fixes



# 2.5.6 - 2016-04-13
* Knerten take page
* Elias fixes; screenplay, shot sidebar
* Solan 2 textless tasks
* Movie Age warning (shot details page)
* Doing Movie date info label for Odd
* CreateNoteDialog (Amgel's request)
* Bunch of fixes


# 2.5.5d - 2016-04-07
* Scan Versions: Fix thumbnail error (was making denoise submit fail)

# 2.5.5c - 2016-04-05
* Scan Versions: Cleanup set layer, set main

# 2.5.5b - 2016-04-04
* Avoid bug on Shot.cut_data - cut_data: u'asdasdfasdf', id:21791
* Obfuscation fixes
* Animando fixes
 * Downported qshot_core


# 2.5.5 - 2016-03-21
  * RV
    - adding play in/out - modify default playback range
    - playback w handles
  * History
    - Moved history to apps
    - Updated editorial history for hakkebakke; added cut_duration
    - Show task/editorial history for Hakke & Odd
  * Scan Versions
    - Added pretty gui
    - Merge Export Movie and Scan Versions guis
    - Added summary box to ProcessWidget
    - scan_folders printing
    - Backport _qshot_core, scan_footage
  * ani**MAN**do restrictions
  * Qtray: Added QSend (Carl's gui)
  * BUG: thumbnail - Using old qshot_storage path when resizing thumbnail
  * Added cut_data (solan2); print shotlist
  * Shot audio: fix stupid [Vo|VoMu] bug
  * Added purge shots command to shot menu (hakkebakke)
  * Show Knutsen/Solan first in Old Projects menu


2.5.4e - 2016-02-23
* Odd color2d fixes; Version code highlight bugfixes (color, animatic1)

2.5.4d - 2016-02-19
* Odd Qread 2d_color support
* Mega clean denoise submit.
  Use qrender 2.3-beta2
  Use pyCmdrange with callbacks
* Bugfix: was using qshot3 db for shot count in TaskWindow
* Bugfix: Create Project
* Bugfix: Show ScheduleBoard from button menu in ShotDetails
* Obfuscating


2.5.4c - 2016-02-15
Create Nuke comp file: Removed old hack - comp files MUST be named comp
Fix Overview page fail if trying to load none-existent project

# 2.5.4b - 2016-02-10
* Hide stuff from Animondo

# 2.5.4 - 2016-02-08
* Much improved Qucktime export
* Improved searching for shots by partial name, wildcards
* Search for takes by name, animator, dop, etc
* Merged some code with Qshot 3.0, for easier coding
* Maya:
  - Major redesign of the Maya script loading system that runs on startup
  - Starting redesign of the shot publishing system for Maya
  - Support for single shot audio files; porting the audio system used on Solan2
    and Hakkebakke for use with Maya

* ToolTips in right click menus, with correct offsets
* Audio export system from Hakke/Solan being tested on Odd.
* Project page: Auto switch project when selecting rows
* Added projexui.xlistwidget
* Explorer tab bugfixes and improvements. Link buttons work better
* Hakke 5k submit separate file
* Debug logging to file


BETA (not released yet), except to test users
 * Copy/Paste URL commands - QshotWindow.copyUrl()/pasteUrl()
 * Send email when someone replies to notes
 * ProjectFiles tab
 * Obfuscated code
 * CSV import widget
 * Search: Use OmniBar in shot search lineEdit
* **Editorial/Audio:**
  - Hakkebakke audio export works, but a few singleshot hacks
  - Hakkebakke audio refactored to work with Odd
  - Animatic - megaclean, logging, report. pickle
  - Split shot script
* **Misc:**
  - Explorer - Stately splitter for info panel
  - Batch import elias; elias screengrab
* **Paths:**
  - Extract shot path functionality to new class - GetShotPath()
  - projectpaths: get() sets self.seqname, self.shotname, self.step (if passed)
* **Explorer**
  - Use project.path_root when relative path on asset
  - Hakke Explorer fixes
  - Hide folder buttons on Explorer in Task page
**SQL:**
  - PublishEvent/ProjectFile tables, oh man, oh man
  - cls.session.DONT_EVEN_THINK_ABOUT_IT to disable commits completely
  - model - cleaning; deprecated Element, Tag, Cut
  - only auto-capitalize first charof table name; keep the rest as is
  - setup_one_to_many
* **Search:**
  - ClearableLineEdit
      - Cleanup signals - not using delay hit enter/looseFocus works
      - Emit textEditDone on reset
  - Doing shotname matching (rewrite yesterday's version)
  - Mega shot wildcard search - wip
  - api.scratch.expand_shotname - replacing with api.shot.shot_searchstring
  - look/shading step is the same
* **API:**
  - Moved get_next_shotnumber() to create_entities
  - Note query, query by id; cheap_editorial_hack
  - Notes: Show editorial Notes to Jo/Carl
  - Added api.asset.batch_create()
  - Table.columns() method from 3.0 to 2.5 - includes relationships argument
* **Thumbnail:**
  - Added temp_create_thumbnail() that Raymond can use
  - create() - modify arguments; did elias thumbnails
  - Getting rid of gui/thumbnails - use api.thumbnail for drag drop asset thumbnail
* **Bugfixes:**
  - Dont load everything when empty filters - why the hell did that happen
  - Dont pop custom_search_filter attr from filters, child classes may need it
  - Empty filters fixes; dont get  confused by filters['uid']
  - Signals emitted from subtabs arent sent up to MainWindow. Not sure if we won't get double calls in places, if we just fix it, so only do it for stuff we really need
  - project details thumbnail: use Project._thumbnail; not deprecated path_thumbnail; 'Go to Project' right click command works; hide thumbnail when more than one project selected
  - sys.path insert 'C:\qvisten_pipeline\python\py27-x64'
* **Cleanup**
  - sql.model - remove deprecated stuff
  - qt.window - remove deprectaed NoChrome functionality
  - Replace Nuke bats in Qshot Hakkebakke shotmenu


--------------------------------------------------------------------------------
2.5.3
--------------------------------------------------------------------------------

* Qshot 2.5.3i - 2016-01-18 - Replace Nuke bats in QLaunch
* Qshot 2.5.3h - 2016-01-18 - Downgrade movie export window from 2.5.4
* Qshot 2.5.3g - 2016-01-12 - Play Quicktime hack on Kristin's machine
* Qshot 2.5.3f - 2016-01-05 - Fix 5k bug on searching for denoise/cleanup versions; Fix FileBrowser Task/cleanup

**Qshot 2.5.3e - 2016-01-04**
* Repaired task summary tooltip (icon fail)
* Added qicons.Resources(), getStatusIcon(), getStepIcon()
* Fixed help.take_submit_denoise_5k - stopped take menu from working
* Skip some tasks in card view (needs config)

**Qshot 2.5.3d - 2016-01-04**
* Submit 5k denoise
* QTray/QLaunch - changed icon back; added Adobe CC dialog
* Moved ScheduleBoard to subfolder
* ScheduleBoard skips the Christmas weeks
* Merge branch 'stable_2015-11-09' into hotfix

**Qshot 2.5.3c - 2015-12-26**
* Switch to qshot4 database
* Bugfixes ExplorerWidget:
  - Fix linkButtons
  - Cleaning goddamn spaghetti shitcode, bug bonanza
  - Added link buttons to Take
  - Repaired Solan/Hakke shot
  - takepaths: Added exposure_name_x, exposure_dir_x
* projectpaths merge down from 3.0
* Hakke editorial tasks; added statuses and icons
* Import Take cleaning - imported q008.7_s063.5 anim1
* Fix showing block/render in Task page versions tab

Qshot 2.5.3b - 2015-12-16**

* Allow submitting takes to denoise even if shoot not done
* Doing Nuke refactor
  - moved sql functionality to DataLoader class
  - ProjectMenu currentIndexChanged refreshes sequence combo
* Added WishList to Hakke cleanup task statuses (alvaro request)

---------------------------------------------------------
Qshot 2.5.3a - 2015-12-11
---------------------------------------------------------

**NEW FEATURES**
 * Shot < > Assets search for multiple entities
 *  HAKKE COMP START
    - scan denoise/cleanup works; some fixes
    - Mega upgrade Nuke menu; create/launch Nuke commands
 * RV play from Task/Note page
 * Rv Compare (not Wipe. Alvaro got nervous)
 * Take Quicktime panel
 * Happy seq editorial status button (hakke google doc)
 * Note page
   - Open/close from contextmenu;
   - proper reload preserving closed notes in list
   - Select multiple notes in note grid
   - Disable editor on multiselect

**IMPROVED**
 * Show test projects in Project menu
 * Hakke find movies
 * Hakke Odd thumbnail maintenance
 * Dirty hack movie tab
 * Fix Open Version dir in Version contextmenu
 * Open actual take version on SM
 * Take compare: Show error dialog if BeyondCompare not installed
 * Restored LUT column
 * Swede made his first change - 'max_cpus': -1
 * Compat
   * downgrade remove noChrome
   * downgrade header buttons; noChrome
   * downgrade remove header url, setUrl methods
   * downgrade ConfigMenu stylesheet, widget toolips w hieracrhy
   * downgrade ThumbnailMenu class
 * Import Animatic: Custom version name (hakke q001 s1s2)
 * Warning when trying to play before versions have loaded
 * wordwrap: Remove existing breaks
* Doing Shot completer/fnmatch shots
* Maya batch screengrab hack
* Drop version - improved and run commandline
* Wonderful Xsheet script for Carl
* ProjectPaths - use template['image_sequence'] for any kind of step
* Added Path.format() method - returns instance of same class
* RV: Sensible error message when trying to play take w no frames
* ODD scan_folders4 - finding color2d works
* Accordion: Take out A LOT of trash
* refresh_take_data: pass 2 to run on ALL shots, disregarding tasks
* set_seq_tasks: Removed comp.wish

**BUG FIXES**
 * Repaired Project search field in Project menu
 * Added Georg's Mac to database exceptions
 * Fixed goddamn Hakkebakke animatic audio bug on q016_s002/s003, q012_s002
 * Weekly html: use hex colors
 * Removed old ShotForm resize code, and some more
 * Fix menu action tooltip on the left (QFontMetrics);
   use qth.makeAction()>actionName to set tooltip from qshot.help
 * Fixed "NameError: name 'FUCK' is not defined" (yes, really)
 * QTray: Fied showing task status window
 * Weekly Shotcards: Dont just print week 10
 * Repaired OmniBar search (hacky)
 * maintenance.cleanup_task_users(): Dont die on username unicode error etc

**Note refactor - not published**
  - Qshot 3.0 compatibility
  - Move openCloseButtons to new class;
  - Fixed jumping checkBox;
  - debug use QGroupBox for container widgets
  - Extracted header (title/tearoff) to separate NotePanelHeader class
  - Got rid of goddamn annoying Show Closed Notes checkbox
  - Only disable buttons etc when closed not; set text inputs to readOnly


--------------------------------------------------------------------------------
Qshot 2.5.2
--------------------------------------------------------------------------------

**2.5.2-g - 2015-11-30**
* Stupid double call to signal_command (Morten's rotate bug)
* Scan versions bugfixes for Odd (outline)
  Extract passes even if NO beauty pass? Not totally sure
* Stupid [VoMu] audio bug

**2.5.2-f - 2015-11-27**
* Clean QLaunch - Maya, TaskStatus

**2.5.2-e - 2015-11-25**
* Disable Take Qube denoise submit in 2.5.2
* Fix EntityPage receive signal_command from contextMenu
* Fix Open Version dir in Version contextmenu; open actual take version on SM
* Restored LUT column
* Swede made his first change - 'max_cpus': -1

**2.5.2-d - 2015-11-19**
* Added Odd to Qread projects
* Added Nuke Qshot 3 eta to QLaunch; Nuke config as dict

**2.5.2-3 - 2015-11-18**
* BugReport thumbnail fail fixed
* RV fix playback from seq page (load shot tasks)
* DENOISE WORKS!
* sequence_thumbnails.py updated

**2.5.2-2 - 2015-11-11**
Scan denoise versions (Qube submit)


**2.5.2 2015-11-09**
* Qtray/QLaunch:
  Read Maya versions from config file
  Replace Menu.startfile with os.startfile
  Moved restart_command() into TrayIcon class
* Fixed Odd bid days/Tripletex in 3.0 branch; paint assigned days (round float)
* SQL
  Validate Shot.audio
  Force test-database off if not qshot-dev
* SM crop filmstrip
* Removed CONFIG.THUMBNAILS_REFACTOR_2_5, TOTAL_THUMBNAIL_REFACTOR
* API retire Take
* TAKE: Show user feedback & errors when running scan_take - dont die on all if one take dies


**2.5.2 beta 2 2015-11-03**
* Fix adding more thumbnailBoxes to NoteEdit when we run out
* TAKE scan_scene - use thumbnail3.MakeThumbnail
* More moving attachments
* Fixed Rv overlay
* projectpaths - everyone use projectpaths_new
* time_pretty - datetime to delta
* Note attachment button tooltip
* Task xsheet task add status ip
* Button stylesheet
* 2.5 GUI FIXES - tiny Odd gui; button stylesheet
* Tiny monitor layout (hide header)
* Merge branch 'ShotForm' into 2_3_3
  Splitter - hacky setting initial size
  StatefulWidget - improve setObjectName(), renamed methods (more QT'ish), improve StatefulSplitter
  EntityPage - improve setObjectname(); deprecated CONFIG.NEW_WIDGETNAME_HACKS, EntityPage._NAME_REALLY_REALLY
  resizable preview mostly works
  Refactor/clean setting StatefulWidget objectName/_WIDGETNAMEX
  tits tits tits
  boobs are fun

**2.5.2 beta 1 - 2015-10-30**

* Thumbnail refactor - updated all (hopefully) scripts to use qshot_storage2
* Moving a million thumbnails
* Angel's shotgroup html thing, now also single shots
* Added help module; backported QMenu action tooltips
* PathJunior - fuckit
* Odd ShotDetails:
  - Trying new layout with resizable movie area
  - Show correct step movie, use projectpaths_new
  - Boxes on left
* `export_shots_to_mov_gui` - save settings; added create/update/overwrite options
* MovieDrop bugfixes - standalone seems to work
* Add `import_animatic_03`
  Deprecate lots of old Solan stuff
* SQL maintenance GIGA update, almost everything works with odd/hakke
* ScheduleBoard
  - tooltip and show seconds
  - joinedload assets
  - empty unit row takes less space
* Added projectpaths_new
* Deprecated `GetImageSequence`; only used a few places
* take.paths: Renamed *'root'* to 'dgn_parent'
* Deleted scan_folders3.py
* Ugly cheap Version rightclick thumbnail hack. Dont use tooltip
* Path: copy_to(), move_to() fail if passing whole filename, ie copying to dir w same name as file
* Note query - active projects, skip knutsen/solan2
* Moving Assetfile cache files
* Added Odd steps; show icons
* SideBar.setHeightFromItemCount
* Version sidebar hack - show Render step, not Light

**2.5.1-v2 2015-10-21**
* Fixed stupid sys.argv error on shutdown
* Deprecate config['has_takes'], just check project technique
* FILTERS: Repaired Take camera/shoot filter boxes
* LOOK: Use css for checkBoxes

**2.5.1 2015-10-19**
* Cron jobs:
  - refresh_take_data
  - set_shoot_dates
* Clean and pretty looks. Mega clean palette/EditScheme dialog
* Asset text colors.
  Asset tooltip in ShotList
* Removed qshot.__id_previous__
  Removed old try/except getting previous version qnad using doc version;
* Profiling works
* Bugfix Project form loading; validate Project.path_tape
* RollBar - use debug_info() method, make auto summary of entitylists

--------------------------------------------------------------------------------
2.5.0
---------------------------------------------------------------------------
**2.5_beta_9 2015-10-15 (Grini SM only)**
* Activity:
  - shot_created, shot_edit_changed, version_created, shot_renamed
  - thumbnails/icons
  - Avoid pickling qpath
* Schedule Board:
  - Comment box
  - Move shot up and down inside Unit/Day box
* Take
  - Fixed/moved move_takes
  - Started qshot/sm - refactoring create_take,
  - create_take - removed unused functions: _verify_xsheet() _verify_audio
  - Removing unicorn, better missing xsheet message
  - Export Music only audio
  - Take versions inherit master from take
  - sql.model.Take: Added _validate_main() (Take.main()
  - auto set master on child versions;
                    set other takes/versions to Master=False)
  - Reload grid and any parentPage when setting Take.master
  - ToolBar: Removed QuickAdd box
* Removed duplicate show_database_error() - restart works
* qpath: Removed old __new__ (only dev was using new one)
* dicts cleaning, added BasicDict
* Inject more debug data into Rollbar tracebacks; summary entity lists
* SubTabs: get parent page - isSubTab(), subTabParent()
* Hide History tab

**2.5_beta_8c 2015-10-08**
Odd custom Task statuses

**2.5_beta_8b 2015-10-07**
* Open/Create Asset folders/files - big hacky refactor. Support multiple assets
* Odd ShotForm: Removed Set, added Char
* Task Summary: Show None to Georg and Jo.
* Qgrid: Deprecated hacky reload of menu; Georg's task menu is failing, can't reproduce
* Removed deprecated asset file code
* pageTest
* PySide/Pyqt4 switching docs, added QtXX.__file_original__; qshot,qt.mayaWindow()

**2.5_beta8 2015-10-06**
* Add pageType labels to toolbars
* RV hakke matte & crop
* DRAGON PATHS: Fixed error with resolve_takedata_from_path() when UNC
* Path: Added isunc()

**2.5_beta_7 2015-10-05**

* HakkeBakke QuickFilters work
* PySide fixes
* Create Asset files MEGA cleaning
* show_stacktrace() reraise exception
* AssTool test (command panel/highlight selected cell)
* assetpath - get step foldery, dont just return DesignFolder for everything
* SQL: Added shotname and seqname to Version
* ODD: SM filter boxes
* Export movie bugfixes - seems to work now
* ProcessWindow - export movies w processWIndow
* Misc ODD stuff
* Silly gui unittest (click through all pages)

**2.5_beta_6c 2015-09-29**
* Fixed AssetContextmenu (sm mattepaint etc)
* Dont die if missing FontAwesome
* xport_export_breakdown_shotlist.pyw - set sys.path
* TagWidget dont raise when no completer
* ODD Shot form etc - lotsa improve asset boxes
* 2.5/3.0 compatibility fixes

**2.5_beta_6c 2015-09-28**
* Fixed AssetContextmenu (sm mattepaint etc)
* Dont die if missing FontAwesome
* Export_export_breakdown_shotlist.pyw - set sys.path
* TagWidget dont raise when no completer

**2.5_beta_6b 2015-09-28**
* FIRST HAKKE SHOOT - (used while shooting on Monday)
* Open folder conmmands (take menu):
  - Show nice error message when shot folder doesnt exist
  - Offer to create sm shot folder w subfolders
  - Improved open Shot folder, Curent Version Folder commands
* SubTabs: Put Take, shotcard first;
* SubTabs: Fixed bug w loading first shot in parent grid instead of the one thats been updated
* Fixed parent() on ConfigMenu (self.owner has been removed)
* Remove all instances of Path from dict or list

**2.5_beta_6 2015-09-25**
* HAKKE SHOOT - (Janne created first couple of takes on Friday)
  - Goddamn take machine/local_shoot hack
  - Reraise caught exceptions; some cleaning
* TAKE: Register activity when creating take
* Dragon Paths
  - Caching because of db requests
  - Fixed bugs to make sure we're getting paths for same take when using cache
* Scan Versions
  - Include filetypes, instead of exclude
  - Scan for movies: Fixes for scanning any project (odd)
* Xsheet
  - Used on Hakke q6, 6.5, q8x
  - Major fix wrong shot_out/tail, Rv audio length
  - Use db to get audio paths (hacky)
* Audio
  - Updated for Hakke
  - Use audio set on seq
  - qshot.Command with thread
  - seq_grouping - Compensate for split sequences; first/middle/last
* Activity/History Panel- Implemented for Audio, Xsheet, Create shot version take; cut changes
* Odd er et Egg
  - Show Shot Details page
  - Updated Qcut to work w it
* Schedule Board - Changed shoot week; fixed right click


**2.5_beta_5 2015-09-21**
* Bugfix: First shot's thumbnail not loading in detail page. Very hacky
* Asset.path dont fail when given asset without project
* Move hakke shots to hakke_purgatory
* Hakkebakke ScheduleBoard
* Shotcard Extra Layers bugfixes

**2.5_beta_4b 2015-09-15**
* Fix save multi entities
* Added Export Shotlist html
* Fixed the goddamn scrubbable thumbnails
* Thumbnail refactor:
  - Starting buggest ever thumbnail refactor - qshot.thumbnail!
  - Fix updating filmstrip and thumbnails separately
  - Call ugly old filmstrip.Version__create_thumbnail_and_filmstrip OR fancy new thumbnail3.MakeThumbnail
  - Refactor Version.pathXX() - splits root and base
* RV fullscreen argument. Buggy; disabled


**2.5_beta_4 2015-09-14**
* Shotcards!
* Shot count on Asset page
* Basic filtering by asset on Shot page
* Major thumbnail/filmstrip cleaning. Better recreate_thumbnails
* Database error Restart button works
* Added DragonFrame debug tab to shot page
* ShotForm:
  - Clear page when no rows loaded in grid
  - AngelScroll (tm) - Control + ScrollWheel to navigate
* Terrible page reloading hacks
* Removed
  - 'main_area_tabs_for_fucks_sake' - use Page.hasMainTabs()
  - details.LayersToShoot
  - removed solan_sidebar_hack
* Backported API docs; added DragonFrame api docs
* Send bug report mail directly in QThread, not subprocess
* api.query:
  - Fixed some bugs with removing relational conditions
  - Refactoring relational query - gather multiple clauses
* Compatibility: Extracting entity_page_gui, entity_grid_load - not in use
* filterwidgets.py;
  - Extracted ClearableCombo etc
  - pass itemData(), not just Asset.code
  - Clean/bugfix
* gathering filters
* ShotGroup cleaning. Goddamn TinyInt bug


**2.5_beta_3 2015-09-09**
* Note attachments delete and restore buttons, contextmenu
* api.note.modify_attachments()
* shotgroup cleaning, refactor
* Gallery
  - open file bugfixes
  - use ffmpeg for quicktime thumbnail extraction
  - Shot Form:
    - Cleaning/taking out the trash
    - Gathered up most thumbnail functionality to one method
    - Extracted more set wigdet value methods on Form
    - Omnibar Shots takes project argument
* Added resolve_path.py
* Tank ThumbnailWidget - append H.M.S to filename
* Added vfx mattepaint and backdrop checkboxes


**2.5_beta_2c 2015-09-07**
* Giga thumbnail refactor
* Removed
  - 'main_area_tabs_for_fucks_sake' - use Page.hasMainTabs();
  - details.LayersToShoot;
  - solan_sidebar_hack

**2.5.0 beta 2 2015-09-02**
* Create Asset hakke hacks
* ShotForm font size, ui tweaking
* Delete Note attachment (didn't work - disabled)
* ShotForm Copy/paste assets commands in Edit button menu
* Asset/tags bug fixes and such
* Bunch of open/close Note bugfixes
* Rollbar error reporting on Shotform save fail
* Trying very fancy shot actions/open_takefolder(): Implemented as class with logging and much niceness
* Qgrid - Fixed showing contextmenu on doubleclick
* backported api.db
* Change Hide Selected hotkey
* Hakke breakdown html list
* Added pasteBuffer dict (used by asset editor)
* 2.5/3.0 compatibility hacks
* sql: Table.columns() option to return relationships and/or column attributes
* Split shots script
* RV SESSION dont die when HUD fails. Added debug vars
* Repaired Version drag'n drop; dragdrop Take thumbnail; other dragdrop fixes


**2.5.0**

* PlayLists (basic version)
* Hakke Animatic:
  - Much improved system for importing animatics.
  - Uses Quicktime only - no image sequences
* Hakke Shot Form:
  - Big redesign and refactor
  - Assigning assets rewritten - used Asset records/TaEditor gui
  - Refactor; extract widgets to classes (webView etc)
  - Hakke assets
* TagEditor - lots of cleanup and refactor. Used with assets
* Nuke QRead updated for use with Kongsberg
* Shot page show assets
* Improved Create Asset dialog
* Rv:
  -  Improved Rv Quicktime playback
  -  Avoid Rv crash when missing audio
  -  rvio argument to PlayList.rvio_command(), PlayList.get_input() session() - avoid HUD error
* Search for Versions:
  - Set self.versions, self.files on SearchShotFolder class
  - Fix scan_scene - find_versions_on_disk returns list of versions, files
  - Various search for Solan mismatch comp dates
  - Added Versionfiles
* QTray gigaclean:
  - added launcher2 ui
  - moved most program launch methods to separate functions
  - general refactor and organise
* QGrid:
  - Dont show grouping menu when its ListView
  - Show checkBox on grouped item in grouping menu
  - Pass highlight arg to _on_data_edited(), _after_data_changed()
* Thumbnails/filmstrip: A lot of refactor, cleaning, extract filmstrip from movie
* Cleanup Shot right click menu:
  - Refactor and cleaning - move stuff into submenus, define actions better
  - Show Delete in Take/Sequence contextmenu
* Rename/move shot commands
* Fixed 'open selected version' action
* Backport create_entities
* Backport explorer, shot_columns
* query.filter(cls.retired==0)
* Fix showing Add Sequence button in Seq page
* Scan versions: Dont fail when renderdir path given with backslash
* Added selectedEntities(), enities() to menu class
* Hacky submit 5k denoise (Cappelen book)
* model cleaning - column lengths - getting ready to deprecate stupid columns
* Put page link buttons in scrollArea, some header ui/stylesheet cleaning; improve width of buttons
* Use a lambda, you eeeeddiot
* fastwalk() subdirs argument
* sql.execute takes precommit argument. precommit is bad
* Fixed building ui with Python 2.7
* logging w line numbers
* Project Page: Added path_archive, path_tape
* QT: Added setValue2 function - defaults blockSignals=True, useSetValueMethod=True
* Backport boring stuff from Qshot 3
* ui: Hide separator lines in MainWindow top header

--------------------------------------------------------------------------------
2.3.9
--------------------------------------------------------------------------------

**2.3.9-i - 2015-09-04**
* Open/close note cleaning and refactor
* Fixed showing contextmenu on doubleclick in grid
* Launch newly created Nuke files in Nuke 9; fixed backslash in license env

**2.3.9-h - 2015-08-28**
* Repaired Version drag'n drop; dragdrop Take thumbnail; other dragdrop fixes
* Rv Session dont die on HUD fail
* Copuple of bigfixes (grid selectedRows, shotcard when no cut_duration, @swallow)

**2.3.9-g - 2015-08-24**
* Rv bugfix: Was failing when playing shots with no Versions AND cut_in/out not set
* Added Statos Melky
* Removed 'In Production' submenu
* BugFix: QGrid is failing with default contextmenu. Added some debug data to see when it's called
* BugFix: Shot.load dont fail when filters is None
* Nuke QRead defaults to png for proxy
* Redesigned About Qshot dialog (two tabs)
* Avoid error when refreshing thumbnails on shot without latest_version
* Set qshot.__release_date__ (from versions.txt)

**2.3.9-e - 2015-08-24**
* Nuke Qread proxy default png

**2.3.9-f - 2015-08-21**
* Qtray write temp bat for Nuke, use args, not a million bats
* Set Kongsberg layers correctly
* Some sys.path issue with PyQt. Gotta fix

**2.3.9-e - 2015-08-20**
Nuke QRead for Kongsberg probably works

**2.3.9-d**
* Refactoring Nuke qRead to work with Kongsberg
* Refactoring config/layers.py
* Qtake wasnt loading
* Rv check if audio exists
* Added Hakkebakke Bakery props

**2.3.9 - 2015-08-18**
* Tags
* Svn bug fixes
* Asset Type completer bug fixes
* Rv overlay - switch size/color
* apps/sm_nuke/submit_pushcrop_to_qube.py
* Shot crop columns - sm_crop, lut, sm_anim2, sm_exposures, sm_take_count
* Solan offline filterBox
* Drag drop thumbnails
* Qshot wrapper
* projects/solan2/solan_scan_comp_folders
* Versions in ShotList was off by default
* Replaced Table.retired != 1 with = 0; removed Table.retired IS NULL clauses
* Toggle project: Hakke and Solan2
* Load: Only return custom search filter when it's active (not sequence, text search, etc)
* Use Rv as default playback app (was Quicktime, how lame)
* Wing debug button/menu
* Hakkebakke play Version movies w audio in Rv

--------------------------------------------------------------------------------
2.3.8
--------------------------------------------------------------------------------

* v14 - 2015-06-18 - Sync with 2.4-beta-10
  - SOLAN: Batch submitting cleanup to comp...
  - Dont show gui messages when in Qube
  - Pass filepath as env var
  - Set lut
* v13 - 2015-06-18 - Sync with 2.4-beta-10
  - Move versions (in addition to purge)
  - Scan/convert movie commands to clipBoard
* v12 - 2015-06-18 - Sync with 2.4-beta-10
  - Remove carl/eva cleanup comp hack
* v11 - 2015-06-18 - Sync with 2.4-beta-10
  - Was setting sys.path to qshot-dev, so rollbar failed
* v11 - 2015-06-16 - Sync with 2.4-beta-10
  - Odd er et Egg
* v9 - 2015-06-16 - Sync with 2.4-beta-10
  - Rollbar on all
  - Copy Submit batch Quicktime to QClipBoard
  - Published
* v8 - 2015-06-08
  - Use Nuke 9/3 chunks for denoise
* v7 - 2015-06-03
  - Fixed copy command - ae-oe-aa and visible columns
  - Intro docs
* v6 - 2015-05-27
  - Copy Scan For Versions command to clipboard
  - set master - fix if no 'main' folder
* v3/4/5 - 2015-05-26
  - Amnesty International hacks & fixes
  - Cleaned project menu
  - Separate Export Quicktime comp/render commands
  - QLaunch: Added Nuke icons; Nuke Studio
* v2 - 2015-05-22 (2.4 b6):
  - Batch export movie command
  - Only show main version number in splash screem/titlebar
* v1
  - Fixed framerange on X2/X3/etc takes
  - Rv playback audio relative paths
  - Show frame count in status bar Version info
  - Removed spaces to comma magic from text search
  - QLaunch: Start vanilla Nuke
* Lots and lots of Rv Stuff - added HUD, Djv
* Search for multiple shots in SearchBox
* Added Knutsen FixShots column/FilterBox
* Set font size
* Some kind of handles playback modification - not sure
* Refresh version thumbnail from Shot context menu
* Added QConfig gui to Qtray
* Added shot_commands.py - moved exportMovieWindow there
* Added hacky Knutsen ShotFix column
* Repaired Contrl+E hotkey (MovieDrop)
* Added move version script
* FilmStrip: Goddamn aspect ratio fail - i give up


--------------------------------------------------------------------------------
2.3.7
--------------------------------------------------------------------------------

**2.3.7 hotfix 12 2015-05-12**
* Fix TaskBox height
* Fix Explorer on Asset page
* Added QConfig to Qtray

**2.3.7 hotfix 10 2015-05-07**
* Fixed submit Quicktime movies bug
* Database restart docs
* xsheet extract bugfix
* Shotcards: Moved a bunch of inline styles to css
* Shot menu Dragonframe submenu w xsheet actions; removed Create Xsheet command
* Xsheet fuckup
  - Added xsheet_audio_offset filter
  - Added columns: xsheet_created, audio_created, xsheet_audio_offset
  - Added editorial task statuses: audio_xsheet_error audio_error audio_fixed audio_correct
* qgrid.delgates: Stupid hack to color highlight Solan xhseet/audio dates
* 2.3.7: Tag all KeyErrors - still cant find the one
* api: Improve expand_shotname; understands q001.0, s001.0 (use qconfig.is_sename() etc)

**2.3.7 hotfix 9 - 2015-04-29**
* Qread: Load rainsplash etc - and custom,fix and fx layers
* Some Spyder shell fixes
* Fixed stupid bug when setting master version on q098

**2.3.7 hotfix 8 - 2015-04-21**
* Fixed import of qshot.apps.sm_schedule.schedule_weeks

**2.3.7 hotfix 7 - 2015-04-21**
* Mega nice Qtray improvements
* Combine TaskStatus and Solan Weekly
* Fixed Solan failing in MovieDrop
* Dont die on +4+300; and remove it
* Ask before submitting crop jobs
* Bugfix: ScheduleBoard dont fail to paint when no status set
* MovieDrop fixes - Solan dropped jobs, some Imagemagick identify, were failing
* SpyderLibShell: Set globals; parent to mainWindow; show friendly message

**2.3.7 hotfix 6 - 2015-04-20**
* Use c:/qvisten_pipeline/python/qube_api
* Submit crop jobs to sm, omit hq
* Huh? Where did the offline step go?
* __doc_version__
* Movie toolbar convert quicktime command
* Palette Button color 70, not 65

**2.3.7 hotfix 5 - 2015-04-16**
* Added Qshot Conform docs to Release Notes

**2.3.7 hotfix 4 - 2015-04-16**
* Comments in tripletex_hours
* Copied CutPage from 2.4, but hidden
* Tried Note panel refactor of open/close buttons widget, but crashy
* Crop icon for Submit Pushin/Crop menu command
* Added ShotPage menu command to launch 2.4 CutPage
* Rollbar - swallow stdout

**2.3.7 hotfix 3**
* Rollbar on my machines
* Fixed error in Task History query
* Separate Debug menu class

**2.3.7 hotfix 2 - 2015-04-09**
* Fixed Select All on movie page

**2.3.7 hotfix 1 - 2015-04-09**
* Fixed stupid Note load bug - ask for width, not visibility. Added new LoadManager class
* task summary survive error in eval'ing metadata (database column was too short)
* Moved gui.main.Config to new main_config module
* Qtray conform button
* Added offline task step to Knutsen; still hidden in gui


**2.3.7 - 2015-04-09**
* Solan push/crop
* Added Cut page
* qshot.EXECUTABLE
* Trying to fix KeyError when editing grid
* Maybe fixed double load error (when clearing seqlist in shotpage)
* Improved History query - date filter works and dont skip retired
* Show History for one column
* Moved gui.main.Header to new module
* Scan scene - dont do new queries when resolve argument is a Take instance
* model.Shot - added lut and metadata; add_tag(), add_data()
* model.Movie - added width, height, khz, ratio
* fixed reader.add_master_version_to_shot() inject_thumbnail; probably not needed
* Added steps and columns arguments to reader._fetch_linked_tasks()
* MovieDrop - Export ONE movie was failing because _full_path no longer set


**2.3.7 beta7 (changes since beta 6)**

* Load shot in main window from ScheduleBoard
* Fixed save prefs bugs on Version page, Gallery toolbar, etc
* Fixed closing tickets
* Added Create Xsheet command to shot page context menu
* Ran Purge on Knutsen
* Bunch of solan_temp project hacks
* Goddamn model_sort BUG:
  Sometimes passed thumbnail dict as sort value
* Version page auto_load fix
* Set initial step in SeqlistFilter to Shoot, not All, on   Solan
* Fixed Shot page double load bugs
* Added cut_order to shotlists
* Added Qtray to mainwindow header
* Fixed double history bug
* Path.rename() - Raise if renaming to a path that is already a folder,
  to prevent accidental folder deletion
* Added Path.renamefile()
* create_xsheet() - make backup of existing xsheet
* Scan denoise/cleanup probably works
* Lots of doc
* Started Rv branch (huds)
* Repaired sessions table (MyISam with no PK)
* model.Task - auto set link_type validator on asset/sequence/shot_id

**2.3.7x**
A shitload of stuff

-------------------------------------------------------------------------
2.3.6
-------------------------------------------------------------------------
**2.3.6g - January 18**
* Fixed Alvaro's Copy/Paste note bug
* Finish shoot - only set Shoot Done on InProgress/Approved takes
* Status cell delegates not lazy
* The bug report had a bug

**2.3.6f - February 16**
* Much improved auto set layers on Knutsen
* Refactored get_environment()
* Added session table; save each session to db
* Nuke submit render: Submit selected writeNodes to Nuke
* Importing new animatic versions on Solan
* Submit denoise refactor - refresh take before submitting
* Refactored Nuke launching on Solan - support more versions
* Added Shot.splitscreen column
* get_versions() - filter out omt purge statuses, include NULL status
* refresh sequence thumbnail command
* Show correct shotweeks
* Added denoise to Steps3 so they sort correctly
* Much prettier sequence cards
* Fix audio fail when playing from MovieDrop
* Fix box/card size slider showing on load
* Repaired Gallery render summary column
* Nuke: Deprecated neatvideo and sapphire render groups

**2.3.6e - January 22**
* Fixed Alvaro's version scan bugs
* Fixed playback by step on Solan2 (denoise missing from config.Steps)

**2.3.6c**
* Restored 'Load Shots in Sequence' in Knutsen shot contextmenu
* Fixed a bug that made the tabs at the bottom of the window display the tasks,
  versions etc from previously selected shot if the newly selected shot had none
* Fetch animators from database for display in Qtake menu. Added get_animators() function

**2.3.6b - January**

* **TaskStatus**:
  - Select corresponding tasks in main Qshot window.
  - Consolidated menus and buttons to use same action.

* **QGrid**:
  Mega improve and refactor model sorting. Works with individual rows AND group rows
  - selectRowsById() takes highlight row argument
  - repaired setting task grouping from toolbar
  - Added Controller.setTaskGrouping()
  - Extracted task grouping (get groupValue, groupSortValue) to _getGroupValues_groupingByTask()
  - Passing caller down to setupModelData()
  - Show entity type in group header
  - Passing caller to
  - Sort statuses correctly

* **Task sidebar**:
  - Fixed statuses not being passed by box queries on initial load.
  - Slightly improved saving task box state.
  - Set clearButton correctly when first loading gui with saved settings
  - Fixed sorting in filterBoxes (status/step)
  - Fixed Step filterbox icons (Use Steps3)
  - Cleaned restrict to active projects
  - FilterBoxes use raw query

* **Jump to Shotlist**:
  - Dont load previously saved selection first
  - Load all sub panels
  - Highlight selected rows

* ProjectCache refactor - get all projects that are active, not just those with tasks
* Fixed sorting seconds (Shot.seconds cell class)
* Fixed instaLoadTasks when grouping by tasks in Shot/Asset list (not sorting)
* Improved CreateUser gui. Show location and info fields etc. Made new ui file
* No annoying Unsaved Changes message when filling Project details form
* Stupid Christmas mp3 player
* Solan Week Schedule: Compensate for Christmas vacation; first shooting week of
   2015 is 17. Moved logic from schedule.py to scedule_weeks.py
* Qshot shottasks csv dump - include remaining day
* Fixed instacrash when passing reference to page in page_selected signal
* Submit renders with Nuke 9
* Parent TaskHistory to MainWindow; index on EventLog.entity_id - add to model!
* Removed Project.name from repr(); too many unicode problems
* Cleaned Qtray/Qlaunch
* Refactored ConfigMenu/scheduling stuff a little; moved to submenu
* Nuke 9



--------------------------------------------------------------------------------

2.3.6 - December'ish

* Quicktime page
* Sequence filmstrip thumbnails with all shots
* Taskfilters 'is_not' operator button
* Taskfilters clear button
* Task summary - lots of clean and refactor;
  moved to apps.schedule.task_summary; save as html
* qth.getComboValue() - works correctly when combo has no lineEdit.
* RollBar logging (no goodie)
* Seq tasks - Knutsen include Sim tasks
* Sequence filmstrip thumbnails
* Switched gallery to using api.gallery for creating records/thumbnails
* Which version of set_main_take?
* Fixed project page contextmenu (jump to project)
* Hacky hide subtabs in Project Overview gallery tab
* take is dict, you twat
* Added a lot of step and status icons to resource
* More and darker qt resource task/step icons

--------------------------------------------------------------------------------

2.3.5c - December 9
never released
* Drag drop shots and versions from Solan into Nuke works
* Added Quicktime page beta
* Automatically set main take on each shot on Solan
* Disable header while page is loading. Prevents layouts on top of each other bug

* Fixed sending mail, use QThread
* Sequence tasks - works on Solan
* Sequence tasks - fixed ugly fin bug (martina)
* Stupid repairs and bug fixing on refresh_takes. Catch exceptions when batching
* retire_take() also unsets sequence. Retired all take fuckers properly
* Couple of things copied from OpenStack sqlalchemy utils
* Set animator/dop on all tasks (Morten)
* Show shot tags in take page
* Added comp week to ShootFilters
* Merged innocent things from 2.4 for easier diffing
* Disable header while page is loading. Prevents layouts on top of each other bug
* Don't skip vfx step when playing by date/step - just put it last;
* Avoid error when play by step and step doesnt exist (denoise).
* Doing Nuke QuickFilter buttons. Not done; hidden from user
* Added Shot.tagstr to take page
* Fixed bug on ShotCards when no thumbnail set (Hugo)
* Don't auto-set main versions to anim1 in scan_scene
* Added ShotLink_mixin to sql.base classes
* Show correct shotcount/total frames when filters are on
* Bunch of scan denoise/cleanup fixes
* Separate qgrid.view_dragdrop module
* Only set shoot week when take has started for real
* refactored _resolve_things() - take more arguments. Optional

2.3.5b - November 27 (deployed to Solan compers)
* Notes ImageViewer - fix fit/resize buttons; was expecting user to have clicked the image first
* Notes: Doing Note revert annotations/delete attachments. Gui done, need logic
* set_seq_tasks() works on Solan,
* Updated show_stacktrace() to work with new MessageDialog
* Add Spyder for real, fixed shell
* Added a bunch of debug, error messages and Spyder shell support for Alvaro's note bug
* Set sqlalchemy version in sys.path in more places
* Fix fit/resize buttons; was expecting user to have clicked the image first
* Show comp quicktime if it exists (i hope)
* Show Shoot or Denoise version in Take page (was showing only shoot versions)

2.3.5 - November 21

* Rearranged Solan Shot/Take context menus; added Nuke commands
* Show database connect error on startup
* sql.model error_callback() - sends errors back to qt gui
* sql.model connection pooling
* Reselect rows correcly after sorting - model emits beforeSort, afterSort
* Show db commit error dialog
* Save/restore grid selection
* Select matching shots when doing Jump to Shotlist
* Step3 column; sorts correctly when grouped
* Added block & focus to sequence tasks
* Separate function for Solan shot columns; dont show with Knutsen
* Shot columns tooltips
* Fixed stupid sequence_id bug in scan_versions (frode)
* Play Sim when playback step is Date
* Upgraded SqlAlchemy to 0.9.7
* Ensure we use *our* version of SqlAlchemy
* Task page fetch less shot columns
* Shot text query dont use Solan breakdown columns
* Ugly hacks to export Solan quicktimes with Version frame numbers and no v001
  in output filename
* Moved select_rows_by_id() to viewManager
* Sidebar.clear()
* Pass version data to MovieDrop
* Deprecated signal_database_error
* Scan versions also searches for cleanup versions
* qt MessageDialog class
* Import correct SqlAlchemy version
* Fixed fit/resize buttons in ImageViewer
* Show comp Quicktimes in SHot details if they exist


Use outres on Solan rvio jobs, not resize. Started implementing text overlay, wait til later
Rv session file crop
Hide silly solan task steps ('animatic','resize','denoise')
Select random splashscreen
Added conform error fixed status
Misc solan denoise/cleanup quicktime hacks
Add version to arguments for MovieDRop. What a silly place to put this function
Dirty ugly hacks to export Solan quicktimes with Version frame numbers and no v001 in output filename
Clear ALL filters when using jump_to
Added Sidebar.clear()
Delete old saving grid selection
Restore selection properly after sorting
Addded handle_error to sqlalchemy session. Doesnt do anything
Less search columns in shot text search (no Solan breakdown data)
Use Step 3 in TaskStepColumn (Task/Note)
Solan 'Search for Comp Versions' also searches for cleanup versions
Removed scan resized folder command



--------------------------------------------------------------------------------

2.3.4e - November 19
* Fixed Solan qread loading of planned takes
* Solan Qread, catch path errors
* Sequence Tasks work


2.3.4d - November 19
* Added denoise column to shot
* Optional dont group_by on shots filtered by tasks
* Repaired Knutsen sequence status
* Repaired Solan auto set take dates (almost)
* New TaskStatus; ported down from 2.x
* Tripletex fixes - Set remaining to bid_days if no hours worked

2.3.4c - November 18
* Cheap and ugly version loading hack (plate v002)

2.3.4b - November 17
  NEW FEATURES
  * Solan Nuke commands from task summary right click
  * Solan Nuke templates work with cleanup, X2
  * Solan cheap X1 X2 hack

  BUG FIXES
  * Repaired and/or operator on TaskFilters. Works when using table aliases
  * Fixed get_assets_in_project() (not in use)
  * CheckBoxCombo: setValues3 also sets multi values in lineEdit()
  * Fixed shot sidebar saving prefs. Stupid typo
  * Fixed saving task page column prefs

  BEHIND THE SCENES
  * Lots of api task unittests; find shots by tasks api. All passed


2.3.4a - November 15
  NEW FEATURES
  * Denoise
  * Solan Nuke commands from task right click, adding Solan nuke app; misc denoise balooba
  * Misc hacky fixing of Solan FileExplorer, showing Sim and Vfx folders on Knutsen
  * Solan Nuke commands from task right click, adding Solan nuke app; misc denoise balooba

  BUG FIXES
  * Fixed bug with going to output_comp folder in Explorer tab on Solan
  * Tripletex Fredrikstad bugfix (task.bid_days not set)
  * MsProject sync: Fixed bug with seq task titles with .5 in shotname
  * fixed output comp folder in ExplorerWidget on Solan - set_shot_solan2()

  BEHIND THE SCENES
  * Added denoise/resize as task steps and playable steps
  * Very cheap exposure hack

================================================================================

2.3.3 - Oct 30
* Notes
  - Lots and lots of Notes bug fixes
  - Copy/Paste notes
  - Tear off Note panel
* Playback: Set handle length
* Tripletex
  - Extract data from Tripletex
  - Set default bid days
  - Show worked/remaining days in Task summaries
* Takes
  - move_takes__fix_version_paths
  - Extract cut in/out from take.xml
  - Submit Nuke denoise
* Added Activity table
* Move takes to server
* Add Comp Week filter
* Fixed Knut's clear entitylist2 bug
* Knutsen remove fx step
* Solan schedule work on Sundays
* Task summary painting
* Raw 2 exr improvements. Standalone cr2 to dng/exr
* Fixed 1 frame audio errror on Solan
* Added Local Purged column to take page/tab
* Move takes works. Fixed error when attempting to use Planned take for getting path
* Added timing debug printing # REMOVED
* take columns - started/finished
* deprecate stupid typo
* Shot details - fix loading thumbnail when selecting new seq (inject thumbnail issue) - merged 2.3.3-2x
* Make sure the Show closed notes checkBox is visible. It was being hidden by showhide_all() when all notes are closed
* Fix form disabled when closed is currently selected and adding new note (martina)
* Bug Report: Fix stupid screengrab bug when launching standalone
* Added conform_error status to editorial
* Re-enabled extracting start/end frames from xsheet
* Autoset shoot_week when scanning new takes.
* Fixed error when attempting to use Planned take for getting path
* Take: local purged column
* Reader: Deprecated old add_master_version() - no longer in use
* Load ExploreTabs with _load_folder() method
* DELETED old sql find

api.find            - Fixed bug w magic argument when BinaryExpression is first argument to api.find()
apps.convert_frames - Use global config to define Qhot version to load from the server (Qube etc)
apps.bug_report     - Fixed screengrab bg, was maybe stopping emails
apps.qtray          - Show qshot-dev with other versions
step_status_config  - Added Conform Error editorial status
take_menu           - move_to_server()
dragon.scan_scene   - extract cut in/out; broken

--------------------------------------------------------------------------------

2.3.2c - Solan only - Oct 30
Auto set week number when shot starts shooting
Fixed missing version bug in reader

2.3.2b - Solan only - Oct 27
Fixed single frame audio bug in Rv

2.3.2 - Solan only - Oct 24
* Rv playback even MORE officially supposed to work
* Editorial task statues
* Open Qtake fixes (knut)
* Search for comp versions on Solan
* Added BeyondCompare to Take menu
* Show file size on Version page

--------------------------------------------------------------------------------

2.3.1 - Solan only - Oct 15, 2014

  * Rv playback officially supposed to work
  * Solan schedule - added charts thing
  * Added "Jump To" menu command to Take page
  * Working on Solan move takes local>server
  * Qtake
    - Fixed annoying aperture bug when creating take
    - When selecting a take and launching Qtake, that take is loaded automatically
  * Shot Page
    - Rearranged columns
    - Column colors
    - Added Solan Shoot filterbox
  * Thumbnails
    - General cleaning
    - Moved refresh_thumbnail commands to api.thumbnail2
    - Moved thumbnails to NEW qshot_storage structure
  * Launcher
    - General cleanup and niceness
    - Added Tools button menu
  * Disabled thumbnail subprocess - too unstable
  * Version: Don't set clean layers to Master
  * Fixed stupid disabling of database events.
    Was stopped whenever someone refresh thumbnails.
  * Added more shot columns to Take page
  * Paint week number in Shoot task summary
  * Fixed ExploreTab in Take page. Doesnt work with UNC paths
  * Qgrid
    - HideZeroCell
    - Misc FilmStrip cleaning and rearranging code
    - Testing local checkout of thumbnails. NOt at all done
    - Removed old getColors method
    - Show/hide multiple columns (from columns menu)
    - Control-Alt-click hide columns
    - Submenus first in column visibility menu
  * Debug
    Solan/Knutsen window header colors
    Added Spyder shell, docbrowser, dict browser
  * knutsen_check_edl_lengths, knutsen_check_edl_missing
  * Added solan_set_master() to sql.maintenance
  * Almost fixed OpenAlea framePlayWidget

--------------------------------------------------------------------------------

2.3 knutsen final - Oct 15, 2014
  * Nuke refactoring
    -Cleaning
    -copied qube_submit to Qshot.
    -Works with Nuke 8
  * Launcher for Knutsen
    -Select what version to launch of Maya, Nuke, Qshot
  * Maya
    - Playblast with handles
    - Playblast window remembers settings
    - Fixed Restart Blast command
  * Rv playback with handles; works with audio
  * Task Status:
    - Single tabbed gui with all projects
    - Separate window. Removed from Qshot gui - start it from Launcher
  * Show shoot status in TinyBoard
  * Move shots command in TinyBoard
  BUGFIXES:
  * Repaired Open Take folder command from shotlist context menu
  * Disabled thumbnail subprocess.
  * Added status column to versions page
  * Scan versions bug fixes
  * Fixed Take tab reloading
  * Fixed shot/anim folders in ExplorerWidget. Added editorial, light dir
  * Bunch of Solan scan take folder bug fixes. Works with cron tasks
  * Fixed thumbnail bugs, but still more
  * Disabled extracting head/tail from take.xml
  * Repaired knutsen export Sequence quicktimes. Cron job
  * Avoid annoying decrepation warning from MySqlDb in Python 2.6
  BEHIND THE SCENES:
  * Making Notes work in Rv
  * Api: Query result class.
  * Note test
  * Define sql events exclusion on columns

--------------------------------------------------------------------------------

2.3 beta - Sep 25, 2014
  * Whole conversion pipeline works (first pass)
  * Playback with handles; playback whole range
  * Submit takes to footage pipeline from gui
  * Rotate take, shot, version
  * Show frame count/seconds in group headers on shots
  * QuickFilters
    - Changed status button colors
    - Clear button
    - Save settings. Restore not working yet
  * Qtake:
    Removed stupid old stuff
    Set status button colors based on shoot task/stake statuses. Not working yet; disabled
  * api.thumbnail: Commandline refresh thumbnail
    Filmstrip commandline
  * Don't set updated auditing fields when Qshot admin is doing things, or maintenance scripts
  * Improved q2ms_shot_schedule_to_csv for Georg
  * Martin laptop on wireless hack
  * api.find take linked as argument
  * Quick junp commands - from task to shotlist, Versions to shotlist
  * Filter boxes blue when active

--------------------------------------------------------------------------------

2.2.9 - Sep 2013
=======================
**FEATURES**
 * Local shooting
 * Mega overhaul of gui for setting take/shoot status
 * Solan weekly schedule web page
 * Added Jump to Seqs/Shots to shotlist menu
 * Rotate thumbnails
 * Rv:
   - Rotate playback
   - Rv switch 1k/5k/raw
   - Play with 1.85 matte
  * Hold down the control key to show default menu
  * Multiedit cells (str int float)
  * Show check/uncheck actions on checkBox (bool) cells
  * Show ALL notes on task
  * Show related shot data in Take grid (join along path)
  * Added shoot_started, shoot_approved, shoot_finished
  * Very basic weekly reports on Solan
  * Cleaning Open Shot folder command
  * API: Query.include_ids - add union to query to force loading specified ids.
    Passed down from EntityGrid.load/reload - needs to be implemented on all reader functions
 * Bug reports with email and screengrabs
 * New gmail mmodule.
 * API: note attach_image()

**BUGFIXES**
  * Rename selectionChanged signals to selectionChanged_DATA. Waste of time.
    Adding selectionChanged_VIEW; only passes view
  * Refactoring getColors, using cached colors
  * Timing main delegates methods
  * Highlight updated cells when injecting from Solan popupmenus (tod, loc etc)
  * Calls from qshot to open qtake all go to one place
  * Solan1 play takes fix
  * Rv play takes fixes, play hq
  * Details subpage pass on signal_command
  * Solan Shot Details subpage grid pass on signal_command
  * Cleaning columnConfigs, auditing, inject
  * Api Task create_if()
  * API: note attach_image()
  * Version master, show checkbox
  * Use status as default task sort
  * Solan: Status Buttons set taskfilters (hacky)
  * Grid.load_progressively > emit_data_changed
  * Loading in Note page sidepanel had dies. Hacky fix
  * ProjectPaths: Hack fix solan2 rootdir
  * Fixed reload when solan quickfilters are active
  * Reload shot grid AND take subtab after finishing shoot
    * Thumbnails/filmstrip rotate
    * Make cells NOT copyable option (not tested much)

--------------------------------------------------------------------------------

2.2.8b
=======================

  * Qtake remember settings
  * Lots of QuickLink fixes
  * Solan quicktime playback (including shots)
  * Better deploy system (version based)
  * Totally disable desktop.ini/system folder
  * Fixed goddamn statusbar info delay bug.



BACK IN THE DAY (svn):
=======================

6626 - 2012-02-01 - qCut first beta release
6716 - 2012-02-17 - publish to beta (filmtracker qCut)
6791 - 2012-02-27 - publish, fix svn url
6878 - 2012-03-14 - qCut 1.1
6886 - 2012-03-15 - Misc qCut tools
7139 - 2012-04-23 - qShot 1.2
7230 - 2012-05-24 - qShot 1.25/1.3 - publish to beta
7316 - 2012-05-29 - publish to beta
7327 - 2012-06-04 - qShot 1.25/1.3
7338 - 2012-06-07 - publish to beta (qShot syncing)
7396 - 2012-06-12 - publish to beta (qShot bugfixes)
7458 - 2012-06-20 - publish to beta (qShot 1.3.1 w beta quicktime export)
7468 - 2012-06-21 - publish whole darn thing
7531 - 2012-06-26 - publish to beta (sdict, lots of rvio fixes)
7568 - 2012-06-29 - publish to beta (qShot 1.3.1 final, solan qTake)
7586 - 2012-07-01 - (qShot 1.3.1 final, 1.3.2 dev, solan qTake)
8081 - 2012-09-03 - publish to beta - giga update - qshot 1.5 etc.
8168 - 2012-09-19 - publish to beta. qShot 1.5 solan alpha release, quicktime export fixes
8172 - 2012-09-24 - publish to beta. qShot 1.5 nuke template, exportGui settings, misc
8176 - 2012-09-26 - publish to beta. bugfixes, moved qbrain, comp playback
8220 - 2012-09-28 - publish to beta. bugfixes, right click to open footage folders, get rendered footage correctly
8223 - 2012-09-28 - publish to beta. nuke writeNode hack
8233 - 2012-10-01 - publish to beta - qshot 1.5.1a - seq page, comp thumbnails
8251 - 2012-10-03 - publish to beta - qshot 1.5.1b - rv export kinda works
8260 - 2012-10-03 - publish to beta - qshot 1.5.c
8282 - 2012-10-03 - publish to beta - qshot 1.5.d (threading, shotgun omit)
8300 - 2012-10-03 - publish to beta - qshot 1.5.e - fixed solan Shot rvio export
8346 - 2012-10-10 - publish to beta - qshot 1.5.2 beta
8359 - 2012-10-10 - publish to beta - made a mess, solan nuke back in action
8421 - 2012-10-17 - publish to beta - pelle nuke glory
8476 - 2012-10-23 - publish to beta - qCut/qShot aspect ratio
8482 - 2012-10-23 - publish to beta - overscan, playblast, playlist fixes
8520 - 2012-10-29 - publish to beta - qshot 1.5.3 golden master
8547 - 2012-10-30 - publish to beta - qshot 1.5.3 final (?) - morten testing
8563 - 2012-10-31 - publish to beta - qshot 1.5.3 final
8760 - 2012-11-23 - publish to beta - qshot 1.6.0 beta - qRead 1.1
8789 - 2012-11-28 - publish to beta - qshot 1.6.0c
8817 - 2012-11-30 - publish to beta - qshot 1.6.0e
8870 - 2012-12-03 - sync beta and release
8906 - 2012-12-13 - Synced beta and release. Publish 1.6.1a to beta.
8945 - 2012-12-20 - Publish 1.6.1c to beta (task columns).
8945 - 2012-12-20 - Publish 1.6.1c to beta (task columns).
9078 - 2013-01-10 - Publish 1.6.2 to beta
9111 - 2013-01-17 - Publish 1.6.2c to beta, nuke bugfix stuff
9156 - 2013-01-23 - Publish 1.6.2d to beta, and rest of shit
9165 - 2013-01-24 - Publish 1.6.2d to Release AND Beta
9243 - 2013-02-04 - Publish 1.6.2f to beta
9262 - 2013-02-04 - Publish 1.6.4a to beta (slightly older)
9302 - 2013-02-12 - Publish 1.6.4-b3 to beta; reverted 162 to release version
9320 - 2013-02-15 - Publish 1.6.4 for real
9440 - 2013-03-04 - Publish 1.6.4 b2 to beta (playback options)
9589 - 2013-03-19 - Publish 1.6.5 to beta
9610 - 2013-03-22 - Publish 1.6.5
9740 - 2013-04-24 - Publish to beta, minor updates
10230 - 2013-08-14 - Publish to all. qShot 2.0 and stuff.
                     qShot 165 repaired. Better Maya startup.
                     Havent maintained this log for a while,
                     sorry.
10305 - 2013-08-15 - MovieDrop, qShot Projects work - 2.0 is default
10365 - 2013-08-22 - qRender PySide, qshot 2.0 in maya
10406 - 2013-08-27 - qRender maybe fixed
10612 - 2013-09-20 - publish to beta;
                     qrender Arnold version, mega nice qShot
10831 - 2013-10-21 - Published qShot 2.0 to current. First real beta release
10921 - 2013-11-12
11340 - 2014-01-15 - PUBLISH qshot 2.0.1
11403 - 2014-01-22 - PUBLISH qshot 2.0.2
11455 - 2014-01-27 - PUBLISH qshot 2.0.4 to beta
11477 - 2014-01-29 - PUBLISH qshot 2.0.4
11689 - 2014-02-19 - PUBLISH qshot 2.0.7/2.1 to beta
11767 - 2014-02-24 - PUBLISH 2.1
11953 - 2014-03-19 - PUBLISH 2.1.1
12090 - 2014-04-02 - PUBLISH 2.1.2
12218 - 2014-04-14 - PUBLISH 2.2 to beta (Maya only)
12340 - 2014-04-24 - PUBLISH 2.2 to beta
12143 - 2014-04-07 - PUBLISH 2.1.2c, a few things unsynced above
12436 - 2014-05-02 - PUBLISH 2.2.1
