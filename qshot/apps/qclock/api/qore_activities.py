# -*- coding: utf-8 -*-

"""
Fetches data from both Qore and Qshot and combines the results into
one format that is used for display in QClock's WeekView. This code is
kind of ugly, and will remain so, since we're deprecating Qore and
spending more time on it than absolutely necessary is just wasted effort

Note that this is primarily for gui display, so the results returnbe from
here is formatted so that it plays nicely with Qshot/QGrid
"""
from __future__ import absolute_import
import datetime as dt

import qshot
from qshot import loggers
import qshot.lib.helpers as h
from qshot import api
from . import filemaker

_PRINT = False
LOG = loggers.getLogger(__name__)


FM_ACTIVITIES_QUERY = """
SELECT ac.*,
       pr.code     AS `fm_project.code`,
       pr.name     AS `fm_project.name`,
       pr.campaign AS `fm_project.campaign`,
       pr.status   AS `fm_project.status`,
       pr.type     AS `fm_project.type`,
       pr.state    AS `fm_project.state`
FROM `qa_activities` AS ac
    LEFT JOIN `qa_projects` AS pr   ON  pr.id   = ac.project_id

""".strip().strip()

## studio.id             AS `studio_activity.id`,
## studio.name           AS `studio_activity.name`,
## studio.label          AS `studio_activity.label`,
## studio.number         AS `studio_activity.number`,
## studio.category_label AS `studio_activity.category_label`,
## studio.qs_entity_type AS `studio_activity.qs_entity_type`,
## studio.qs_asset_type  AS `studio_activity.qs_asset_type`,
## studio.qs_step        AS `studio_activity.qs_step`,
## LEFT JOIN `qa_activitiesstudio` AS studio ON  studio.id = ac.activitiesstudio_id

def _fucking_unicode(text):
	chars = list(text)
	text2 = []
	for x in list(text):
		try:
			x2 = x.decode('utf8', 'ignore') or '$'
		except:
			x2 = '#'
		text2.append(x2)
	return ''.join(text2)

"""
 # 1 Egen sykdom (egenmelding) (hele dager)
 # 2 Egen sykdom (sykemelding)
 # 3 Sykt barn
 # 4 Ferie (Permanent employees only)
 # 5 Ferie (Freelancers)
 # 6 Godkjent avspasering (hele dager)
 # 7 Godkjent permisjon (uten lønn)
 # 8 Godkjent permisjon m/lønn
 # 9 Ammefri
 # 11 Off Work (freelancer)
"""
def get_fm_activities(conditions=None, qshot_activities=True,
					  get_qshot_projects=False):
	# Always recycle connection
	filemaker.reconnect_fm()

	querystr = FM_ACTIVITIES_QUERY
	if conditions:
		# Use Qshot's SqlAlchemy query builder for filters, and then cobble the
		# compiled query together with the query we'll execute on Filemaker's database
		api_query = api.QuerySet('Qa_activities', conditions, secret_argument='fm_hours')
		api_querystr = api_query.format_query()
		api_clause = api_querystr.split('WHERE ')[-1].split('ORDER BY')[0].strip()

		querystr += '\n  WHERE %s' % api_clause.replace('`Qa_activities`.', 'ac.')

	if not qshot_activities:
		querystr +=  "\n    AND " if conditions else "\n   WHERE "
		querystr += ("(ac.qs_entity_type IS NULL OR ac.qs_entity_type ='')"
					 "\n    AND (ac.qs_step IS NULL OR ac.qs_step IN ('','techfix'))")

	activities = filemaker.execute_fm_query(querystr)

	if get_qshot_projects:
		qs_projects = {x['fm']: qshot._entity_hash(x)
		               for x in api._gui_find('Project', [['fm', 'is_not', None]])}

	activities2 = []
	for row in activities:
		row2 = {}
		for k, v in row.items():
			if '.' in k:
				key, subkey = k.split('.')
				row2.setdefault(key, {})
				row2[key][subkey] = v
			else:
				row2[k] = v

		if get_qshot_projects: # fixme: Cache this
			row2['qshot_project'] = qs_projects.get(row['project_id'],{})

		row2['code'] = (u'{fm_project[name]} - {label}'.format(**row2))
		activities2.append(row2)
	return sorted(activities2, key=lambda x: x['code'])

def add_activity(project, activity, user_id, year, month):
	"""Add a qa_hours row"""

	column_values = [
		('sheet_year',         year),
		('sheet_month',        month),
		('sheet_activity_id',  activity['id']),
		('sheet_employee_id',  user_id),
		('activity_name',      activity['Name']),
		('activity_label',     activity['label']),
		('project_name',       project['name']),
		('activity_type',      1),
		('billable',           1),
		('project_id',         project['id'])
		]

	columns = ['`%s`' % x[0] for x in column_values]
	values = []
	for col, val in column_values:
		if isinstance(val, basestring):
			values.append("'%s'" % val)
		elif val is None:
			values.append('NULL')
		else:
			values.append(str(val))

	LOG.debug('Insert fm hour row')

	""" for example...
	INSERT INTO qa_hours
	(`sheet_year`, `sheet_month`, `sheet_activity_id`, `sheet_employee_id`, `activity_name`, `activity_label`, `project_name`, `activity_type`, `billable`, `project_id`)
	VALUES (2022, 5, 200748, 375, 'FX', 'ASSET SIM', 'KuToppen3', 1, 1, 326)
	"""
	statement = ('INSERT INTO qa_hours\n(%s)\nVALUES (%s)'
				 % (', '.join(columns),  ', '.join(values)))
	filemaker.execute_fm_query(statement, commit=True)
