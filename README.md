qshot
=====

Now with new and better bugs

##3.6.4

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

##3.6.3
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


##3.6.1

* Gather RollBar debug info for delegate fails
* Added Qlaunch button to header
* Removed Qtray - it is now a completely separate package
* Updated purge_frames script for Kardemomme
* QLoad: Merged changes from api/3.7 branch
* Extracted snapshot to new QSnap package
* Nuke/PySide fixes
* QDebug: Sync qshot.lib.qdebug and standalone qdebug package
* Page debug menu


#3.6.0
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

  
##3.4.8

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
  

##Qshot 3.4.1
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


#Qshot 3.4.0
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