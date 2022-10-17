import datetime as dt
import pprint

import qshot
import qshot.constants as c
from qshot import api
from qshot.lib.qdead.qshot_util.status import dead_statusnumbers
from qshot.lib.qdead.api import query as qdead_qeury
from qshot.lib.qdead.qshot_util import status as qdead_status


_OUTFILE = True
def get_jobs(filters):
	columns = [
		'_id', 'Props.Batch', 'Props.Name',
		'DateComp', 'DateStart', 'Date', 'Stat',
		'QueuedChunks', 'RenderingChunks', 'SuspendedChunks', 'FailedChunks', 'CompletedChunks',
		'Plug', 'OutDir', 'Props.User',
		'Props.Ex0', 'Props.Ex1', 'Props.Ex2', 'Props.Ex3', 'Props.Ex4',
		'Props.Ex5', 'Props.Ex6', 'Props.Ex7', 'Props.Ex8']
	if _OUTFILE:
		columns.append('OutFile')

	jobs = qdead_qeury.find_jobs(filters, columns,
	                             limit=filters.pop('limit', 0))

	result = []
	for i, j in enumerate(jobs):
		data = {k.replace('Props.', ''): j[k] for k in columns}
		data.update({
			'id': i,
			'status': qdead_status.job_status(j),
			'entity_type': qshot.constants.DEADLINE_ENTITY_TYPE,
			'code':    data.pop('Name'),
			'projectname': data.pop('Ex0'),
			'seqname': data.pop('Ex1'),
			'shotname': data.pop('Ex2'),
			'versionname': data.pop('Ex3'),
			'step': data.pop('Ex4').lower(),
			'layer': data.pop('Ex5'),
			'shot_id': int(data.pop('Ex6') or 0),
			'version_id': int(data.pop('Ex7') or 0),
			'task_id': int(data.pop('Ex8') or 0),
		})
		data['OutDir'] = ','.join(j.OutDir)
		if _OUTFILE:
			data['OutFile'] = ','.join(j.OutFile)

		for dt in ('Date', 'DateComp', 'DateStart'):
			if data[dt] and data[dt].year==1:
				data[dt] = None

		result.append(data)

	fetch_tasks(result)

	return result

def fetch_tasks(jobs):
	task_ids = list(set([x['task_id'] for x in jobs if x['task_id']]))
	if task_ids:
		querystr = ('SELECT id, project_id, status, usernames, comment, status FROM Task WHERE id in (%s)'
		            % ','.join(map(str, task_ids)))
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



def build_filters(projectname, text='',
                  sequences = None,
                  enable_date_search = False,
                  rendertype = '',
                  user = '', group = '', layer = '',
                  hide_qshotjobs = False,
                  limit = 0,
                  **kwargs):
	filters = {'Props.Ex0': projectname}

	#deadline_filters = self.boxes[c.sb_deadline_stuff].getBoxFilters()

##	text = standardFilters.get('text_search')
	#if text:
	#	filters['$or'] = [
	#		{'_id': {'$regex': text}},
	#		{'Props.Name': {'$regex': text}},
	#		{'Props.Batch': {'$regex': text}}]
	#return {'$or':[ {'Props.Name': {'$regex': 'q001'}},
	#				{'Props.Batch': {'$regex': 'q002'}}]}
    #
	if text:
		filters['Props.Name'] = {'$regex': text, '$options': 'i'}
		# Why the puck does this return ALL:
		##filters['$or'] = [
		##    {'_id': {'$regex': text, '$options': 'i'}},
		##    {'Props.Name': {'$regex': text, '$options': 'i'}},
		##    {'Props.Batch': {'$regex': text, '$options': 'i'}}}

		#import json
		#print(json.dumps(filters))
	if hide_qshotjobs:
		filters['Plug'] = {'$ne': 'Qshot'}

	if len(sequences)==1:
		filters['Props.Ex1'] = sequences[0]
	elif sequences:
		filters['Props.Ex1'] = {'$in': sequences}

	from qshot.entities.deadjob import deadjob_queries as queries
	reload(queries)

	status_filters = queries.build_status_filters(**kwargs)
	filters.update(status_filters)

	if enable_date_search:
		date_filters = queries.build_date_filters(**kwargs)
		filters.update(date_filters)

	if rendertype:
		filters.update(
			build_rendertype_filters(rendertype))

	filters.update(
		build_deadline_filter('Props.User', user))
	filters.update(
		build_deadline_filter('Props.Grp', group))
	filters.update(
		build_deadline_filter('Props.Ex5', layer))

	#if deadline_filters['enable_limit']:
	#	filters['limit'] = limit
	pprint.pprint(filters)
	return filters

def build_status_filters(**values):
	filters = {}
	statuses = []
	if values['status_pending']:
		statuses.append(dead_statusnumbers.pending) # 6
	if values['status_suspended']:
		statuses.append(dead_statusnumbers.suspended) # 2
	if values['status_failed']:
		statuses.append(dead_statusnumbers.failed) # 4
	if values['status_complete']:
		statuses.append(dead_statusnumbers.complete) # 3
	if values['status_running'] or values['status_queued']:
		statuses.append(dead_statusnumbers.active) # 3

	if len(statuses)==1:
		filters['Stat'] = statuses[0]
	elif statuses:
		filters['Stat'] = {'$in': statuses}

	if values['status_running'] and not values['status_queued']:
		filters['RenderingChunks'] = {'$gt': 0}
	if values['status_queued'] and not values['status_running']:
		filters['RenderingChunks'] = 0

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