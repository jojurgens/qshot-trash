from __future__ import division, print_function as _print_function

from qshot import api
import qshot.sql.model as m
import qload
if qload.API3:
	from qshot35 import api as api3

import logging
LOG = logging.getLogger('qload.core.requests')

def do_query(entity_type, *args, **kwargs):
	LOG.debug('find %s' % entity_type)
	if qload.API3:
		result3 = api3._fnd(entity_type, *args, **kwargs)
		if qload.API_ASSERT:
			result2 = api._fnd(entity_type, secret='qload_test', *args, **kwargs)
			assert sorted([x['id'] for x in result2]) == sorted([x['id'] for x in result3])
		return result3
	else:
		return api._fnd(entity_type, secret='qload_test', *args, **kwargs)

def find_stuff(entity_type, *args, **kwargs):
	return do_query(entity_type, *args, **kwargs)

context__extract_from_path__find_tasks = find_stuff


def find_one(*args, **kwargs):
	return do_query(query_name='qload.requests.find_one', *args, **kwargs)[0]

context__extract_from_path__find_one_asset = find_one


def fetch_assets_tasks(project, query_name='requests.fetch_assets_tasks'):
	return do_query('Asset', project=project,
					query_name='fetch_assets_tasks')


def load_seqlist_shots(projectname):
	return do_query('Shot', [['status','is_not','omt'],
							 ['projectname', 'is', projectname]],
	                query_name='load_seqlist_shots')


def publishevents_by_path(path_full):
	LOG.debug('publishevents_by_path: %s' % path_full)
	result2 = m.PublishEvent.find(m.PublishEvent.path_full.like('%s%%' % path_full))
	result3 = api3._fnd('PublishEvent', [['path_full', 'contains', '%s%%' % path_full]])
	assert sorted([x['id'] for x in result2]) == sorted([x['id'] for x in result3])
	return result3

def load_sequence_assets(projectname, seqname):
	LOG.debug('load_sequence_assets: %s/%s' % (projectname, seqname))
	# NOT IN USE, DAMNIT # NOT IN USE, DAMNIT # NOT IN USE, DAMNIT
	result2 = Shot.find(m.Shot.projectname==projectname,
						m.Shot.seqname==seqname,
						joined_load=['assets'])
	result3 = api3._fnd('Shot', projectname=projectname, seqname=seqname)
	result3.assets
	assert sorted(s.id for s in result2) == sorted(s['id'] for s in result3)
	basjen = dict((s.id, s) for s in result2)
	dritten = dict((s['id'], s) for s in result3)
	for id, shot in basjen:
		assert sorted(ass.id for ass in shot.assets) == sorted(ass.id for ass in dritten[s.id].assets)
	return result3

def find_one_projectfile_w_publishevents(id):
	LOG.debug('find_one_projectfile_w_publishevents: %s' % id)
	result2 = m.ProjectFile.find_one(m.ProjectFile.id==id)
	events2 = result2.publish_events[-1]

	result3 = api3._fnd('', id=id)
	events3 = result3.publish_events[-1]
	assert result2.id==result3.id
	assert events2.id==events3.id
	return result3


def snapshot_resolve_entities(entity_type, *args, **kwargs):
	LOG.debug('snapshot_resolve_entities: %s' % entity_type)
	if qload.API3:
		result3 = api3.resolve(entity_type, *args, **kwargs)
		if qload.API_ASSERT:
			result2 = api.resolve(entity_type, *args, **kwargs)
			assert result2['id'] == result3['id']
		return result3
	else:
		return api.resolve(entity_type, *args, **kwargs)
