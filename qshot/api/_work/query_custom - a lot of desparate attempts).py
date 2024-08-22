from __future__ import print_function, absolute_import
from sqlalchemy.orm import aliased
from sqlalchemy.sql import exists
from sqlalchemy import and_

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
"""
Building a system similar to Shotgun/ShotGrid with SqlAlchemy
Shots may have multiople versions. Versions have one shot
On each shot, there are usually multiople versions with different values for step - eg amim, layout, render, comp. Some shots have versions with ALL steps., others only have some steps

Now, we want to fimd shots where there are versions of one specific step whose date is newer than other versionns of a different step on the same shot.
For example, if a shot has 3 anim versions and 4 render version, where at least ONE of the anim versions are NEDWER than any of the render versions - this should be returned by the query. Other shots where all the anim versions are OLDER than any render versions, should not be returned

Write a function that takes argument project_id (filtering shots first by project_id), and then looks for any shots where anim versions are newer than render versions
"""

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
##    session = Version.session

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

def shots_w_version_date_mismatch(*args, **kwargs):
    return shots_w_version_date_mismatch_NEWEST(*args, **kwargs)


def shots_w_version_date_mismatch__SUBQUERY(
##        query = None,
        current_step='',
        other_step='',
        comparision = 'newer',
        query=None,
        project_id=None,
        sequence_ids=None,
##        shot_ids=None,
##        *expressions
    ):
    # Create an alias for the Version table to use for `other_step` versions
    version_other = aliased(Version, name='version_other')

    if not query:
        query = Shot.query()  # Initialize the query if it's not already defined

    # Subquery to find `Shot.id` where both `current_step` and `other_step` versions exist
    subquery = (
        Shot.query()
        .join(version_other, version_other.shot_id == Shot.id)  # Join with `other_step` version alias
        .with_entities(Shot.id)  # Select only the `Shot.id`
        .filter(Version.step == current_step)  # Filter for `current_step` versions
        .filter(version_other.step == other_step)  # Filter for `other_step` versions
        .filter(version_other.retired == False)  # Ensure `other_step` version is not retired
        .filter(
            Version.newest > version_other.newest  # Compare `newest` timestamps
            if comparision == 'newer'  # Check if `current_step` version is newer
            else Version.newest < version_other.newest  # Otherwise, check if `current_step` version is older
        )
    )
    if project_id:
        subquery = subquery.filter(Shot.project_id==project_id)

    if sequence_ids and isinstance(sequence_ids, (list, tuple)):
        subquery = subquery.filter(Shot.sequence_id.in_(sequence_ids))
    elif sequence_ids:
        subquery = subquery.filter(Shot.sequence_id == sequence_ids)

    subquery = (
        subquery
        .distinct()  # Ensure distinct `Shot.id` values
        .subquery()  # Convert to a subquery
    )

    query = (
        query
        # Join the Shot table with the Version table based on shot_id
        .join(Shot.versions)

        # Use distinct to return unique Shot records
        .distinct()

        # Filter to include only shots that match the subquery results
        .filter(Shot.id.in_(subquery))  # Filter to include only `Shot` records found in the subquery
    )
    print('-'*80)
    from qshot.sql.helpers import print_query; print_query(query)

    if project_id:
        query = query.filter(Shot.project_id==project_id)
    return query

from sqlalchemy.orm import aliased
from sqlalchemy import func

def shots_w_version_date_mismatch_JOIN(
        current_step='',
        other_step='',
        comparision='newer',
        query=None,
        project_id=None,
        sequence_ids=None,
        shot_ids=None,
        *expressions
    ):

    # Create aliases for the Version table to use for `current_step` and `other_step`
    current_version = aliased(Version, name='current_version')
    other_version = aliased(Version, name='other_version')

    if not query:
        query = Shot.query()

    query = (
        query
        .join(current_version, current_version.shot_id == Shot.id)
        .join(other_version, other_version.shot_id == Shot.id)
        .filter(
            current_version.step == current_step,
            other_version.step == other_step,
            current_version.retired == False,
            other_version.retired == False,
            #current_version.project_id == project_id
        )
        .group_by(Shot.id)
        .having(
            func.max(current_version.newest) > func.max(other_version.newest)
            if comparision == 'newer' else
            func.max(current_version.newest) < func.max(other_version.newest)
        )
    )

    if project_id:
        query = query.filter(Shot.project_id == project_id)

    if sequence_ids and isinstance(sequence_ids, (list, tuple)):
        query = query.filter(Shot.sequence_id.in_(sequence_ids))
    elif sequence_ids:
        query = query.filter(Shot.sequence_id == sequence_ids)

    if shot_ids and isinstance(shot_ids, (list, tuple)):
        query = query.filter(Shot.id.in_(shot_ids))
    elif shot_ids:
        query = query.filter(Shot.id == shot_ids)

    if expressions:
        query = query.filter(*expressions)

    print('-'*80)
    from qshot.sql.helpers import print_query; print_query(query)

    return query

