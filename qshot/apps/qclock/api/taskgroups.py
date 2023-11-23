import time
import datetime as dt
import qshot
import qshot.api, qshot.api.project
from qshot.qsix import map2
from qshot import loggers
from qshot import icons2 as qicons
from . import queries

try:
	from .. import config as qclock_config
	from ..datatypes import (
	    ActivityPanelProject,
	    ActivityPanelTask,
	    ActivityPanelTaskGroup,
	    TaskGroupDefaultCategory,
	    TaskGroupDefault,
	)
except:
	from qshot.apps.qclock.datatypes import (
	    ActivityPanelProject,
	    ActivityPanelTask,
	    ActivityPanelTaskGroup,
	    TaskGroupDefaultCategory,
	    TaskGroupDefault,
	)

try:
	from qshot.qt import qtawesome
except:
	qtawesome = None

LOG = loggers.getLogger(__name__)

def get_projects(state='active'):
	"""Get list of projects for display in Activity window"""

	filters = [["year", "larger_or_equal", dt.datetime.now().year - 1]]
	# if state=='active':
	#    filters.append(["status", "is", "active"])

	if qshot.REST_NO_SQLA:
		qs_projects = qshot._api_request(
			'qclock/qshot/projects', {
				'entity_type': 'Project',
				'add_custom_columns': True,
				'columns': ["id", "code", "name", "year",
							"project_type", "status", "qshot"],
				'filters': filters
			})
		print('REST: Found %i projects' % len(qs_projects))
	else:
		qs_projects = qshot.api._fnd('Project',
									 filters,
									 add_custom_columns=True,
									 map_entity=False,
									 order_by = 'project_type')

	projects = []
	for prj in qs_projects:
		prj.pop('__custom_columns', None)
		# We're meant to only show projevcts with taskgroups, but this causes problems a few times too many
		if not prj.get('count_taskgroups', 1):  # missing on mac, deal with later
			continue
		prj['_is_qshot'] = prj['qshot']

		if qshot.database_config().sqlite:
			prj['_is_qshot'] = True
		else:
			prj['_is_qshot'] = prj['project_type'].lower() not in ('qore', 'qvisten')

		prj['_is_active'] = prj['status'] == 'Active'
		prj['icon'] = _get_project_icon(prj)
		projects.append(prj)
	return map2(ActivityPanelProject, projects)


from qshot.sql.helpers import execute_query


def get_taskgroup_categories():
	# type: () -> list[TaskGroupDefaultCategory]
	tm = time.time()
	querystr = (
	    'SELECT id, category_number, category_label, version'
	    ' FROM TaskGroupDefault'
		' WHERE version > 0'
	    ' GROUP BY category_number'
	    ' ORDER BY category_number /*@03hdo*/'
	)
	ballz = execute_query(querystr)
	return map2(TaskGroupDefaultCategory, ballz)


def get_taskgroupdefaults(number):
	querystr = (
		'SELECT * FROM TaskGroupDefault'
		' WHERE category_number=%i AND version > 0'
		' ORDER BY number  /*@83hd*/' % number

	)
	ballz = execute_query(querystr)
	return map2(TaskGroupDefault, ballz)


def get_taskgroups(project, week, user):
	"""Get list of taskgroups for display in Activity window"""
	# type: (ActivityPanelProject, int, ResolvableEntity) -> dict[str, ActivityPanelTask]
	tm = time.time()
	project_code = project.get('pp_code', project.get('code'))
	project_id = project.get('pp_id', project.get('id'))

	endpoint = 'qclock/taskgroups?project_id=%i' % project_id

	if qshot.REST:
		taskgroups = qshot._api_request(endpoint)
	else:
		taskgroups = queries.get_activity_taskgroups(project_id)

	if project_id==1630:
		# Do ballzs here!
		taskgroups = _stupid_ammefri_hack(user, taskgroups)

	for tg in taskgroups:
		tg['icon'] = _get_activity_type_icon(tg)

	taskgroups_dict = {}
	for tg in taskgroups:
		tg = ActivityPanelTaskGroup(tg)
		taskgroups_dict[tg._sortkey] = tg

	taskgroups_sorted = [
		taskgroups_dict[key] for key in sorted(taskgroups_dict)]

	LOG.debug(
	    'Found {count} taskgroups for project {project_code}/{project_id}  in {tmm:.2f} sec'
		.format(count=len(taskgroups), tmm=time.time()-tm, **locals().copy())
	)

	return taskgroups_sorted

