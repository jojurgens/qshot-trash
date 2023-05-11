from qshot import _QPROJECT as ENABLE
ENTITY_TYPES = (
	'Project',
	'ProjectsMain',
	'Role',
	'Position',
	'Computer',
	'Qa_activities',
	'Department',
	'TaskGroup',
	'TaskGroupDefault',
	'Service',
	'ProjectService',
	'UserService'
)
# We need to add QProject pages to both `qshot.apps.qproject.ENTITY_TYPES`
# and `qshot.gui.main_pages.PageManager.pages['standalone_pages']`