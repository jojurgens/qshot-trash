import datetime as dt
import pprint

import qshot
from qshot import api
from qshot.lib.qdead.qshot_util.status import dead_statusnumbers
from qshot.lib.qdead.api import query as qdead_qeury
from qshot.lib.qdead.qshot_util import status as qdead_status
from qshot.lib.qgraf.qgrafapi.farm.args import getStandardDeadlineJobFilters
from qshot.qsix import map2



_OUTFILE = True
def get_jobs(filters):
	columns = [
		'_id', 'Props.Batch', 'Props.Name',
		'DateComp', 'DateStart', 'Date', 'Stat',
		'QueuedChunks', 'PendingChunks', 'RenderingChunks', 'SuspendedChunks',
	    'FailedChunks', 'CompletedChunks',
		'Plug', 'OutDir', 'Props.User',
		'Props.Ex0', 'Props.Ex1', 'Props.Ex2', 'Props.Ex3', 'Props.Ex4',
		'Props.Ex5', 'Props.Ex6', 'Props.Ex7', 'Props.Ex8'
	]

	if _OUTFILE:
		columns.append('OutFile')

	jobs = qdead_qeury.find_jobs(
	    filters, columns, limit=filters.pop('limit', 0)
	)

	result = []
	# Extract Qshot metadata from the job's extra info properties, to the extent it is avilable
	# This system has failed miserably, and will be completely replaced at some point
	for i, j in enumerate(jobs):
		data = {k.replace('Props.', ''): j[k] for k in columns}
		data.update({
			'id':          i,
			'status':      qdead_status.job_status(j),
			'entity_type': qshot.constants.DEADLINE_ENTITY_TYPE,
			'code':        data.pop('Name'),
			'projectname': data.pop('Ex0'),
			'seqname':     data.pop('Ex1'),
			'shotname':    data.pop('Ex2'),
			'versionname': data.pop('Ex3'),
			'step':        data.pop('Ex4').lower(),
			'layer':       data.pop('Ex5')
		})
		for qs, dl in [('shot_id', 'Ex6'), ('version_id', 'Ex7'), ('task_id', 'Ex8')]:
			if data[dl]:
				try :
					data[qs] = int(data.pop(dl))
				except ValueError:
					data[qs] = None
			else:
				data[qs] = None

		data['OutDir'] = ','.join(j.OutDir)
		if _OUTFILE:
			data['OutFile'] = ','.join(j.OutFile)

		for dt in ('Date', 'DateComp', 'DateStart'):
			if data[dt] and data[dt].year==1:
				data[dt] = None

		result.append(data)

	inject_qshot_tasks(result)
	return result

def inject_qshot_tasks(jobs):
	task_ids = list(set([x['task_id'] for x in jobs if x['task_id']]))
	if task_ids:
		querystr = ('SELECT id, project_id, status, usernames, comment, status FROM Task WHERE id in (%s)'
		            % ','.join(map2(str, task_ids)))
		tasks = api.execute_query(querystr)
		tasks = {t['id']: t for t in tasks}
	else:
		tasks = {}


	for j in jobs:
		if j['task_id'] and j['task_id'] in tasks:
			task = tasks[j['task_id']]
			task['step'] = j['step']
			j['task_artist'] = task['usernames']
			j['task_status'] = task['status'].lower()
			j['project_id']  = task['project_id']
			j[qshot.RELX+'tasks']  = [task]
		else:
			j['task_artist'] = ''
			j['task_status'] = ''
			j[qshot.RELX+'tasks']  = []



def build_filters(
        projectname,
        text = '',
        sequences = None,
        shots = None,
        enable_date_search = False,
        rendertype = '',
        user = '',
        group = '',
        layer = '',
        hide_qshotjobs = False,
        limit = 0,
        **kwargs
    ):
	batchname_filter = getStandardDeadlineJobFilters(
	    projectsArg = projectname,
	    sequencesArg = ','.join(sequences or []),
	    shotsArg = ','.join(shots or []),
	    #usersArg = user,
	    batchTypesArg = rendertype
	)

	filters = {}
	if text and batchname_filter:
		filters['$or'] = [
			{'_id': {'$regex': text, '$options': 'i'}},
			{'Props.Name': {'$regex': text, '$options': 'i'}},
			{'Props.Batch': batchname_filter['Props.Batch']}
		]
	elif text:
		filters['$or'] = [
			{'_id': {'$regex': text, '$options': 'i'}},
			{'Props.Name': {'$regex': text, '$options': 'i'}}
			]
	elif batchname_filter:
		filters['Props.Batch'] = batchname_filter['Props.Batch']

	if hide_qshotjobs:
		filters['Plug'] = {'$ne': 'Qshot'}

	from qshot.entities.deadjob import deadjob_queries as queries

	status_filters = queries.build_status_filters(**kwargs)
	filters.update(status_filters)

	if enable_date_search:
		date_filters = queries.build_date_filters(**kwargs)
		filters.update(date_filters)

	filters.update(
		build_deadline_filter('Props.User', user))
	filters.update(
		build_deadline_filter('Props.Grp', group))
	filters.update(
		build_deadline_filter('Props.Ex5', layer))

	if kwargs['enable_limit']:
		filters['limit'] = limit
	pprint.pprint(filters)
	return filters

