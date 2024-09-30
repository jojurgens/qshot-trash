from __future__ import absolute_import
import datetime as dt

from sqlalchemy import func
from sqlalchemy.sql import exists
from sqlalchemy.orm import aliased

import qshot
from qshot.qsix import long
import qshot.config as CONFIG
from qshot.sql.helpers import execute_query
from qshot.sql.model import Shot, Version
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