def _stupid_ammefri_hack(user, taskgroups):
	LOG.debug(u'Doing silly ferie/fravær hack')
	[(1676, u'8 Godkjent permisjon m/l\xf8nn'),
	 (1669, u'1 Egen sykdom (egenmelding) (hele dager)'),
	 (1674, u'6 Godkjent avspasering (hele dager)'),
	 (1679, u'11 Off Work (freelancer)'),
	 (1672, u'4 Ferie (Permanent employees only)'),
	 (1677, u'9 Ammefri'),
	 (1670, u'2 Egen sykdom (sykemelding)'),
	 (1675, u'7 Godkjent permisjon (uten l\xf8nn)'),
	 (1673, u'5 Ferie (Freelancers)'),
	 (1678, u'10 Ikke godkjent frav\xe6r (trekk i l\xf8nn)'),
	 (1671, u'3 Sykt barn')]

	freelancers = [
		##(1676, u'8 Godkjent permisjon m/l\xf8nn'),
		##(1669, u'1 Egen sykdom (egenmelding) (hele dager)'),
		##(1674, u'6 Godkjent avspasering (hele dager)'),
		(1679, u'11 Off Work (freelancer)'),
		#(1672, u'4 Ferie (Permanent employees only)'),
		##(1677, u'9 Ammefri'),
		##(1670, u'2 Egen sykdom (sykemelding)'),
		##(1675, u'7 Godkjent permisjon (uten l\xf8nn)'),
		(1673, u'5 Ferie (Freelancers)'),
		##(1678, u'10 Ikke godkjent frav\xe6r (trekk i l\xf8nn)'),
		##(1671, u'3 Sykt barn')
	]
	employees =  [
		(1676, u'8 Godkjent permisjon m/l\xf8nn'),
		(1669, u'1 Egen sykdom (egenmelding) (hele dager)'),
		(1674, u'6 Godkjent avspasering (hele dager)'),
		##(1679, u'11 Off Work (freelancer)'),
		##(1672, u'4 Ferie (Permanent employees only)'),
		(1677, u'9 Ammefri'),
		(1670, u'2 Egen sykdom (sykemelding)'),
		(1675, u'7 Godkjent permisjon (uten l\xf8nn)'),
		(1673, u'5 Ferie (Freelancers)'),
		(1678, u'10 Ikke godkjent frav\xe6r (trekk i l\xf8nn)'),
		(1671, u'3 Sykt barn')
	]

	if user['payment_type'].lower()=='invoice':
		ids = [x[0] for x in freelancers]
	else:
		ids = [x[0] for x in employees]

	#taskgroups = [tg for tg in taskgroups if tg['id'] in ids]
	for tg in taskgroups:
		if tg['id'] not in ids:
			tg['ended'] = True

	return taskgroups

def get_taskgroups_with_filters(filters):
	"""
	Get list of taskgroups for display in Qshot gui. This is a duplicate of
	``get_taskgroups()`` with added ability to use qshot.api filters.
	"""
	# LOG.debug('Fetch taskgroups for project {pp_code} ({pp_id})'
	#           .format(**project)) # type: ignore

	endpoint = 'qclock/get_taskgroups_with_filters'  # % project['id']
	##print(qclock_config.URL+'/'+endpoint)
	if qshot.REST:
		taskgroups = qshot._api_request(endpoint)
	else:
		taskgroups = queries.get_taskgroups_with_filters(filters)

	for tg in taskgroups:
		tg['icon'] = _get_activity_type_icon(tg)
	return taskgroups


def get_tasks(
    project,  # type: ActivityPanelProject | None
    taskgroup,  # type: ActivityPanelTaskGroup | None
):
	"""Get list of tasks for display in Activity window"""
	tm = time.time()
	args = {
	    'project_id': project.pp_id,
	    'link_type':  taskgroup.tgrp_qshot_type,
	    'step':       taskgroup.tgrp_step,
	    'asset_type': taskgroup.tgrp_asset_type
	}
	endpoint = (
	    'qclock/tasks'
	    '?project_id={project_id}'
	    '&link_type={link_type}'
	    '&step={step}'
	    '&asset_type={asset_type}'
	    ).format(**args)
	##print(qclock_config.URL+'/'+endpoint)

	if qshot.REST:
		tasks = qshot._api_request(endpoint)
		data = map2(ActivityPanelTask, tasks)
	else:
		tasks = queries.get_activity_tasks(**args)
		data = map2(ActivityPanelTask, tasks)

	LOG.debug('taskquery: %i tasks in %s sec' % (len(tasks), time.time() - tm))
	return data # type: list[ActivityPanelTask]


def get_recent_tasks(user_id):
	# LOG.debug(str(user_id))
	from qshot.apps.qclock.api.old import qshot_readers
	return qshot_readers.recent_tasks(user_id,
									  query_name='App.api.get_recent_tasks')

def get_user_tasks(user_id):
	# LOG.debug(str(user_id))
	from qshot.apps.qclock.api.old import qshot_readers
	return qshot_readers.user_tasks(user_id, query_name='App.api.get_user_tasks')


@qshot.catch_errors
def _get_project_icon(project):
	if qshot.REST:
		# fix later...
		return
	if project['_is_qshot']:
		return qshot.api.project.guess_project_icon(project)
	else:
		return qshot.api.project.guess_project_icon(project['name'])

@qshot.catch_errors
def _get_activity_type_icon(ac):
	qshot_entity_type = (ac['qshot_type'] or '').lower()
	if qshot_entity_type.lower() == 'asset':
		asset_type = (ac['asset_type'] or '').lower()
		if asset_type == 'char':
			return qicons.qshot.action_pose
		elif asset_type == 'set':
			return qtawesome.icon('ph.house', color='white', opacity=0.7)
		return qicons.shotgun.Asset
	elif qshot_entity_type.lower() == 'sequence':
		return qicons.shotgun.Shot
	else:
		return qicons.shotgun.Task