def build_status_filters(**values):
	filters = {}
	numbers = dead_statusnumbers
	pending, suspended, queued, running, failed, complete = (
	    values['status_pending'], values['status_suspended'],
	    values['status_queued'], values['status_running'],
	    values['status_failed'], values['status_complete'])

	count_true = len([x for x in (pending, suspended, queued,
	                          running, failed, complete) if x])
	if count_true == 6:
		return {}

	if count_true==2 and queued and running:
		# these have the same status number, which makes everything
		# here much more difficult
		filters['Stat'] = numbers.active

	elif count_true==1:
		if running:
			filters['RenderingChunks'] = {'$gt': 0}
		elif queued:
			filters['RenderingChunks'] = 0
			filters['Stat'] =  numbers.active
		elif pending:
			filters['Stat'] = numbers.pending # 6
		elif suspended:
			filters['Stat'] = numbers.suspended # 2
		elif failed:
			filters['Stat'] = numbers.failed # 4
		elif complete:
			filters['Stat'] = numbers.complete # 3
		else:
			qshot.RAISE_HELL('status what')

	elif count_true:
		status_numbers = []
		if pending:
			status_numbers.append(numbers.pending) # 6
		if suspended:
			status_numbers.append(numbers.suspended) # 2
		if failed:
			status_numbers.append(numbers.failed) # 4
		if complete:
			status_numbers.append(numbers.complete) # 3

		if running and queued:
			#statuses.append({'Stat': numbers.active})
			status_numbers.append(numbers.active)
		elif running or queued:
			#status_numbers.append(numbers.active)
			if running:

				#filters['$or'] = [
				#    {'$and': [
				#        {'RenderingChunks': {'$gt': 0}},
				#        {'S'}
				#    {'Stat': {'$in': status_numbers}}]

				filters['$or'] = [{'RenderingChunks': {'$gt': 0}}]
				if len(status_numbers)>1:
				    filters['$or'].append({'Stat': {'$in': status_numbers}})
				elif status_numbers:
				    filters['$or'].append({'Stat': status_numbers[0]})
			else:
				status_numbers.append(numbers.active)
				filters['Stat'] = {'$in': status_numbers}
				filters['RenderingChunks'] = 0
		else:
			filters['Stat'] = {'$in': status_numbers}

	return filters

def build_date_filters(**values):
	filters = {}
	date = values['date']
	date = dt.datetime(date.year, date.month, date.day)
	date2 = dt.datetime(date.year, date.month, date.day, 23, 59, 59)
	column = {
		'Submitted': 'Date',
		'Started': 'DateStart',
		'Completed': 'DateComp',
	}[values['date_filter_column']]

	if values['date_when']=='Before':
		filters[column] = {'$lt': date}
	elif values['date_when']=='On':
		filters[column] = {'$gte': date, '$lte': date2}
	elif values['date_when']=='Since':
		filters[column] = {'$gte': date}
	return filters

import re
def build_rendertype_filters(rendertype):
	rendertype = rendertype.lower()
	if rendertype=='render':
		return {'Props.Batch': {'$regex': 'Arnold render'}}
	if rendertype=='preview render':
		return {'Props.Batch': {'$regex': 'Arnold preview'}}
	if rendertype=='cache':
		return {'Props.Batch': {'$regex': 'AnimPublish'}}
	if rendertype=='nuke':
		return {'Props.Batch': {'$regex': 'Nuke'}}
	if rendertype=='houdini':
		return {'Props.Batch': {'$regex': 'husk'}}
	return {}

def build_deadline_filter(column, value):
	if value:
		return {column: value}
	else:
		return {}
