"""

			sort_column = dconf.playback_by_date__order_by.getconf(entities[0]['projectname'])
			exclude_steps = dconf.playback_by_date__exclude_steps.getconf(entities[0]['projectname'])
			shot_versions = sorted(shot_versions, key=lambda v: v['newest'])

			# Exclude a few steps we don't want to show by default when
			# showing by date (vfx, assetsim, etc)
			shot_versions = [v for v in shot_versions_all
		                     if v['step'] not in exclude_steps]
			if not shot_versions:
				# Oh darn, we have nothing to show. Very well, show the
				# ignored suckers after all then
				shot_versions = shot_versions_all



			sort_column = dconf.playback_by_date__order_by.getconf(entities[0]['projectname'])
			exclude_steps = dconf.playback_by_date__exclude_steps.getconf(entities[0]['projectname'])
				shot_versions = sorted(shot_versions, key=lambda v: v['newest'])

				# Exclude a few steps we don't want to show by default when
				# showing by date (vfx, assetsim, etc)
				shot_versions = [v for v in shot_versions_all
				                 if v['step'] not in exclude_steps]
				if not shot_versions:
					# Oh darn, we have nothing to show. Very well, show the
					# ignored suckers after all then
					shot_versions = shot_versions_all


		if data['projectname'] not in ('kongsberg_uae','elias'):# dbconfig
			# Show the thumbnails embedded in Shot record, not the thumbnail for
			# whichever version is loaded subsequently
			pass
		else:
		 .>>

		if dconf.shotlist_load__defer_thumbnails.getbool(data['projectname']):
			# Show the thumbnails embedded in Shot record, not the thumbnail for
			# whichever version is loaded subsequently
			pass
		else:
			data['thumbnail'] = 'deferred'
			try:
				if sequences:
"""
from __future__ import print_function, division
import time
import datetime as dt

import qshot
from qshot import api
import qshot.config as CONFIG
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.config.tasks as config_tasks

from qshot import loggers
from qshot.qsix import basestring
from qshot.qsix import unicode
PRTIME= loggers.print_timing

_NO_VALUE = qshot._NO_VALUE
import qshot.config.dbconfig as dconf




def get_seqnames(project, task_status='',
                 order_by='code', show_omit=False):
	# only used by SeqListWidget.fetchSequences()
	#sqh.replace_sessions(caller='get_seqnames') # reconnect before fetching seqnames
	if isinstance(project, basestring):
		project = api.resolve(project)
	project_id = project['id']

	Q, T = m.Sequence, m.Task
	columns = [Q.id, Q.code, Q.sequence_type, Q.title, Q.status]
	if order_by not in ('code', 'name', '', None):
		columns.append(getattr(Q, order_by))

	seq_shot_query = Q.query(*columns).filter(Q.project_id==project_id)
	if not show_omit:
		seq_shot_query = seq_shot_query.filter(m.or_(Q.status!='omt', Q.status==None))

	seqs = api.execute_query(sqh.format_query(seq_shot_query),
	                         query_name = 'q::reader.get_seqnames')

	if task_status and task_status!='all':
		task_query = (Q.query(T.sequence_id, T.status)
		               .filter(T.project_id==project_id,
		                       T.step==task_status,
		                       T.sequence_id!=None)
		               .group_by(T.id)) # fuck slow on Julija's machine if not grouping!

		tasks = api.execute_query(sqh.format_query(task_query),
		                          query_name = 'q::reader.get_seqnames (task_query)')
		tasks = dict((t['sequence_id'],t['status']) for t in tasks)
		for q in seqs:
			q['status'] = tasks.get(q['id'])

	if order_by == 'status':
		ordered = []
		for q in seqs:
			status = config_tasks.STATUSES.get(q['status'])
			ordered.append([status.weight, q])
		seqs = [x[1] for x in sorted(ordered)]
	elif order_by not in ('code','name','',None):
		seqs = sorted(seqs, key=lambda x: x[order_by])
	#   FIXME: Human sort seqs by name
	#	nicesort = h.natural_sort([x['code'] for x in self.sequences])

	for q in seqs:
		q['entity_type'] = 'Sequence'
		if not q['status']:
			q['status'] = 'wtg'
		#q['project'] = project
	return seqs



