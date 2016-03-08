"""
BETA 1
* Moved APP.execute_command, screenGrab, to publish_scratch
  renamed integrator command - 'integrator_open_file'
* ToolBar in mainWindow
* MAYA SNAPSHOT
* 3.0
* Create//open file, create thumbnail, works inside Maya
* Commands - much improved, refactor, works outside Maya
* Set project, save settings, on APP
* command_delegator on app and engine, implemented for DebugMenu
* Publish thumbnail/ScreenGrab works
* Fancy new screengrab
* MEGA ADDING APP/ENGINE
* Context also takes filepath
* PublishWindow debug menu
* QGRID selectRowsByKey() - select by code etc -- highlightCells not working
* create/open refactor/clean with signals; logPanel
* Use Qt signals for file creation etc
* Create/register new files on doubleClick
* DOING API.PUBLISH
* Moved AssetToc to sidebar.py
* Moved register_workfile, register_publish to api.publish
* 3.0: Moved publish test 3 from projectpaths/work
* Renamed publish.hooks to integrator
* added Context
* PUBLISH hooks: Separate methods - create, open, save, etc
* Starting hooks/actions and fanciness
* PublishWindow beautiful Asset toc w Tasks
* Maya publish kind'a works. Showed it to Raymond
* Hacky implementing qshot.qt.tank.debug - monitor_qobject_lifetime(); set objectName on qgrid model/view
* PublishWindow works in Maya, scheme error
* 3.0: PublishWindow WORKS (only ProjectFile panel, though)
* thumbnails; doing summary delegate
* PUBLISH Publish Odd & Gunn test; gui shows (all) ProjectFiles, not PublishEvents
* 3.0 Save PublishedWindow settings (splitters dont work, grids do)
* Moved PublishedWindow to apps (need better name)
"""