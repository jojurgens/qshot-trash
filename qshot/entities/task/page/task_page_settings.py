import qshot
from qshot import constants as c

SIDEBAR_DEFAULTS = {
	c.t_showType_asset: False,  # loadDefaults
	c.t_dates: {},              # loadDefaults
	c.t_default_projects: False, # loadDefaults
	c.t_showType_other: False,   # loadDefaults
	c.t_project: [],             # loadDefaults
	c.t_showType_shot: False,    # loadDefaults
	c.t_status: [],              # loadDefaults
	c.t_workStatusesOnly: True,  # loadDefaults
	#c.t_work_only:      True,   # loadDefaults
	c.t_steps_asset: [],         # loadDefaults
	c.t_steps_shot: [],          # loadDefaults
	c.sidebar_textSearch: '',    # loadDefaults
	c.t_user_tasks_only: True,   # loadDefaults
	c.t_users: []
}



TASK_SUMMARY_DISPLAY = {
	'simplified_summary': False,
	'final_overdue_red': False,
	'show_bid_and_worked_in_tooltip': False,
    'always_show_days': True,
	'combine_bid_adjust': True,
	'paint_empty': 1,
    'show_id_on_empty_tasks': qshot.DEBUGMODE,
}