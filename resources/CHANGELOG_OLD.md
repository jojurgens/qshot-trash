#3.12.4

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