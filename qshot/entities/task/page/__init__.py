HIDE_STEPS = ['breakdown', 'editorial', 'shoot', 'xsheet']
NOT_WORK_STATUSES = ['omt', 'hld', 'fin', 'cmpt', '-1', 'none', '$NULL'] # 'wtg'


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

_SHOW_BOX_DEBUG_WIDGETS = False
_SHOW_DEBUG_WIDGET = False
_SHOW_BOOKMARK_WIDGET = True
_MY_TASKS_ONLY = True