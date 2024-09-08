from __future__ import print_function

import qshot
from qshot import api
import qshot.qt.qthelpers as qth

from qshot import loggers
LOG = loggers.getLogger(__name__)


if True:

	def getCondition(self, caller='?'):
		# FixMe: There's a lot of overlap between getGuiValues, getCondition and _getClearableComboFilters
		LOG.nag('')
		entries = []

		# Get filters for assets
		asset_entries, other_filters = _getClearableComboFilters(self, caller)
		if other_filters:
			entries.extend(other_filters)

		if asset_entries and caller=='hasFilters':
			# Just return som dummy data to assert that filters are active
			return {'foo': 'barf'}
		elif asset_entries and caller!='save_settings>setToolTip':
			# should have and/or toggle here
			LOG.nag('Asset filter hack - call query_custom.filter_shots_by_assets')
			entries = filter_shots_by_assets(
				filters=asset_entries,
				project_id=self._project_id,
				previous_result=None,
				caller=caller
			)

		# filter refactor $2017-07-11-multiChoiceCombo
		if hasattr(self, 'textSearch'):
			searchText = self.textSearch.text()
			if searchText:
				name = qth.getValue(self.textSearchColumns)
				code = [c for n,c in self._textSearchColumnNames if n==name][0]

				if searchText=='/':
					entries.append([code, 'is_null', None])
				else:
					entries.append([code, 'contains', searchText])

		# filter refactor $2017-07-11-multiChoiceCombo
		if hasattr(self, 'TAGS_2016'):
			TAGS_2016 = self._getClearableComboFilters_tags(self.TAGS_2016)
			if TAGS_2016:
				entries.append(TAGS_2016)

		if hasattr(self, 'TAGS_2016_vfx'):
			# Alvaro's vfx tag filters
			TAGS_2016_vfx = self._getClearableComboFilters_tags(self.TAGS_2016_vfx)
			if TAGS_2016_vfx:
				entries.append(TAGS_2016_vfx)

		if entries:
			filters = {
				'operator': 'all',
				'-hello/Box_SmShotData.getCondition': ('3iu393wuh9', self.objectName()),
				'conditions': entries
			}
		else:
			filters = {}

		##if filters and caller not in ('hasFilters','save_settings>setToolTip'):
		##	print('Box_SmShotData.filters:')
		##	import pprint
		##	pprint.pprint(filters)
		return filters

	def _getClearableComboFilters(self, caller=''):
		# FixMe: There's a lot of overlap between getGuiValues, getCondition and _getClearableComboFilters
		# Removed a lot of redundant code; last seen in 931da36ed15d69fad13457882163d2f0ddff2656
		_dont_log = caller in ('hasFilters','save_settings>setToolTip')
		if not _dont_log: LOG.nag('')

		entries = self._getClearableComboFilters_doTheGetting()

		asset_filters = []
		other_filters = []

		if entries:
			for i, entry in enumerate(entries):
				code, operator, values = entry
				if code=='same_as':
					if values:
						values = [x['id'] for x in values] if len(values)>1 else values[0]['id']
						other_filters.append(['shotgroup_id', operator, values])
				elif values:
					if (code in ('sm_puppet', 'sm_prop_anim', 'location') or code.startswith('assets:')):
						# Fixed Hugo's request (no idea what it was, 2017-07-11)
						if operator in ('is', 'contains'):
							##assets_contains.extend(values)
							asset_filters.append(['assets', 'contains', values])
						else:
							##assets_not_contains.extend(values)
							asset_filters.append(['assets', 'not_contains', values])
					else:
						other_filters.append(entry)

		if not _dont_log:
			if asset_filters:
				LOG.nag('ShotData asset filters: %s' % asset_filters)
			if other_filters:
				LOG.nag('ShotData other filters: %s' % other_filters)
		return asset_filters, other_filters


import qshot.config as CONFIG
from qshot.api.db import execute_query
from qshot.api._base import Operators as op
ALL, ANY, IS, IS_NOT, CONDITIONS, FILTER_OPERATOR = (
	op.ALL, op.ANY, op.IS, op.IS_NOT, op.CONDITIONS, op.FILTER_OPERATOR
)
from qshot.qsix import map2

