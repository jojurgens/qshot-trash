from qshot import _QPROJECT as ENABLE
from qshot import icons2 as qicons

SIMPLE_PAGES = [
	'Department',
	'Role',
	'Position',
	'Client',
	'Software',
	'Service',
	'ProjectService',
	'UserService',
	'ProjectCost',
	'SoftwareAssignment',
	# unused tidsbaken table/page 'TidsBanken'
]

ENTITY_TYPES = [
	'Project',
	'User',
	'ProjectsMain',
	'Computer',
	'TaskGroup',
	'TaskGroupDefault',
	'TaskWork',
	'TaskWorkPivot'
] + SIMPLE_PAGES


AUTO_SWITCH_PROJECT = [
	'Position',
	'Software',
	'ProjectService',
	'Project',
	'ProjectsMain',
	'TaskGroup',
	'TaskWork;'
]

SIMPLE_PAGES_CONFIG = [
	{'entity_type': 'Department',     'name': 'Teams (qa_departments)',         'icon': qicons._stupidIcon()},
	{'entity_type': 'Role',           'name': 'Roles (qa_positionsstudio)',     'icon': qicons._stupidIcon()},
	{'entity_type': 'Position',       'name': 'Positions',                      'icon': qicons._stupidIcon()},
	None,
	{'entity_type': 'Computer',       'name': 'Computers (qa_workstations)',    'icon': qicons._stupidIcon()},
	{'entity_type': 'Software',       'name': 'Software (qa_software_pricing)', 'icon': qicons._stupidIcon()},
	{'entity_type': 'SoftwareAssignment','name': 'Software Users (qa_wtf)',     'icon': qicons._stupidIcon()},
	None,
	{'entity_type': 'Service',        'name': 'Services (qa_services)',         'icon': qicons._stupidIcon()},
	{'entity_type': 'UserService',    'name': 'User Services (qa_employees_join_services)',  'icon': qicons._stupidIcon()},
	{'entity_type': 'ProjectService', 'name': 'Project Services (qa_projects_join_services)', 'icon': qicons._stupidIcon()},
	{'entity_type': 'ProjectCost',    'name': 'Project Costs (qa_projectcost)', 'icon': qicons._stupidIcon()},
	None,
	{'entity_type': 'Client',         'name': 'Clients (qa_clients)',            'icon': qicons._stupidIcon()}
]