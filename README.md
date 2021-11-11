qshot
=====

Now with new and better bugs

3.6.0

3.6.0b
* Rv playlist: Avpid error when some shots have deferred versions
* PopupMessage: Don't show outside window boundaries
* Bug: QTreeView.indexAt fails when selecting lower part of a row
* Fixed saving tasks rom Gallery ImageViewer
* Clean fm sync users a little


* File Browser, file loading:
  - Explorer launch commands: When double/right clicking Houdini, Maya, Nuke. Usd files,
    they are opened in correct environment through qstart/studio.env
  - Explorer: Deleted old explorer2019; Copied new. clean Explorer widget from Spyder 3.3.6
  - FileBrowser: Double click in to launch with qstart; added browser to Gallery page
  - Launch UsdView/Houdini commands

* Split animatic imseqs into separate shots; export mayamovs to imseq; some animatic playback fixes
* PopupToolTip - Show popup above mouse


Beta 14:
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


Beta 13:
* Submit cache: Added 1.8.3 and dev, warning if qcache older not found
* Moved AngryBobby to qdebug.widgets.TracebackDialog
* QClock 
  - toolbar hack: We have different needs in Work Page and QClock gui, so just 
    inject additional widgets into toolbar when running QClock
  - Exclude Helt Super 2dfx assets from AssetBar, subclass OmniBar asset loader
  - Exclude omitted seqs from SeqCombo
  - Work tabs on User and Task pages
  - qclock_gui.submit_to_core() from QClockWindow; 
  - right click command to sync hours in TaskWorkpage
  - Add asset data to TaskWork entries
  
* Merge Qgrid 2 / 3 - set qgrid2 as default
* Added Page.runCommand() - fugures out on its own which function in qshot.actions to call
* Mega clean Qshot's QClock/Qore pages - added date filtering and stuff.
* Added animatic2d step

  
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
  
3.4.8
----------------------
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
* Play in VLC command for animatics
* Fixed VLC movie loading in Info Panel on Kardemomme/Super
* Basic Playlist beta
* QuickPlay beta
* Cleanup version columns - added bunch of mov and imgseq metadata columns
* Fixed Rv Compare Selected
* Ugly Hackfix playing versions when path_base is mov (frame range error)


Qshot 3.4.6
----------------------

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
-------------------------------------------------------------------------------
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
