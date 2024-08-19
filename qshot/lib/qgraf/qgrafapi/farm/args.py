# -*- coding: utf-8 -*-
#==============================================================================
#
#  Copyright (c) 2024 QVisten
#  All rights reserved.
#
#  This file contains Confidential and Proprietary source code, belonging to
#  QVisten its contents may not be disclosed to third parties, copied or
#  duplicated in any form, in whole or in part, without prior permission.
#
#=============================================================================

'''
Any shared code for parsing information out of the URL arguments we received
from the user/Grafana.
'''

import datetime
## from dateutil import tz # py 3.12 needs sys.path fix here, but we're not using this right now anyway
import re

_FLASK = 'qshot' not in __file__
if _FLASK:
    from flask import request
else:
    # Monkeypatch the Flask request object so
    # that this works in standalone mode
    class PathcRequest:
        class args:
            @classmethod
            def get(cls, argName, default):
                return argName or default
    request = PathcRequest()

from . import constants

"""
def getDateTimeRangeFilter(fromArg, toArg):
    '''
    Given the name of two optional variables passed on the URL (e.g. "from" and
    "to"), this function parses them and turns them into a range filter that
    can be passed to pymongodb to match datetimes in the given range.

    :param fromArg: The name of the optional URL argument that contains the
                    lower bound of the timerange the user wants to match, e.g.
                    "from". This argument should contain a string with a float
                    timestamp value (see datetime.datetime.fromtimestamp()). If
                    not given, then no lower bound will be matched. The time
                    zone is assumed to be local (as Grafana does), _NOT_ UTC.
    :type fromArg: `basestring`

    :param toArg: The name of the optional URL argument that contains the upper
                  bound of the timerange the user wants to match, e.g. "to".
                  This argument should contain a string with a float timestamp
                  value (see datetime.datetime.fromtimestamp()). If not given,
                  then no upper bound will be matched. The time zone is assumed
                  to be local (as Grafana does), _NOT_ UTC.
    :type toArg: `basestring`

    :return: A dict filter that can be passed to pymongodb to filter dates. If
             no upper or lower bound was found, then an empty dict is returned.
    :rtype: `dict`
    '''
    utcTimeZone = tz.gettz('UTC')
    localTimeZone = tz.gettz()

    #Parse the lower bound.
    fromTime = None
    if request.args.get(fromArg, None):
        try:
            fromTime = float(request.args.get(fromArg))
        except ValueError:
            fromTime = None
    if fromTime:
        fromTime = datetime.datetime.fromtimestamp(fromTime)
        fromTime = fromTime.replace(tzinfo=utcTimeZone).astimezone(
                                                                  localTimeZone)

    #Parse the upper bound.
    toTime = None
    if request.args.get(toArg, None):
        try:
            toTime = float(request.args.get(toArg))
        except ValueError:
            toTime = None
    if toTime:
        toTime = datetime.datetime.fromtimestamp(toTime)
        toTime = toTime.replace(tzinfo=utcTimeZone).astimezone(localTimeZone)

    #Turn it into a range filter.
    result = {}
    if fromTime:
        if toTime:
            result = {'$gt' : fromTime,
                      '$lte' : toTime}
        else:
            result = {'$gt' : fromTime}
    else:
        if toTime:
            result = {'$lte' : toTime}

    return result
"""

def getListArgRegexp(argName, default):
    '''
    Given the name of a comma-separated optional argument that we expect might
    have been passed on the URL to this server, this function retrieves its
    value, splits it out on commas, and then turns it into a regexp that will
    match the given list of values.

    If no argument was found with this name, then the given ``default`` value
    will be inserted into the regexp string instead.

    :param argName: The name of the URL argument we want to search for, e.g.
                    "projects".
    :type argName: `basestring`

    :param default: The default value that we want to be inserted into the
                    resulting regexp text if no value was given for this
                    argument in our URL. This will typically be some default
                    regexp text that just matches everything.
    :type default: `basestring`

    :return: A formatted regexp text that would match the contents of the given
             ``argName`` if one was passed, or else formatted regexp text
             containing ``default``.
    :rtype: `basestring`
    '''
    argValue = request.args.get(argName, [])
    if argValue and (argValue != constants.ALL_LIST_VALUES):
        values = argValue.split(',')
        result = r'(%s)' % '|'.join([re.escape(value) for value in values])

    else:
        #We deliberately always include a colon, so that we allow for
        #the naming convention for "sabeltann2: q501.0_s016.0 - AnimPublish - ".
        #Ideally there would be a single "project" property consistently
        #available on all jobs that we could filter by - but alas there isn't,
        #so we have to make do :-/
        result = '(%s)' % default

    return result