from sqlalchemy.orm import aliased
from sqlalchemy import func, and_

def shots_w_version_date_mismatch_NEWEST(
        current_step='',
        other_step='',
        comparision='newer',
        query=None,
        project_id=None,
        sequence_ids=None,
        shot_ids=None,
        *expressions
    ):
    if isinstance(sequence_ids, (int, long)):
        sequence_ids = [sequence_ids]
    if isinstance(shot_ids, (int, long)):
        shot_ids = [shot_ids]

    # Aliases for Version table to handle current and other steps
    current_version = aliased(Version, name='current_version')
    other_version = aliased(Version, name='other_version')

    if not query:
        query = Shot.query()

    # Subquery to get the newest version for the current step
    subquery_current = (
        query.session.query(
            current_version.shot_id,
            func.max(current_version.newest).label('max_newest')
        )
        .filter(
            current_version.step == current_step,
            current_version.retired == False,
            current_version.project_id == project_id
        )
    )

        .group_by(current_version.shot_id)
        .subquery(name='subquery_current')
    )


    # Subquery to get the newest version for the other step
    subquery_other = (
        query.session.query(
            other_version.shot_id,
            func.max(other_version.newest).label('max_newest')
        )
        .filter(
            other_version.step == other_step,
            other_version.retired == False,
            other_version.project_id == project_id,
        )
        .group_by(other_version.shot_id)
    ).subquery(name='subquery_other')

    # Main query to compare the newest versions between the two steps
    query = (
        query.join(
            subquery_current,
            subquery_current.c.shot_id == Shot.id
        )
        .join(subquery_other,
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

    if sequence_ids and isinstance(sequence_ids, (list, tuple)):
        query = query.filter(Shot.sequence_id.in_(sequence_ids))
    elif sequence_ids:
        query = query.filter(Shot.sequence_id == sequence_ids)

    if shot_ids and isinstance(shot_ids, (list, tuple)):
        query = query.filter(Shot.id.in_(shot_ids))
    elif shot_ids:
        query = query.filter(Shot.id == shot_ids)

    if expressions:
        query = query.filter(*expressions)

    print('-'*80)
    print_query(query)

    return query


def shots_w_version_date_mismatch_EXISTS2(
        current_step='',
        other_step='',
        comparision = 'newer',
        query=None,
        project_id=None,
        sequence_ids=None,
        shot_ids=None,
        *expressions
    ):
    """
    Retrieves all shots where the `current_step` versions have a 'newest' date
    greater than the 'newest' date of the corresponding `other_step` versions
    within the same shot.

    The function uses SQLAlchemy to construct a query that checks for the existence
    of such patterns within the versions linked to each shot. It returns a list of
    Shot objects that meet this criteria.

    Returns:
        List[Shot]: A list of Shot objects where at least one `current_step` version
            is newer than a `other_step` version.
    """

    # Access the session associated with the Version model
##    session = Shot.session

    # Create an alias for the Version table to use for `other_step` versions
    version_other = aliased(Version, name='version_other')

    if not query:
        query = Shot.query()#.query(Shot)


    query = (
        query
        # Join the Shot table with the Version table based on shot_id
        .join(Shot.versions)

        # Use distinct to return unique Shot records
        .distinct()

        # Filter to include only `current_step` versions
        .filter(Version.step == current_step)

        # Filter to ensure both `current_step` and `other_step` versions exist
        .filter(
            exists()
            .where(and_(
                version_other.shot_id == Shot.id,
                version_other.step == other_step,
                version_other.retired == False,
                Version.step == current_step
            ))
        )

        .filter(
            # Use EXISTS to check the condition in the subquery
            exists()

             # Correlate by shot_id
            .where(version_other.shot_id == Shot.id)

            # Consider only `other_step` versions in the subquery
            .where(version_other.step == other_step)
            .where(version_other.retired == False)

            # Ensure the `current_step` version is older/newer than the `other_step` version
            .where(
                Version.newest > version_other.newest
                if comparision=='newer'
                else Version.newest < version_other.newest
            )
        )
    )

    # fail 1
    """
    VersionAlias1 = aliased(Version)
    VersionAlias2 = aliased(Version)
    anim_version = aliased(Version)
    render_version = aliased(Version)

    subquery = Version.session.query(anim_version.shot_id).\
        join(render_version, anim_version.shot_id == render_version.shot_id).\
        filter(
            anim_version.project_id == project_id,
            anim_version.step == 'anim',
            render_version.step == 'render',
            anim_version.newest > render_version.newest
        ).distinct()

    # Main query to get shots with those shot ids
    result = Shot.session.query(Shot).\
        filter(
            Shot.project_id == project_id,
            Shot.id.in_(subquery)
        )#.all()
    """

    # fail 2
    """
    subquery = Version.query(
        VersionAlias1.shot_id
        ).join(
        VersionAlias2, VersionAlias1.shot_id == VersionAlias2.shot_id
    ).filter(
        VersionAlias1.project_id == project_id,
        VersionAlias1.step == current_step,
        VersionAlias2.step == other_step,
        VersionAlias1.newest > VersionAlias2.newest
    ).distinct().subquery()

    result = query.filter(Shot.id.in_(subquery))
    """

    print('-'*80)
    from qshot.sql.helpers import print_query; print_query(query)

    if project_id:
        query = query.filter(Shot.project_id==project_id)

    if sequence_ids and isinstance(sequence_ids, (list, tuple)):
        query = query.filter(Shot.sequence_id.in_(sequence_ids))
    elif sequence_ids:
        query = query.filter(Shot.sequence_id == sequence_ids)

    if shot_ids and isinstance(shot_ids, (list, tuple)):
        query = query.filter(Shot.id.in_(shot_ids))
    elif shot_ids :
        query = query.filter(Shot.id == shot_ids)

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
                    '\n\t    INNER JOIN x_Sequence_Asset AS x_Sequence_Asset_1 ON Sequence.id = x_Sequence_Asset_1.Sequence_id'
                    '\n\t    INNER JOIN Asset ON Asset.id = x_Sequence_Asset_1.Asset_id'
                    '\n\t WHERE Sequence.retired = 0'
                    '\n\t    AND Sequence.project_id={project_id}'
                    '\n\t    {asset_clause}'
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
                    '\n\t    INNER JOIN x_Shot_Asset AS x_Shot_Asset_1 ON Shot.id = x_Shot_Asset_1.Shot_id'
                    '\n\t    INNER JOIN Asset ON Asset.id = x_Shot_Asset_1.Asset_id'
                    '\n\t WHERE Shot.retired = 0'
                    '\n\t    AND Shot.project_id={project_id}'
                    '\n\t    {asset_clause}'
                    '\n\t GROUP BY Shot.id ORDER BY Shot.code'
                    ).format(project_id = project_id,
                             asset_clause = asset_clause)

            if print_queries:
                print('\nfilter_shots_by_assets 2:\n%s #8e421' % shot_query)

            result = execute_query(shot_query.replace('\t','').replace('\n',''))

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
##    print 'shots_include: %i, shots_exclude: %i' % (len(shots_include),len(shots_exclude))
##    print 'shots_include: %s, shots_exclude: %s' % (shots_include, shots_exclude)
##    print '-'*100
    if not shots_include and not shots_exclude:
        return [['id', IS, -1]]

    #exclude_ids = set([x['id'] for x in shots_exclude])
    if not shots_include and shots_exclude:
            return  [['id','is_not', shots_exclude]]
    elif not shots_include:
        return []

##    id_count = {}
##    for shot in shots_include:
##        if shot['id'] not in shots_exclude:
##            id_count.setdefault(shot['id'], 0)
##            id_count[shot['id']] += 1
##
##    shots_ids_with_max_count = [id for id, count in id_count.items()
##                                if count==filter_count]
##    shots_ids_with_max_count = [x for x in shots_ids_with_max_count
##                                if x not in exclude_ids]
    shot_ids = [x for x in shots_include if x not in shots_exclude]
    return [['id', IS, shot_ids]]