HIDE_STEPS = ['breakdown', 'editorial', 'shoot', 'xsheet']
NOT_WORK_STATUSES = ['omt', 'hld', 'fin', 'cmpt', '-1', 'none', '$NULL'] # 'wtg'


class BOXNAMES:
	projects = 't_project'
	status = 't_status'
	dates = 't_date'
	asset_only = 't_asset_only'
	shot_only = 't_shot_only'
	dates = 't_dates'
	default_projects = 't_default_projects'
	user_tasks_only = 't_user_tasks_only'
	other_only = 't_other_only'

	steps_shot  = 'steps_shot'
	steps_asset = 'steps_asset'

	text_search = 't_text_search'
	users = 't_users'
	work_only = 't_status_work_only'