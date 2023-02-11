# -*- coding: utf-8-*-
from __future__ import print_function
from qshot.qsix import range2


import time
import datetime as dt
import pprint
import qshot
from qshot import api, loggers
from qshot.api import find

from qshot.apps.fmsync import filemaker as fm
from qshot.apps.qclock import config
LOG = loggers.getLogger(__name__)



def get_activities(project_id=None, qshot_activities=None, entity_type='',
				   asset_type='', ended=False, sort_steps=False):
	"""
	**qshot_activities**:
	Only get activities where qs_entity_type is set,
	meaning it macthes a Qshot entity type.

	**ended**:
	Include activities that have been finished in Qore

	**asset_type**:
	Get activities for given asset type (char, prop, set), but ALSO any
	asset activities that DO NOT have asset_type specified. Usually, QClock
	will try to find an activity with matching asset type to write to, and
	fall back to prop for unknown asset types (vehicle, setdress, etc).
	However, we may have a single activity with no asset type specified for
	some steps - for example design
	"""
	# QCLcok Recent Tasks needs this
	#qshot.RAISE_HELL('old qclock poop')
	LOG.debug('')
	from qshot.config.tasks import get_steps_all
	from qshot import api
	qs_steps = get_steps_all()

	# Pretty sure TechFix isn't meant to correspond to any Qshot task steps
	# Just ignore quietly for now and deal with it later
	clauses = ["qs_step IS NOT NULL AND qs_step NOT IN  ('','techfix')"]

	if project_id:
		clauses.append('project_id=%i' % project_id)
	if entity_type:
		clauses.append("qs_entity_type='%s'" % entity_type)

	if qshot_activities is True:
		clauses.append("qs_entity_type IS NOT NULL AND qs_entity_type NOT IN ('', '-none')")
	elif entity_type:
		entity_type_clause = "qs_entity_type='%s'" % entity_type
		if entity_type_clause not in clauses:
			clauses.append(entity_type_clause)
	elif qshot_activities is False:
		clauses.append("(qs_entity_type IS NULL OR qs_entity_type IN ('', '-none'))")

	if asset_type:
		# Get activities for given asset type (char, prop, set), but ALSO any
		# asset activities that DO NOT have asset_type specified.
		if asset_type.lower() not in ('char', 'prop', 'set'):
			asset_type = 'prop'
		clauses.append("(qs_asset_type='%s'"
		               " OR qs_asset_type=''"
		               " OR qs_asset_type IS NULL)" % asset_type)

	if ended=='ENDED ONLY (SECRET HACK CAUSE IM LAZY)':
		clauses.append("ended_task=1")
	elif not ended:
		clauses.append("ended_task=0")

	query = 'SELECT * FROM Qa_activities WHERE \n  ' + '\n  AND '.join(clauses)
	#print('# get_activities query:\n%s\n' % query)

	activities = fm.execute_fm_query(query, query_name='get_activities')

	for ac in activities:
		if ac['qs_step'] in (None, '', '-none'):
			qshot.RAISE_HELL('Activity has no step')
		elif ac['qs_step'] not in qs_steps:
			ac['step_obj'] = qs_steps.get('UNKNOWN STEP')
		else:
			step = ac['qs_step']
			if step=='ligh':
				step = 'light' # waiting for Arntzen
			ac['step_obj'] = qs_steps.get(step)

	if sort_steps:
		activities = sorted(activities, key=lambda ac: [ac['qs_entity_type'],
														ac['project_id'],
														ac['step_obj'].weight])
	return activities

def get_ended_activities(qshot_activities=True):
	LOG.debug('')
	qshot.RAISE_HELL('old qclock poop')
	activities = get_activities(qshot_activities=qshot_activities,
	                            ended='ENDED ONLY (SECRET HACK CAUSE IM LAZY)')
	return activities

if __name__=='__main__':
	qshot._PY3_SQA_ERRORS
	conditions = {
		'conditions': [
				 ['sheet_employee_id', 'is', 375],
				 ['sheet_year', 'is', 2022],
				 ['sheet_month', 'is', 8],
				 {'conditions': [['sheet_day_20', 'is_not', (None, 0)],
								 ['sheet_day_20_text', 'is_not', (None, '')]],
				  'operator': 'any'}
				 ],
			 'operator': 'all'
			 }
	#conditions = {
	#	'conditions': [
	#			 {'conditions': [['sheet_day_20', 'is_not', (None, 0)],
	#							 ['sheet_day_20_text', 'is_not', (None, '')]],
	#			  'operator': 'any'}
	#			 ],
	#		 'operator': 'all'
	#		 }
	query = api.QuerySet('Qa_hours',
						 secret_argument='fm_hours',
						 conditions=conditions)
	print(query.format_query())