def count_notes(task_ids): # not in use
	api.execute_query('''
	SELECT Note.id, Note.type, Note.closed
	    FROM Note
	    INNER JOIN x_note_task
	    ON x_note_task.Note_id=Note.id
	    WHERE x_note_task.Task_id IN (%s)
	        AND (Note.closed = 0 OR Note.closed IS NULL)''')


_SEQ_ASSET_QUERY = """
SELECT Asset_1.id AS "Asset.id",
       Asset_1.code AS "Asset.code",
       Asset_1.shortname AS "Asset.shortname",
       Asset_1.type AS "Asset.type",
       Sequence.id AS "Sequence.id"
FROM Sequence
LEFT OUTER JOIN (`x_sequence_asset` AS x_Seq_Asset_1
                 INNER JOIN Asset AS Asset_1 ON Asset_1.id = x_Seq_Asset_1.Asset_id)
	            ON Sequence.id = x_Seq_Asset_1.Sequence_id
WHERE Sequence.retired = 0
  AND Asset_1.retired = 0
  AND Sequence.id IN  (%s)
ORDER BY Asset_1.type, Asset_1.code"""

# Similar query made by `query_custom.filter_shots_by_assets()`:
##	SELECT Sequence.id, Sequence.code FROM Sequence
##	    INNER JOIN x_Sequence_Asset AS x_Sequence_Asset_1 ON Sequence.id = x_Sequence_Asset_1.Sequence_id
##	    INNER JOIN Asset ON Asset.id = x_Sequence_Asset_1.Asset_id
##	 WHERE Sequence.retired = 0
##	    AND Sequence.project_id=999
##	    AND `Asset`.id = 7496
##	 GROUP BY Sequence.id ORDER BY Sequence.code


_SHOT_ASSET_QUERY = """
SELECT Asset_1.id AS "Asset.id",
       Asset_1.code AS "Asset.code",
       Asset_1.shortname AS "Asset.shortname",
       Asset_1.type AS "Asset.type",
       Shot.id AS "Shot.id"
FROM Shot
LEFT OUTER JOIN (x_Shot_Asset AS x_Shot_Asset_1
                 INNER JOIN Asset AS Asset_1 ON Asset_1.id = x_Shot_Asset_1.Asset_id)
	        ON Shot.id = x_Shot_Asset_1.Shot_id
WHERE Shot.retired = 0
  AND Asset_1.retired = 0
  AND Shot.id IN (%s)
  ORDER BY Asset_1.type, Asset_1.code"""


def _shot_asset_entry(ass):
	return {
	    'entity_type': 'Asset',
	    'hello': 'e32-w3039',
	    'id': ass['Asset.id'],
	    'code': ass['Asset.code'],
	    'shortname': ass['Asset.shortname'],
	    'type': ass['Asset.type']}

def shot_fetch_assets(shots, callback):
	track_by_seq = dconf.track_shot_asset_by_seq.getbool(shots[0]['projectname'])
	tm = time.time()
	if track_by_seq:
		ids = ','.join([unicode(x['sequence_id']) for x in shots])
		querystr =  _SEQ_ASSET_QUERY % ids
	else:
		ids = ','.join([unicode(x['id']) for x in shots])
		querystr =  _SHOT_ASSET_QUERY % ids

	result = api.execute_query(querystr)#, inject={'entitytype': 'Asset'})

	assets = {}
	if track_by_seq:
		assets_by_seq_id = {}
		for ass in result:
			assets_by_seq_id.setdefault(ass['Sequence.id'], [])
			assets_by_seq_id[ass['Sequence.id']].append(ass)

		for s in shots:
			if s['sequence_id'] in assets_by_seq_id:
				assets.setdefault(s['id'], [])
				for ass in assets_by_seq_id[s['sequence_id']]:
					assets[s['id']].append(_shot_asset_entry(ass))
	else:
		for x in result:
			assets.setdefault(x['Shot.id'], [])
			assets[x['Shot.id']].append({
				               'entity_type': 'Asset',
				               'hello': 'w30ejke309',
				               'id': x['Asset.id'],
				               'code': x['Asset.code'],
				               'shortname': x['Asset.shortname'],
				               'type': x['Asset.type']})
	#print './----/-/-/-/-   Shot>Asset threaded query', round(time.time()-tm, 3)
	callback(assets)


