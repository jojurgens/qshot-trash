
from qshot.api.db import execute
import qshot.config as CONFIG

# asset search hack $9383df
def filter_shots_by_assets(filters, project_id, previous_result=None, caller=''):
	# Renamed from
	#asset_ids = [x['id'] for x in filters[0][2] if isinstance(x, dict)]
	shots_include = []
	shots_exclude = []
	exlude_ids_bye_bye = []
	filter_count = 0
	print_queries = CONFIG.debug['print_query_filter_shots_by_assets']
	if caller in ('hasFilters', 'save_settings>setToolTip'):
		print_queries = False

	for flter in filters:
		if 1:
			# Fixme: Fails on Kutoppen Bucket C
			print_queries = True
			# When printing these queries, we search by asset code instead of
			# asset id, since it's easier to tell what we're actually doing then
			if print_queries:
				if len(flter[2])==1:
					asset_clause = "AND `Asset`.code = '%s'" % (flter[2][0]['code'])
				else:
					values = [x['code'] for x in flter[2]]
					asset_clause = "AND `Asset`.code IN ('%s')" % ("', '".join(values))
			else:
				if len(flter[2])==1:
					asset_clause = "AND `Asset`.id = %s" % (flter[2][0]['id'])
				else:
					values = map(str, [x['id'] for x in flter[2]])
					asset_clause = "AND `Asset`.id IN (%s)" % (','.join(values))

			if project_id in (408, 999, 1001):
				# Some projects - eg Kutoppen, Elias, Knutsen - only have assets linked,
				# so first get the seqs containing given assets, then filter by sequence_id
				# todo: dbconfig
				seq_query = (
				    '\tSELECT Sequence.id, Sequence.code FROM Sequence'
				    '\n\t    INNER JOIN x_Sequence_Asset AS x_Sequence_Asset_1 ON Sequence.id = x_Sequence_Asset_1.Sequence_id'
				    '\n\t    INNER JOIN Asset ON Asset.id = x_Sequence_Asset_1.Asset_id'
				    '\n\t WHERE Sequence.retired = 0'
				    '\n\t    AND Sequence.project_id={project_id}'
				    '\n\t    {asset_clause}'
				    '\n\t GROUP BY Sequence.id ORDER BY Sequence.code'
				    ).format(project_id = project_id,
				             asset_clause = asset_clause)

				seqs = execute(seq_query.replace('\t','').replace('\n',''))
				seqs = [x['id'] for x in seqs]
				if not seqs:
					# hack: Query result is nada, so mess up the query made by
					# caller in order to return nada zip ingenting
					return  [['id', 'is', -1]]

				shot_query = 'SELECT id FROM Shot WHERE sequence_id IN (%s)' % ','.join(map(str, seqs))
				if print_queries:
					print('\nfilter_shots_by_assets 1:\n%s\n%s' % (seq_query, shot_query))
			else:
				shot_query = (
				    '\t SELECT Shot.id, Shot.code FROM Shot'
				    '\n\t    INNER JOIN x_Shot_Asset AS x_Shot_Asset_1 ON Shot.id = x_Shot_Asset_1.Shot_id'
				    '\n\t    INNER JOIN Asset ON Asset.id = x_Shot_Asset_1.Asset_id'
				    '\n\t WHERE Shot.retired = 0'
				    '\n\t    AND Shot.project_id={project_id}'
				    '\n\t    {asset_clause}'
				    '\n\t GROUP BY Shot.id ORDER BY Shot.code'
				    ).format(project_id = project_id,
				             asset_clause = asset_clause)

			if print_queries:
				print('\nfilter_shots_by_assets 2:\n%s' % shot_query)

			result = execute(shot_query.replace('\t','').replace('\n',''))

			#print 'ASS QUERY', round(time.time()-tm, 3)

			if result:
				if flter[1]=='contains':
					shots_include.append(result)
					filter_count += 1
				else:
					shots_exclude.append(result)
			else:
				# hack: Query result is nada, so mess up the query made by
				# caller in order to return nada zip ingenting
				return [['id', 'is', -1]]

	def shots_that_match_all(all_shots):
		if len(all_shots)==1:
			result = [x['id'] for x in all_shots[0]]
		else:
			suckyhack = {}
			for shots in all_shots:
				for s in shots:
					suckyhack.setdefault(s['id'], 0)
					suckyhack[s['id']] += 1
			result = [k for k,v in suckyhack.items() if v==len(shots_include)]
		return sorted(set(result))

	shots_include = shots_that_match_all(shots_include)
	shots_exclude = shots_that_match_all(shots_exclude)
##	print 'shots_include: %i, shots_exclude: %i' % (len(shots_include),len(shots_exclude))
##	print 'shots_include: %s, shots_exclude: %s' % (shots_include, shots_exclude)
##	print '-'*100
	if not shots_include and not shots_exclude:
		return [['id', 'is', -1]]

	#exclude_ids = set([x['id'] for x in shots_exclude])
	if not shots_include and shots_exclude:
			return  [['id','is_not', shots_exclude]]
	elif not shots_include:
		return []

##	id_count = {}
##	for shot in shots_include:
##		if shot['id'] not in shots_exclude:
##			id_count.setdefault(shot['id'], 0)
##			id_count[shot['id']] += 1
##
##	shots_ids_with_max_count = [id for id, count in id_count.items()
##		                        if count==filter_count]
##	shots_ids_with_max_count = [x for x in shots_ids_with_max_count
##		                        if x not in exclude_ids]
	shot_ids = [x for x in shots_include if x not in shots_exclude]
	return [['id', 'is', shot_ids]]


def _m2m_3_0_argument_compat_fix(filters):
	"""
	2.5 and 3.0 use different format for filters - convert to 2.5 format

	2.5 examples:
	[['assets', 'contains',
		[{u'code': u'BearFather', u'id': 5083, u'type': u'Char'},
		 {u'code': u'Bakery ext', u'id': 5102, u'type': u'Set'}]]]

	   [['assets', 'contains',     [{u'code': u'Bakery ext', u'id': 5102, u'type': u'Set'}]],
		['assets', 'not_contains', [{u'code': u'BearFather', u'id': 5083, u'type': u'Char'}]]]
	"""
	compat = [['assets','contains',[]],
		      ['assets','not_contains',[]]]
	for entry in filters:
		if entry['operator'] == 'is':
			if isinstance(entry['value'], list):
				compat[0][2].extend(entry['value'])
			else:
				compat[0][2].append(entry['value'])
		else:
			if isinstance(entry['value'], list):
				compat[1][2].extend(entry['value'])
			else:
				compat[1][2].append(entry['value'])
	filters = []
	if compat[0][2]:
		filters.append(compat[0])
	if compat[1][2]:
		filters.append(compat[1])

##	print filters
	return filters