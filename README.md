qshot
=====

The pipeline that ate Tokyo

3.1
November 2020 - Kardemommeby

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







KARDEMOMMEBY QTAKE: Fixes to creating take for Kardemommeby in QShot 2.7
5f470287 - Update Qtake for Kardemommeby
3e2cb59a - Launch/kill DragonFrame commands
9ad38541 - 2.7.10 - Kardemomme shoot test
a11bd0f4 - QTake fixes
85ace722 - Takin' out the trash (Qtake)
05ee68af - QTake cleaning
512c06f4 - Updating QTake for Qshot 3.0
9c68628c - QTake cleaning
50e7ae98 - SLATE BRANCH - Added lots'a columns to table; unittests; batch create slates from ShotGroups & Shots
97d6eb31 - Added Slate page
c692e9e8 - Added Skate task type, steps
cd7e1e01 - dev > feature/slate
a0e39b89 - Slate - pretty columns
086cd5d1 - Slate subtabs
0367ceb3 - Slate Sidebar - some fixes to tags FilterBox to make it work w diferent attrs
4eea826a - Slate Rv playback
f269028e - Slate fixes
4d45cd44 - .
763f2fb9 - Release 3.0.2-beta1 to Angel
1302bbc2 - dev > feature/slate
0018da80 - 3.1-beta2
8cb225c4 - QTake: Save bunch of metadata when creating take, and pass it to shoot_server.py. Printing bunch of data each time a frame is shot
c9675405 - qtake
43564b83 - Dragon shoot scripts: Pass json from client to server, lots more data
efca913b - Merge branch 'feature/qtake' into feature/slate
08b018b6 - fixes
ad550e9b - Create take interation test and cleaning/refactor...
0495a32c - Create take interation test and cleaning/refactor...
d35a7c35 - Deleted old way of creating take record in db - while running scan_takedir().
910e42c7 - Removed SM audio functionality (don't need it on Kardemomme)
5d9478fd - Takin' out the trash (lots of old SM stuff)
53a26259 - Local shoot hacks
5e308cf6 - RV: Don't show shot huds on takes
0635e793 - Bufixes on Kr-SM01 (very exciting server room shoot)
91cfc420 - api.take - Cleanup create/update take functions; reamed create_if > _update_or_create_take()
f29394a4 - QTAKE: Start redsign of QTake gui - lots of cleaning; split out old version
2e0335d3 - .
3905a7b9 - Started new Take widget for QTake
8e89d581 - Moved Qtake from qshot.programs.dragon.create_take_gui to qshot.sm.qtake
3140448f - QTake: Starting new Slate form gui
07eed2a9 - 3.1-beta3
62d62f0c - Merge branch 'feature/slate' into develop
9e578da0 - Show both old and new Qtake
14f3b6ed - Slate page form (adapted from Candidate form - not fully implemented yet)
b90a894b - Added bunch'a columns from Take to Slate
0e6be7a8 - QTake: Moved SlateForm to separate file
9bb46f0b - QTake: Populating SlateForm works
69592c66 - .
28f2f3f6 - Show new QTake/Qslate gui
cac0f1fe - QTake/QSlate - loading new funky gui, from Shot, Take and Slate pages
413c805f - Release 3.1-beta4
4b95b0a3 - Merge branch 'master' into develop
33c71034 - Merge branch 'develop' into feature/slate
<https://github.com/qvistenanimation/qshot/commit/b77961d86a4f53b96859b221…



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

------------------------------------------------------------------------------------------------------------------------------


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

* 3.0 beta 49e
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