def getStandardDeadlineJobFilters(projectsArg=None, batchTypesArg=None,
                                  usersArg=None, timeFilterArgs=None,
                                  sequencesArg=None, shotsArg=None):
    '''
    Given the names of various standard URL arguments (a pattern that we tend
    to reuse a lot here), this function retrieves their values and turns them
    into a series of filters that can be passed to pymongodb to filter the list
    of jobs as requested by the user.

    :param projectsArg: The name of the URL argument we want to use to filter
                        the list of projects whose Deadline jobs we wish to
                        query. If not given, then no project-filtering will be
                        done when searching Deadline. Typically this will be
                        "projects".
    :type projectsArg: `basestring`

    :param batchTypesArg: The name of the URL argument we want to use to filter
                          the list of jobs by batch type. If not given, then no
                          batch-type-filtering will be done when searching
                          Deadline. Typically this will be "batchTypes".
    :type batchTypesArg: `basestring`

    :param usersArg: The name of the URL argument we want to use to filter the
                     list of jobs by user. If not given, then no user-filtering
                     will be done when searching Deadline. Typically this will
                     be "users".
    :type usersArg: `basestring`

    :param timeFilterArgs: The names of the URL arguments we want to use to
                           filter the list of jobs by submission date. If not
                           given, then no submission-date-filtering will be done
                           when searching Deadline. Typically this will be
                           ("from", "to",).
    :type timeFilterArgs: two-item `tuple` of `basestring`

    :param sequencesArg: The name of the URL argument we want to use to filter
                         the list of jobs by the sequence they're for. If not
                         given, then no sequence-filtering will be done when
                         searching Deadline. Typically this will be "sequences".
    :type sequencesArg: `basestring`

    :param shotsArg: The name of the URL argument we want to use to filter the
                     list of jobs by the shot they're for. If not given, then no
                     shot-filtering will be done when searching Deadline.
                     Typically this will be "shots".
    :type shotsArg: `basestring`

    :return: A filter that can be passed to mongodb to filter the list of
             returned jobs.
    :rtype: `dict`
    '''
    results = {}

    #Find which projects/sequences/shots/batches the user wants to search for,
    #and build a regexp on the job "Batch" property that matches this. If no
    #argument was given, then we match everything.
    #
    #Ideally there would be a single "project" property consistently available
    #on all jobs that we could filter by... but alas there isn't, so we have to
    #make do with fragile naming convention regexps instead :-/
    projectRegexp = r'[a-zA-Z0-9_\.]+'
    if projectsArg:
        projectRegexp = getListArgRegexp(projectsArg, r'[a-zA-Z0-9_\.]+')

    #Build a regexp for searching for any sequences we were given
    sequencesRegexp = ''
    if sequencesArg:
        argValue = request.args.get(sequencesArg, [])
        if argValue and argValue != constants.ALL_LIST_VALUES:
            values = argValue.split(',')
            sequencesRegexp = '|'.join([r'%s_s\d+\.\d' % re.escape(value)
                                        for value in values])
        else:
            sequencesRegexp = ''

    #Build a regexp for searching any shots we were given
    shotsRegexp = ''
    if shotsArg:
        argValue = request.args.get(shotsArg, [])
        if argValue and argValue != constants.ALL_LIST_VALUES:
            values = argValue.split(',')
            shotsRegexp = '|'.join([re.escape(value) for value in values])
        else:
            shotsRegexp = ''

    #Sequence and shot are contained within a single field in the batch name, so
    #we have to combine both regexps into one.
    sequenceOrShotRegexp = ''
    if sequencesRegexp:
        if shotsRegexp:
            sequenceOrShotRegexp = '(%s|%s)' % (sequencesRegexp, shotsRegexp,)
        else:
            sequenceOrShotRegexp = '(%s)' % sequencesRegexp
    else:
        if shotsRegexp:
            sequenceOrShotRegexp = '(%s)' % shotsRegexp
        else:
            sequenceOrShotRegexp = r'[a-zA-Z0-9_\.]+'

    #Build a regexp for searching by any batch-type we were given
    batchTypeRegexp = r'[a-zA-Z0-9_\. ]+'
    if batchTypesArg:
        batchTypeRegexp = getListArgRegexp(batchTypesArg, r'[a-zA-Z0-9_\. ]+')

    if 'Husk' in batchTypeRegexp:
        # QShot hack - husk batches have a different naming structure
        # While other jobs use {project}: {seq} - {batchtype} - {date}
        # Husk jobs use {project}: {seq} - {layer} - {batchtype} - {date}

        if batchTypesArg == 'Husk':
            # Search for ANY job containing the word Husk-
            # eg "sabeltann2: q016.0_s006.0 - FG - Husk render - Jun 20, 16:01"
            # "sabeltann2: q016.0_s006.0 - BG - Husk preview - Jun 20, 16:01"
            batchRegexp = r'^%s\: %s - .*%s - .*' % (projectRegexp, sequenceOrShotRegexp,
                                                     '(Husk\\s\\S+)',)
        else:
            batchRegexp = r'^%s\: %s - %s - %s - .*' % (projectRegexp, sequenceOrShotRegexp,
                                                        r'[a-zA-Z0-9_\. ]+', batchTypeRegexp,)

    else:
        batchRegexp = r'^%s\: %s - %s - .*' % (projectRegexp, sequenceOrShotRegexp,
                                               batchTypeRegexp,)
    results['Props.Batch'] = {'$regex' : batchRegexp}
    """
    #If we were asked to filter by user, then do that too
    if usersArg:
        if request.args.get(usersArg, None):
            results['Props.User'] = {'$regex' : getListArgRegexp(usersArg,
                                                            r'[a-zA-Z0-9_\.]+')}

    #If we were asked to filter by date, then do that too
    if timeFilterArgs:
        timeFilter = getDateTimeRangeFilter(timeFilterArgs[0],
                                            timeFilterArgs[1])
        if timeFilter:
            results['Date'] = timeFilter
    """
    return results