# asset search hack $9383df

# asset search hack $9383df
def filter_shots_by_assets(filters, project_id, previous_result=None, caller=''):
	"""
	Butt ugly hack for finding shots that contain certain assets.
	It queries shots or seqs with given asset assigned, and returns the seq/shot_ids

		SELECT Shot.id, Shot.code FROM Shot
			INNER JOIN x_Shot_Asset AS x_Shot_Asset_1 ON Shot.id = x_Shot_Asset_1.Shot_id
			INNER JOIN Asset ON Asset.id = x_Shot_Asset_1.Asset_id
		 WHERE Shot.retired = 0
			AND Shot.project_id=1
			AND `Asset`.code = 'billy'
		 GROUP BY Shot.id ORDER BY Shot.code #8e421

	 """
	# Renamed from
	#asset_ids = [x['id'] for x in filters[0][2] if isinstance(x, dict)]
	shots_include = []
	shots_exclude = []
	filter_count = 0
	print_queries = CONFIG._old_debug_settings['print_query_filter_shots_by_assets']
	if caller in ('hasFilters', 'save_settings>setToolTip'):
		print_queries = False

	for flter in filters:
		if 1:
			# Fixme: Fails on Kutoppen Bucket C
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
					values = map2(str, [x['id'] for x in flter[2]])
					asset_clause = "AND `Asset`.id IN (%s)" % (','.join(values))

			if project_id in (408, 999, 1001):
				# Some projects - eg Kutoppen, Elias, Knutsen - only have assets linked,
				# so first get the seqs containing given assets, then filter by sequence_id
				# todo: dbconfig
				seq_query = (
					'\tSELECT Sequence.id, Sequence.code FROM Sequence'
					'\n\t	INNER JOIN x_Sequence_Asset AS x_Sequence_Asset_1 ON Sequence.id = x_Sequence_Asset_1.Sequence_id'
					'\n\t	INNER JOIN Asset ON Asset.id = x_Sequence_Asset_1.Asset_id'
					'\n\t WHERE Sequence.retired = 0'
					'\n\t	AND Sequence.project_id={project_id}'
					'\n\t	{asset_clause}'
					'\n\t GROUP BY Sequence.id ORDER BY Sequence.code'
					).format(project_id = project_id,
							 asset_clause = asset_clause)

				seqs = execute_query(seq_query.replace('\t','').replace('\n',''))
				seqs = [x['id'] for x in seqs]
				if not seqs:
					# hack: Query result is nada, so mess up the query made by
					# caller in order to return nada zip ingenting
					return  [['id', IS, -1]]

				shot_query = 'SELECT id FROM Shot WHERE sequence_id IN (%s)' % ','.join(map2(str, seqs))
				if print_queries:
					print('\nfilter_shots_by_assets 1:\n%s\n%s #98s49' % (seq_query, shot_query))
			else:
				shot_query = (
					'\t SELECT Shot.id, Shot.code FROM Shot'
					'\n\t	INNER JOIN x_Shot_Asset AS x_Shot_Asset_1 ON Shot.id = x_Shot_Asset_1.Shot_id'
					'\n\t	INNER JOIN Asset ON Asset.id = x_Shot_Asset_1.Asset_id'
					'\n\t WHERE Shot.retired = 0'
					'\n\t	AND Shot.project_id={project_id}'
					'\n\t	{asset_clause}'
					'\n\t GROUP BY Shot.id ORDER BY Shot.code'
					).format(project_id = project_id,
							 asset_clause = asset_clause)

			if print_queries:
				print('\nfilter_shots_by_assets 2:\n%s #8e421' % shot_query)

			result = execute_query(shot_query.replace('\t',' ').replace('\n',' '))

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
				return [['id', IS, -1]]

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
		return [['id', IS, -1]]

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
##								if count==filter_count]
##	shots_ids_with_max_count = [x for x in shots_ids_with_max_count
##								if x not in exclude_ids]
	shot_ids = [x for x in shots_include if x not in shots_exclude]
	return [['id', IS, shot_ids]]