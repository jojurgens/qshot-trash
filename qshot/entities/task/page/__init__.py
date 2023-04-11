"""
Task sidebar loading
-----------------------------
This actually works fairly well, but untangling all the spaghetti can be a challenge

task_sidebar.SideBar_loadFilterBoxes()
............................................

Update contents of filterboxes after selection has been changed in one
of them.

Normally, this will update all boxes *except* the one that was
changed, so that the content of that one remains the same.

When restoring saved settings, forcedValues is passed. Should explain that.

This method is called in a few ways:

* task_sidebar._afterSideBarBuild > loadDefaults - usually when building sidebar.
  Eventually, we'll support loading bookmarks as well
* show_my_tasks - checkbox callback
* boxes - through ``signal_boxfilters2_changed`` signal
* loadBookmark - when sidebar is built and when applying a bookbark/preset

We then call ``loadTaskBox()`` on each box. This method creates a BoxLoader
instance, which fetches data in a QThread and cleans it. When done,
BoxLoader emits ``gotData``. This is picked up by ``Box.loadCallback``, which
populates the box with the fetched data


``TaskFilterBox.loadTaskBox()``
.................................

Usually called by ``SideBar._loadFilterBoxes``.

Creates a BoxLoader instance, which then fetches data in a QThread and
cleans it. When done, BoxLoader emits `gotData`. This is picked up by
Box.loadCallback, which populates the box with the fetched data.

Can also be called by SideBar.reloadBox, but that's for debug
use only at this point


``TaskFilterBox.loadCallback()``
.................................

Called when ``task_sidebar_thread_load.QueryThread`` emits ``gotResult``.
The data is usually formatted similar to this: ::

   [{'count': 1182, 'code': 'rdy', 'name': 'Ready',
    'weight': 3, 'entity_type': 'Status',   'id': 'rdy', 'icon': Icon('---icon_rdy.png')},
    {'count': 518, 'code': 'ip', 'name': 'In Progress',
     'weight': 8, 'entity_type': 'Status',  'id': 'ip', 'icon': Icon('---sg_ip.png')},
	...

Stores currents selection, then calls ``_loadGrid()``
"""

HIDE_STEPS = ['breakdown', 'editorial', 'shoot', 'xsheet']
NOT_WORK_STATUSES = ['wtg', 'omt', 'hld', 'apr', 'fin', 'cmpt', '-1', 'none', '$NULL'] # 'wtg'

class BOXNAMES:
	projects = 'project'
	status = 'status'
	dates = 'date'
	asset_only = 'asset_only'
	shot_only = 'shot_only'
	dates = 'dates'
	default_projects = 'default_projects'
	user_tasks_only = 'user_tasks_only'
	other_only = 'other_only'

	steps_shot  = 'steps_shot'
	steps_asset = 'steps_asset'

	text_search = 'text_search'
	users = 'users'
	work_only = 'status_work_only'