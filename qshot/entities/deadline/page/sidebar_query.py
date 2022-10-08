import datetime as dt
import pprint

import qshot.constants as c
from qshot.lib.qdead.qshot_util.status import dead_statusnumbers


def build_filters(self, caller='', resolveShots=None):
	#standardFilters = self.get_standard_filters(caller)
	#if standardFilters.pop('custom_search_filter', None):
	#	qshot.RAISE_HELL('get_standard_filters')
	#	return filters
	#standardFilters.pop('seqlist-hack-2018', None)
	#standardFilters.pop('sequences', None)
	#if standardFilters:
	#	qshot.RAISE_HELL('get_standard_filters')
	# --------------------------------------------------------------------------
	filters = {}
	sequences = self.boxes['seqlist'].content.selectedEntities()
	if len(sequences)==1:
		filters['Props.Ex1'] = sequences[0]['code']
	elif sequences:
		filters['Props.Ex1'] = {'$in': [q['code'] for q in sequences]}


	deadline_filters = self.boxes[c.sb_deadline_stuff].getBoxFilters()

	if deadline_filters:
		from qshot.entities.deadline.page import sidebar_query
		reload(sidebar_query)

		status_filters = sidebar_query.build_status_filters(deadline_filters)
		filters.update(status_filters)

		if deadline_filters['enable_date_search']:
			date_filters = sidebar_query.build_date_filters(deadline_filters)
			filters.update(date_filters)

	pprint.pprint(filters)
	return filters
	if 1:
		if resolveShots:
			seq_ids = ','.join(map(str, [x['id'] for x in sequences]))
			# Oh my God, one of those HACKS! Makes me feel nervous, but also
			# somewhat excited. Will the hack work? Will no one realise that it
			# does its job beautifully, and spending hours on a refactor doesn't
			# actually make any difference? Our children will know
			#
			# Seriously though - renderjobs contain shot id - not seq id  -
			# so when filtering by seq, we need to figure out the seq ids,
			# which isn't supported by that pice of shit qshot api
			shots = api.execute_query('SELECT id FROM Shot WHERE sequence_id IN (%s)' % seq_ids)
			shot_ids = [x['id'] for x in shots]
		else:
			# What the hell is this. We only resolve seq ids when called from
			# LoadManager, but this method is called by others as well. Not sure
			shot_ids = [0]
		filters.append(['shot_id', 'is', shot_ids])

	qbfilters = self.boxes['qube'].getBoxFilters()
	if qbfilters:
		filters.extend(qbfilters['conditions'])

	rbox = self.boxes['rendertype']
	selectedTypes = [x.DADADATA for x in rbox.listWidget.selectedItems()]
	selectedTypeCodes = [x['code'] for x in selectedTypes]

	if selectedTypeCodes==['* All Renders']:
		types = [r['code'] for r in self.renderTypes if r['code'].startswith('render')]
		filters.append(['rendertype', 'is', types])
	elif selectedTypeCodes==['* All Full Renders']:
		types = [r['code'] for r in self.renderTypes
		         if r['code'].startswith('render')
		         and r['code'] not in ('render_preview', 'render_still',
		                               'render_test', 'render_main')]
		filters.append(['rendertype', 'is', types])
	elif selectedTypeCodes:
		filters.append(['rendertype','is',selectedTypeCodes])

	if filters:
		if 'qshot' not in selectedTypeCodes:
			filters.append(['rendertype', 'is_not', 'qshot'])
		pid = self.config_page['project']['id']
		if ['project_id', 'is', pid] not in filters:
			filters.append(['project_id', 'is', pid])

		return {
		    'operator': 'all',
		    'conditions':  filters}
	else:
		return {}



def build_status_filters(values):
	filters = {}
	statuses = []
	if values['status_pending']:
		statuses.append(dead_statusnumbers.pending) # 6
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

def build_date_filters(values):
	filters = {}
	date = values['date']
	date = dt.datetime(date.year, date.month, date.day)
	date2 = dt.datetime(date.year, date.month, date.day, 23, 59, 59)
	column = {
		'Submitted': 'Date',
		'Started': 'DateStart',
		'Completed': 'DateComp',
	}[values['date_filter_column']]
##	start_date =
##	operator = {
##		'before';
##	}
##	operator = {'Before': '',
##				'On': 'is',
##				'Since':'larger_or_equal'}[values['date_when']]
	#if values['date_filter_column']=='All':
	#	filters.append({OP: 'any',
	#					COND:[['timesubmit',   operator, date],
	#						  ['timestart',    operator, date],
	#						  ['timecomplete', operator, date]]})
	#else:
	if values['date_when']=='Before':
		filters[column] = {'$lt': date}
	elif values['date_when']=='On':
		filters[column] = {'$gte': date, '$lte': date2}
	elif values['date_when']=='Since':
		filters[column] = {'$gte': date}

	#column = {'Submitted': 'timesubmit',
	#		  'Started': 'timestart',
	#		  'Completed': 'timecomplete'}
	#column = column[values['date_filter_column']]
	#filters.append([column, operator, values['date']])
	return filters


##	if values['status_complete']:

##	#if values['status_pending']:
##	#	statuses.append('pending')
##	#if values['status_running']:
##	#	chunk_count = {'RenderingChunks': {'$gt': 0}}
##	if values['status_pending'] and values['status_running']:
##		statuses.append(dead_statusnumbers.active)
##	elif values['status_pending']:
##		chunk_count = {'Stat': dead_statusnumbers.active,
##		               'RenderingChunks': 0}
##	elif values['status_running']:
##		chunk_count = {'RenderingChunks': {'$gt': 0}}
####		if chunk_count:
####			chunk_count = {'$or': [{'RenderingChunks': {'$gt': 0}},
####
####			                       ]}
######		statuses.append('running')
######	if values['status_complete']:
######		statuses.append('complete')
##
##	if len(statuses)==1:
##		status_filter = {'Stat': statuses[0]}
##	elif statuses:
##		status_filter = {'Stat': {'$in': statuses}}
##	else:
##		status_filter = {}
##
##	if status_filter and chunk_count:
##		return {'$or': [status_filter, chunk_count]}
##	else:
##		return status_filter or chunk_count