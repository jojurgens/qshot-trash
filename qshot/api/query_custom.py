from __future__ import absolute_import
import datetime as dt

from sqlalchemy.sql import exists
from sqlalchemy import func, and_
from sqlalchemy.orm import aliased

import qshot
from qshot.qsix import long
import qshot.config as CONFIG
from qshot.sql.model import Shot, Version
from .db import execute_query
from qshot.qsix import map2

from ._base import Operators as op
ALL, ANY, IS, IS_NOT, CONDITIONS, FILTER_OPERATOR = (
	op.ALL, op.ANY, op.IS, op.IS_NOT, op.CONDITIONS, op.FILTER_OPERATOR
)
if qshot.TYPE_CHECKING:
	from typing import Optional as op

from qshot.sql.helpers import print_query

def _build_version_subquery(
	    what, # type: str
	    step, # type: str
	    project_id, # type: op[int]
	    sequence_ids, # type: op[int]
	    shot_ids=None, # type: op[list[int]]
	    max_version_age=0
	):
	"""
    Build a subquery to retrieve the latest version for a specific step within each shot.

    Args:
        `what` (str):
		    'current' or 'other' - used to distinguish between different steps when naming subquery.
        `step` (str):
		    The production step (e.g., 'anim', 'render') for which the latest version is required.
        `project_id` (int):
		    The ID of the project to filter the shots by.
		`sequence_ids` (list[int]):
		    A list of sequence IDs to filter the subquery. If None, all sequences are considered
        `shot_ids` (list[int], optional):
		    A list of shot IDs to filter the subquery. If None, all shots are considered.
        `max_version_age` (int, optional):
		    The maximum age in days of the versions to be considered. Versions older than this will be excluded.

    Returns:
        sqlalchemy.sql.selectable.Alias: A subquery returning the shot ID and the maximum
		'newest' date for the specified step.
    """
	version_alias = aliased(Version, name='version_'+what)

	subquery = version_alias.query(
		version_alias.shot_id,
		func.max(version_alias.newest).label('max_newest')
	).filter(
		version_alias.step == step,
		version_alias.retired == False
	)
	if max_version_age:
		start_date = dt.datetime.now() - dt.timedelta(days=max_version_age)
		subquery = subquery.filter(version_alias.newest >= start_date)

	if project_id:
		subquery = subquery.filter(version_alias.project_id == project_id)
	if sequence_ids:
		subquery = subquery.filter(version_alias.sequence_id.in_(sequence_ids))
	if shot_ids:
		subquery = subquery.filter(version_alias.shot_id.in_(shot_ids))

	subquery = (
		subquery
		.group_by(version_alias.shot_id)
		.subquery(name='subquery_'+what)
	)

	return subquery


def shots_w_version_date_mismatch(
		current_step='',
		other_step='',
		comparision='newer',
		query=None, # type: op[sqlalchemy.orm.query.Query]
		project_id=None, # type: op[int]
		sequence_ids=None, # type: op[list[int]]
		shot_ids=None, # type: op[list[int]]
		max_version_age=0,
		*expressions
	):
	"""
    Find shots where the latest version of one step is newer (or older) than the
	latest version of another step on the same shot.

    Args:
        `current_step` (str):
		    The production step (e.g., 'anim') to compare against another step.
        `other_step` (str):
		    The production step (e.g., 'render') to be compared with the current step.
        `comparision` (str):
		    Determines whether to find shots where the current step is 'newer' or 'older'
			than the other step.
        `query` (sqlalchemy.orm.query.Query, optional):
		    The base query to build upon. If None, a new query is created.
        `project_id` (int, optional):
		    The ID of the project to filter shots by.
        `sequence_ids` (list[int] or int, optional):
		    The sequence IDs to filter shots by.
        `shot_ids` (list[int] or int, optional):
		    The shot IDs to filter the query by.
        `max_version_age` (int, optional):
		    The maximum age in days of the versions to consider. Older versions will be excluded.
        *`expressions`:
		    Additional filter expressions to apply to the the outer shot query.

    Returns:
        sqlalchemy.orm.query.Query: A query object that can be executed to find shots matching the criteria.

    """
	if isinstance(sequence_ids, (int, long)):
		sequence_ids = [sequence_ids]
	if isinstance(shot_ids, (int, long)):
		shot_ids = [shot_ids]

	if not query:
		query = Shot.query()

	# Subqueries to get newest version for current/other per shot
	subquery_current = _build_version_subquery(
		'current', current_step, project_id, sequence_ids, shot_ids, max_version_age
	)
	subquery_other = _build_version_subquery(
		'other', other_step, project_id, sequence_ids, shot_ids, max_version_age
	)

	# Main query to compare the newest versions between the two steps
	query = (
		query.join(
			subquery_current,
			subquery_current.c.shot_id == Shot.id
		).join(
			subquery_other,
			subquery_other.c.shot_id == Shot.id
		)
	)
	if comparision=='newer':
		query = query.filter(
			subquery_current.c.max_newest > subquery_other.c.max_newest
		)
	else:
		query = query.filter(
			subquery_current.c.max_newest < subquery_other.c.max_newest
		)

	if project_id:
		query = query.filter(Shot.project_id == project_id)
	if sequence_ids:
		query = query.filter(Shot.sequence_id.in_(sequence_ids))

	if shot_ids:
		query = query.filter(Shot.id.in_(shot_ids))

	if expressions:
		query = query.filter(*expressions)

	print('-'*80)
	print_query(query)

	return query


def find_newer_anim_versions(
		current_step='',
		other_step='',
		query=None,
		project_id=None,
		shot_ids=None,
		expressions=None
	):
	"""
	This function retrieves all `current_step` versions where the 'newest' date
	is greater than the 'newest' date of the corresponding other_step step version
	within the same shot. The query uses SQLAlchemy to perform this comparison
	using an EXISTS clause, ensuring that we only retrieve `current_step` versions
	that are newer than their other_step counterparts.

	Returns:
		List[Version]: A list of Version objects where the `current_step` is newer than the other_step step.
	"""

	# Access the session associated with the Version model
##	session = Version.session

	# Create an alias for the Version table to represent other_step step versions
	version_other = aliased(Version, name='version_other')
	if not query:
		query = Version.query() # session.query(Version)

	query = (
		query
		# Join the Version table with the Shot table based on shot_id # type: ignore
		.join(Version.shot)

		# Filter to only include rows where the step is `current_step`
		.filter(Version.step == current_step)

		.filter(
			# Use EXISTS to create a subquery
			exists()

			# Ensure the subquery correlates versions by shot_id
			.where(version_other.shot_id == Version.shot_id)

			# Subquery only considers versions where the step is other_step
			.where(version_other.step == other_step)

			# Compare the 'newest' date of version where step==`current_step` and those where step==other_step
			.where(Version.newest > version_other.newest)
			#
		)
	)
	if project_id:
		query = query.filter(Version.project_id==project_id)

	if shot_ids and isinstance(shot_ids, (list, tuple)):
		query = query.filter(Version.shot_id.in_(shot_ids))
	elif shot_ids:
		query = query.filter(Version.shot_id == shot_ids)

	if expressions:
		query = query.filter(*expressions)
	return query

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