def shot_fetch_slates(shots, callback):
	track_by_seq = dconf.track_shot_asset_by_seq.getbool(shots[0]['projectname'])
	tm = time.time()
	ids = ','.join([unicode(x['id']) for x in shots])
	querystr =  """
SELECT Shot.id AS "Shot.id",
       Slate_1.id AS "id",
       Slate_1.code AS "code",
       Slate_1.takenames AS "takenames",
       Slate_1.shotnames AS "shotnames",
       Slate_1.status AS "status",
       Slate_1.moco AS "moco",
       Slate_1.shoot_start AS "shoot_start",
       Slate_1.shoot_end AS "shoot_end",
       Slate_1.lighting_camera AS "dop",
       Slate_1.lens AS "lens"
FROM Shot
LEFT OUTER JOIN (x_Slate_Shot AS x_Slate_Shot
                 INNER JOIN Slate AS Slate_1 ON Slate_1.id = x_Slate_Shot.Slate_id)
	        ON Shot.id = x_Slate_Shot.Shot_id
WHERE Shot.retired = 0
  AND Slate_1.retired = 0
  AND Shot.id IN (%s)""" % ids

	result = api.execute_query(querystr)

	linked = {}
	for x in result:
		linked.setdefault(x['Shot.id'], [])
		linked[x.pop('Shot.id')].append(x)
	#print './----/-/-/-/-   Shot>Slate threaded query', round(time.time()-tm, 3)
	callback(linked)

def asset_fetch_shotcount(projectname, assets, callback):
	ids = ','.join([unicode(x['id']) for x in assets])
	tm = time.time()
	if dconf.track_shot_asset_by_seq.getbool(projectname):
		query = """
		SELECT x_Sequence_Asset.Asset_id, COUNT(Sequence.id) AS shot_count,
		       Sequence.code AS seqname, Sequence.cut_duration
		 FROM Sequence, x_Sequence_Asset
		WHERE x_Sequence_Asset.Asset_id IN (%s)
		   AND Sequence.id = x_Sequence_Asset.Sequence_id
		   GROUP BY x_Sequence_Asset.Asset_id, Sequence.code""" % ids
	else:
		query = """
		SELECT x_Shot_Asset.Asset_id,
		       Shot.seqname AS seqname, Shot.cut_duration
		  FROM Shot, x_Shot_Asset
		  WHERE x_Shot_Asset.Asset_id IN (%s)
		       AND Shot.id = x_Shot_Asset.Shot_id
		       AND Shot.status != 'omt'
		       GROUP BY x_Shot_Asset.Asset_id, Shot.id""" % ids

	query_result = api.execute_query(query)#, inject={'entitytype': 'Asset'})
	#shotcounts = dict((x['Asset_id'],0) for x in query_result)
	#result = dict((ass['id'],{'shot_count':0}) for ass in assets)
	result = {'shot_count': dict((ass['id'],0) for ass in assets),
	          'frames':     dict((ass['id'],0) for ass in assets),
	          'shotcount_text': {}, 'screen_time': {}, 'shotcount': {}}

	for row in query_result:
		id = row['Asset_id']
		result['shot_count'][id] += 1
		result['shot_count'][id] += 1
		#print result['frames'][id], '+', row['cut_duration'],'=',result['frames'][id] + row['cut_duration']
		result['frames'][id]     += row['cut_duration']

		if projectname not in ('knutsen','elias'):
			result.setdefault(row['seqname'], {})
			result[row['seqname']].setdefault(id, 0)
			result[row['seqname']][id] += 1

	typestr = 'seq' if projectname in ('elias','knutsen') else 'shot'
	for id, shotcount in result['shot_count'].items():
		fps = assets[0]['project']['fps'] or qshot.constants.FPS_DEFAULT
		if result['frames'][id] > 3600:
			length = '{0:.1f} min'.format((result['frames'][id] / fps) / 60)
		else:
			length = '{0:01d} sec'.format(result['frames'][id] // fps)

		result['shotcount_text'][id] = '%i %s%s\n%s' % (shotcount, typestr,
		                                                '' if shotcount==1 else 's',
		                                                length)
		result['screen_time'][id] = result['frames'][id]
		result['shotcount'][id] = shotcount
	##print './----/-/-/-/-   Asset>shotcount threaded query', round(time.time()-tm, 3)
	callback(result)