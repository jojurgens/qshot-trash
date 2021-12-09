from __future__ import print_function, division, absolute_import

import os, sys, time

if __name__=='__main__':
	# absolute imports anti-guido-pattern
	sys.path.insert(0, '../')
	import summaries as x
	bah = x.assets_shots([9885])
	sys.exit(1)

from qshot import api, constants
from qshot.sql.helpers import print_query
from qshot.sql.model import Project, Asset, Sequence, Shot

DEBUG = True

def resolve_entity_arg(arg):
	if isinstance(arg, (long, int)):
		return arg
	elif isinstance(arg, (dict, api.Entity)):
		return arg['id']
	elif isinstance(arg, (list, tuple, set, api.EntityList)):
		return [resolve_entity_arg(x) for x in arg]
	else:
		raise TypeError('arg is %s' % type(arg))

def assets_shots(asset_ids, fps=constants.FPS_DEFAULT, callback=None):
	"""
	Gathers shots that use given assets, and returns various info for gui display.
	Returned data looks something like this...
	::

	  {
	  'frames': {<asset_id>: 47886},
	  'seq1':   {<asset_id>: 7},
	  'seq2':   {<asset_id>: 8},
	  'screen_time': {<asset_id>: 47886},
	  'shot_count':  {<asset_id>: 499},
	  'shotcount':   {<asset_id>: 499},
	  'shot_info': {<asset_id>: '499 shots\n33.3 min'}},)

	"""
	asset_ids = resolve_entity_arg(asset_ids)
	from qshot.sql.model import Asset, Sequence, Shot

	if DEBUG:
		Shot.find(Shot.id==1)
	tm = time.time()

	columns = [
        Asset.id.label('id'),
        Shot.id.label('shots.id'),
        Shot.cut_duration.label('shots.cut_duration'),
        Shot.code.label('shots.code'),
        Sequence.code.label('sequence.code'),
        Sequence.title.label('sequence.title')
	]
	# just trying to figure things out here:
	# actually pointless to do with api.find() but hey
	if 0:
		find([['id', 'is', asset_ids],
			  ['shots.status', 'is_not', 'omt'],
			  ['sequence.status', 'is_not', 'omt']],
			 ftracky_filters = ['id=%s' % asset_ids,
							   'shots.status != omt',
							   'sequence.status != omt',
							   'type = %s' % [1, 2, 3]],
			 maybe_this = [
				 ['id', asset_ids],
				 ['sequence_status', '!=', 'omt']],
			 colunms = ['id',
						('shots.id', 'shot_id'),
						('shots.cut_duration', 'cut_duration'),
						('project.fps', 'fps')
						],
			 group_by = ['id', 'shots.id'])

	query = (
		Shot.query()
		    .with_entities(*columns)
		    .join(Shot.assets, Shot.sequence)
		    .filter(Asset.id.in_(asset_ids),
		            Shot.retired != 1,
		            Shot.status != 'omt',
		            Sequence.status != 'omt',
		            Sequence.retired != 1)
		    .group_by(Shot.id, Asset.id)
		    )
	if DEBUG:
		from qshot.sql.helpers import print_query
		print_query(query)

		query_result = query.all()

		print('count: %i' % len(query_result))
		print('time: %s' % (time.time()-tm))
	else:
		query_result = query.all()

	headers = [c.name for c in columns]
	data = [ dict(zip(headers, row)) for row in query_result ]

	if DEBUG:
		assets_shots = {}
		for entry in data:
			ass_id, shot_id = entry['id'], entry['shots.id']
			assets_shots.setdefault(ass_id, [])
			assert shot_id not in assets_shots[ass_id]
			assets_shots[ass_id].append(shot_id)

	assets_shots = {ass_id: [] for ass_id in asset_ids}
	if DEBUG:
		assets_shots_debug = {ass_id: [] for ass_id in asset_ids}

	for entry in data:
		ass_id = entry['id']
		if DEBUG:
			assert entry['shots.id'] not in assets_shots_debug[ass_id]
			assets_shots_debug[ass_id].append(entry['shots.id'])
		assets_shots[ass_id].append(entry)

	# The result data rom this function is formatted in a completely idiotic way.
	# This will be changed, but it depends on a few changes to grid loading,
	# so sticking to the ugly old way or now.
	"""
		{u'': {10208L: 1},
		'frames': {10208L: 183L, 10497L: 112L},
		u'q003.0': {10208L: 2},
		u'q049.0': {10497L: 1},
		u'q666.0': {10497L: 1},
		'screen_time': {10208L: 183L, 10497L: 112L},
		'shot_count': {10208L: 3, 10497L: 2},
		'shotcount': {10208L: 3, 10497L: 2},
		'shot_info': {10208L: '3 shots\n7 sec', 10497L: '2 shots\n4 sec'}}
		"""
	result = {
	  'screen_time':    {ass_id: 0 for ass_id in asset_ids},
	  'shot_count':     {ass_id: 0 for ass_id in asset_ids},
	  'shot_info': {ass_id: '' for ass_id in asset_ids},
	  'shot_names':     {ass_id: [] for ass_id in asset_ids},
	  'seq_names':      {ass_id: [] for ass_id in asset_ids},
	  'tooltip_data':   {ass_id: {} for ass_id in asset_ids}
	}

	for ass_id, entries in assets_shots.items():
		for entry in entries:
			result['screen_time'][ass_id] += entry['shots.cut_duration']
			result['shot_count'][ass_id] += 1
			if DEBUG:
				assert entry['shots.code'] not in result['shot_names'][ass_id]
			result['shot_names'][ass_id].append(entry['shots.code'])
			result['seq_names'][ass_id].append('<b>%s</b> - %s' % (entry['sequence.code'],
																   entry['sequence.title']))

	for ass_id, entries in assets_shots.items():
		count = result['shot_count'][ass_id]
		frames = result['screen_time'][ass_id]
		s = 's' if count > 1 else ''

		if frames > (fps * 90) + 12:
			duration = '\n({0:.1f} min)'.format((frames / fps) / 60)
		elif frames > (fps * 10) + 12:
			duration = '\n({0:01d} sec)'.format(frames // 24)
		elif frames > (fps * 2) + 12:
			duration = '\n({0:.1f} sec)'.format(frames / 24)
		else:
			duration = ''

		result['shot_info'][ass_id] = ('{count} shot{s}\n{frames:,} fr{duration}'
											.format(**locals()))
		result['tooltip_data'][ass_id] = {
			'seqs': sorted(set(result['seq_names'][ass_id])),
			'shots': sorted(set(result['shot_names'][ass_id]))}

	if callback:
		callback(result)
	return result

if __name__=='__main__':
	##from qshot.reader2 import asset_fetch_shotcount
	##def callballs(*x):
	##	x
	##result_old = asset_fetch_shotcount({'code': 'kardemommeby', 'fps': 24},
	##								   [{'id': <asset_id>,
	##									 'project': {'code': 'kardemommeby', 'fps': 24}}], callballs)
	assets_shots([10324])