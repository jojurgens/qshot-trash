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

import datetime
import re

#A special value we allow to be passed in to our various query arguments (e.g.
#http://server:5000/some/page?projects=*) to indicate that we don't want
#any filtering.
ALL_LIST_VALUES = '*'

#For matching the name of a project/sequence/shot from a deadline job batch name
BATCH_NAME_PROJECT_REGEXP = re.compile(r'^([a-zA-Z0-9_]+)\: ')
BATCH_NAME_SEQUENCE_REGEXP = re.compile(r'^[a-zA-Z0-9_]+\: '
                                        r'(q\d+\.\d)_s\d+\.\d -')
BATCH_NAME_SHOT_REGEXP = re.compile(r'^[a-zA-Z0-9_]+\: '
                                        r'(q\d+\.\d_s\d+\.\d) -')

#The Deadline MongoDB server we want to query
DEADLINE_URL = 'deadline.qvisten.no'
DEADLINE_REST_API_PORT = 8082
DEADLINE_MONGODB_PORT = 27100

#The datetime value that Deadline gives us for an empty date (e.g. if we ask for
#the completion datetime of a job that hasn't even started yet).
EMPTY_DATETIME = datetime.datetime(1, 1, 1, 0, 0)

#Which fields on the document contain progress information for each job in
#Deadline? We use lists rather than tuples here, even though these are static.
#This is so that the user can add these to the end of an existing list of
#projection fields (Python doesn't allow lists and tuples to be added together).
JOB_CHUNK_FIELDS = ['CompletedChunks', 'FailedChunks', 'PendingChunks',
                    'QueuedChunks', 'RenderingChunks', 'SuspendedChunks']
JOB_CHUNK_PROGRESS_FIELDS = ['CompletedChunks', 'RenderingChunks']

#File extensions that we allow to be played via an rvlink://
RV_FILE_EXTENSIONS = {'.jpg', '.png', '.exr', '.tga', '.tif'}

#Map from integer values in Deadline's "Stat" property to a job state we can
#understand.
JOB_STATE_UNKNOWN = 0
JOB_STATE_ACTIVE = 1
JOB_STATE_SUSPENDED = 2
JOB_STATE_COMPLETED = 3
JOB_STATE_FAILED = 4
JOB_STATE_UNKNOWN = 5
JOB_STATE_PENDING = 6

JOB_STATE_CODE_TO_LABEL = {
    JOB_STATE_UNKNOWN   : 'Unknown',
    JOB_STATE_ACTIVE    : 'Active',
    JOB_STATE_SUSPENDED : 'Suspended',
    JOB_STATE_COMPLETED : 'Completed',
    JOB_STATE_FAILED    : 'Failed',
    JOB_STATE_PENDING   : 'Pending'
}
JOB_STATE_LABEL_TO_CODE = {
    'Unknown'   : JOB_STATE_UNKNOWN,
    'Active'    : JOB_STATE_ACTIVE,
    'Suspended' : JOB_STATE_SUSPENDED,
    'Completed' : JOB_STATE_COMPLETED,
    'Failed'    : JOB_STATE_FAILED,
    'Pending'   : JOB_STATE_PENDING
}


#Map from integer values in Deadline's "Stat" property to a task state we can
#understand. Annoyingly, the state values for tasks are different to those for
#jobs, and I haven't found all of these values yet
TASK_STATE_UNKNOWN1 = 0
TASK_STATE_UNKNOWN2 = 1
TASK_STATE_QUEUED = 2
TASK_STATE_SUSPENDED = 3
TASK_STATE_RENDERING = 4
TASK_STATE_COMPLETED = 5
TASK_STATE_FAILED = 6
TASK_STATE_UNKNOWN3 = 7
TASK_STATE_PENDING = 8

TASK_STATE_CODE_TO_LABEL = {
    TASK_STATE_UNKNOWN1   : 'Unknown1',
    TASK_STATE_UNKNOWN2   : 'Unknown2',
    TASK_STATE_QUEUED     : 'Queued',
    TASK_STATE_SUSPENDED  : 'Suspended',
    TASK_STATE_RENDERING  : 'Rendering',
    TASK_STATE_COMPLETED  : 'Completed',
    TASK_STATE_FAILED     : 'Failed',
    TASK_STATE_UNKNOWN3   : 'Unknown3',
    TASK_STATE_PENDING    : 'Pending'
}
TASK_STATE_LABEL_TO_CODE = {
    'Unknown1'  : TASK_STATE_UNKNOWN1,
    'Unknown2'  : TASK_STATE_UNKNOWN2,
    'Queued'    : TASK_STATE_QUEUED,
    'Suspended' : TASK_STATE_SUSPENDED,
    'Rendering' : TASK_STATE_RENDERING,
    'Completed' : TASK_STATE_COMPLETED,
    'Failed'    : TASK_STATE_FAILED,
    'Unknown3'  : TASK_STATE_UNKNOWN3,
    'Pending'   : TASK_STATE_PENDING,
}