"""
def getJobStateValues(jobStatesArg):
    '''
    Given the names of a URL argument (e.g. "jobStates"), this function
    retrieves the value of this argument and turns it into a list of Deadline
    job state values. Any unrecognised values are silently ignored; the value
    "all" is automatically interpreted as all statuses.

    This function is needed because we can't filter by batch state in a Deadline
    jobs query (filtering by job['Stat'] would filter jobs, not entire batches).
    We use this function so that if the user passed us a "jobState" arg, we can
    turn that into a list of state codes, and then filter batches by these
    manually outside the mongoDB query.

    :param jobStatesArg: The name of the URL argument we want to use to filter
                         the list of jobs by the batch state (e.g. "jobStates").
                         If the argument value is "all" or no argument value was
                         passed, then None is returned to indicate no filtering
                         is needed.
    :type jobStatesArg: `basestring`

    :return: Which Deadline batch codes the user wants to include in their
             search results. If no batch-state filtering is needed, then `None`
             is returned instead.
    :rtype: `list` of `int`, or `None`.
    '''
    results = None
    if request.args.get(jobStatesArg, None):
        stateLabels = request.args.get(jobStatesArg, [])
        if stateLabels and stateLabels != constants.ALL_LIST_VALUES:
            stateLabels = stateLabels.split(',')
            results = []
            for stateLabel in stateLabels:
                stateValue = constants.JOB_STATE_LABEL_TO_CODE.get(stateLabel,
                                                                    None)
                if stateValue != None:
                    results.append(stateValue)

    return results


def getTaskStateValues(taskStatesArg):
    '''
    Given the names of a URL argument (e.g. "taskStates"), this function
    retrieves the value of this argument and turns it into a list of Deadline
    task state values. Any unrecognised values are silently ignored; the value
    "all" is automatically interpreted as all statuses.

    :param taskStatesArg: The name of the URL argument we want to use to filter
                          the list of tasks (e.g. "taskStates"). If the argument
                          value is "all" or no argument value was passed, then
                          None is returned to indicate no filtering is needed.
    :type taskStatesArg: `basestring`

    :return: Which Deadline task codes the user wants to include in their search
             results. If no task-state filtering is needed, then `None` is
             returned instead.
    :rtype: `list` of `int`, or `None`.
    '''
    results = None
    if request.args.get(taskStatesArg, None):
        stateLabels = request.args.get(taskStatesArg, [])
        if stateLabels and stateLabels != constants.ALL_LIST_VALUES:
            stateLabels = stateLabels.split(',')
            results = []
            for stateLabel in stateLabels:
                stateValue = constants.TASK_STATE_LABEL_TO_CODE.get(stateLabel,
                                                                    None)
                if stateValue != None:
                    results.append(stateValue)

    return results
"""