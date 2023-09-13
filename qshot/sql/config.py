TABLES_JOIN = {}
"""Populated by qshot.sql.helpers.setup_many_to_many()"""


EXCEPTION_CALLBACK = None
"""
Very hacky way of showing sessions errors in Qshot gui.
This is set to a callable by Qshot's gui
"""

USE_SESSION_ERROR_CALLBACK = True

CATCH_SQL_COMMIT_ERRORS = False

CONNECTION_POOLING = True
"""Impose a limit on the number of open connections"""

AUTO_REPLACE_SESSION = True

##CHECK_CONNECTION_BEFORE_QUERY = False
##"""Hack to test for broken SQL connections before executing a query."""


MAX_ALLOWED_SESSION_AGE = 60 * 30
"""Seconds between each automatic session recycle"""

_SESSION_TIMES_CONNECTED = 0
# Value increased on each connect by session.init()

_SESSION_COUNT = 0
# Value increased by helpers._sq_exe/execute_query()


PRINT_SESSION_ID = False

LAZYLOAD = {
    #'Shot.tasks': 'select',

    'Shot.media': 'select',
    'Media.shot': 'select',

    'Version.media': 'select',
    'Media.version': 'select',

    'Shot.versions': 'select',
    'Version.shot': 'subquery',

    'Take.versions': 'select',
    'Version.take': 'select',

    'Sequence.versions': 'select',
    'Version.sequence': 'select',
}


TABLE_IDS = {
    'Project':              1,
    'User':                 2,
    'Asset':                3,
    'Assetfile':            4,
    'Config':               5,
    'Computer':             6,
    'Sequence':             7,
    'Scene':                8,
    'Shot':                 9,
    'Shotgroup':           10,
    'Note':                11,
	'Renderjob':           12,
    'Reply':               13,
	'Slate':               14,
	'Thumbnail':           15,
    'Take':                16,
    'Task':                17,
    'Audiofile':           18,
    'Movie':               19,
    'Media':               20,
    'Version':             21, # 22
    'Retired':             23,
    'Activity':            24,
    'ProjectFile':         25,
    'PublishEvent':        26,
	'Candidate':           27,
	'ColumnSchema':        28,
	'CustomColumn':        29,
	'CutItem':             30,
	'Cutlist':             31,
	'PlayItem':            32,
	'Playlist':            33,
	'ProcessedEvent':      34,
	'SchemaColumnDefault': 35,
	'SmLightSetup':        36,
    'Department':          37,
    'GitLog':              38,
    'Position':            39,
    'ProjectCost':         40,
    'ProjectService':      41,
    'Role':                42,
    'Client':              43,
    'Service':             44,
    'Skattefunn':          45,
    'Software':            46,
    'TaskGroup':           47,
    'TaskGroupDefault':    48,
    'TaskWork':            49,
    'UserService':         50,
}

ATTRIBUTE_KEYS = {
    'asset_id':           1,  # UPDATE EventLog SET attribute_id =  1  WHERE attribute_name ='asset_id'      AND attribute_id IS NULL;
    'assets':             2,  # UPDATE EventLog SET attribute_id =  2  WHERE attribute_name ='assets'        AND attribute_id IS NULL;
    'audio':              3,  # UPDATE EventLog SET attribute_id =  3  WHERE attribute_name ='audio'         AND attribute_id IS NULL;
    'audio_offset':       4,  # UPDATE EventLog SET attribute_id =  4  WHERE attribute_name ='audio_offset'  AND attribute_id IS NULL;
    'author':             5,  # UPDATE EventLog SET attribute_id =  5  WHERE attribute_name ='author'        AND attribute_id IS NULL;
    'code':               6,  # UPDATE EventLog SET attribute_id =  6  WHERE attribute_name ='code'          AND attribute_id IS NULL;
    'content':            7,  # UPDATE EventLog SET attribute_id =  7  WHERE attribute_name ='content'       AND attribute_id IS NULL;
    'cut_duration':       8,  # UPDATE EventLog SET attribute_id =  8  WHERE attribute_name ='cut_duration'  AND attribute_id IS NULL;
    'cut_in':             9,  # UPDATE EventLog SET attribute_id =  9  WHERE attribute_name ='cut_in'        AND attribute_id IS NULL;
    'cut_out':           10,  # UPDATE EventLog SET attribute_id = 10  WHERE attribute_name ='cut_out'       AND attribute_id IS NULL;
    'days':              11,  # UPDATE EventLog SET attribute_id = 11  WHERE attribute_name ='days'          AND attribute_id IS NULL;
    'edit_in':           12,  # UPDATE EventLog SET attribute_id = 12  WHERE attribute_name ='edit_in'       AND attribute_id IS NULL;
    'edit_out':          13,  # UPDATE EventLog SET attribute_id = 13  WHERE attribute_name ='edit_out'      AND attribute_id IS NULL;
    'equal_length':      14,  # UPDATE EventLog SET attribute_id = 14  WHERE attribute_name ='equal_length'  AND attribute_id IS NULL;
    'file_created':      15,  # UPDATE EventLog SET attribute_id = 15  WHERE attribute_name ='file_created'  AND attribute_id IS NULL;
    'file_date':         16,  # UPDATE EventLog SET attribute_id = 16  WHERE attribute_name ='file_date'     AND attribute_id IS NULL;
    'layer':             17,  # UPDATE EventLog SET attribute_id = 17  WHERE attribute_name ='layer'         AND attribute_id IS NULL;
    'length':            18,  # UPDATE EventLog SET attribute_id = 18  WHERE attribute_name ='length'        AND attribute_id IS NULL;
    'length_xsheet':     19,  # UPDATE EventLog SET attribute_id = 19  WHERE attribute_name ='length_xsheet' AND attribute_id IS NULL;
    'link_type':         20,  # UPDATE EventLog SET attribute_id = 20  WHERE attribute_name ='link_type'     AND attribute_id IS NULL;
    'local_purged':      21,  # UPDATE EventLog SET attribute_id = 21  WHERE attribute_name ='local_purged'  AND attribute_id IS NULL;
    'master':            22,  # UPDATE EventLog SET attribute_id = 22  WHERE attribute_name ='master'        AND attribute_id IS NULL;
    'moved':             23,  # UPDATE EventLog SET attribute_id = 23  WHERE attribute_name ='moved'         AND attribute_id IS NULL;
    'name':              24,  # UPDATE EventLog SET attribute_id = 24  WHERE attribute_name ='name'          AND attribute_id IS NULL;
    'newest':            25,  # UPDATE EventLog SET attribute_id = 25  WHERE attribute_name ='newest'        AND attribute_id IS NULL;
    'notes':             26,  # UPDATE EventLog SET attribute_id = 26  WHERE attribute_name ='notes'         AND attribute_id IS NULL;
    'oldest':            27,  # UPDATE EventLog SET attribute_id = 27  WHERE attribute_name ='oldest'        AND attribute_id IS NULL;
    'path':              28,  # UPDATE EventLog SET attribute_id = 28  WHERE attribute_name ='path'          AND attribute_id IS NULL;
    'path_base':         29,  # UPDATE EventLog SET attribute_id = 29  WHERE attribute_name ='path_base'     AND attribute_id IS NULL;
    'path_root':         30,  # UPDATE EventLog SET attribute_id = 30  WHERE attribute_name ='path_root'     AND attribute_id IS NULL;
    'project_id':        31,  # UPDATE EventLog SET attribute_id = 31  WHERE attribute_name ='project_id'    AND attribute_id IS NULL;
    'retired':           32,  # UPDATE EventLog SET attribute_id = 32  WHERE attribute_name ='retired'       AND attribute_id IS NULL;
    'rotate':            33,  # UPDATE EventLog SET attribute_id = 33  WHERE attribute_name ='rotate'        AND attribute_id IS NULL;
    'sched_date':        34,  # UPDATE EventLog SET attribute_id = 34  WHERE attribute_name ='sched_date'    AND attribute_id IS NULL;
    'sched_unit':        35,  # UPDATE EventLog SET attribute_id = 35  WHERE attribute_name ='sched_unit'    AND attribute_id IS NULL;
    'seqname':           36,  # UPDATE EventLog SET attribute_id = 36  WHERE attribute_name ='seqname'       AND attribute_id IS NULL;
    'sequence':          37,  # UPDATE EventLog SET attribute_id = 37  WHERE attribute_name ='sequence'      AND attribute_id IS NULL;
    'sequence_id':       38,  # UPDATE EventLog SET attribute_id = 38  WHERE attribute_name ='sequence_id'   AND attribute_id IS NULL;
    'shot_id':           39,  # UPDATE EventLog SET attribute_id = 39  WHERE attribute_name ='shot_id'       AND attribute_id IS NULL;
    'shotname':          30,  # UPDATE EventLog SET attribute_id = 30  WHERE attribute_name ='shotname'      AND attribute_id IS NULL;
    'shots':             40,  # UPDATE EventLog SET attribute_id = 40  WHERE attribute_name ='shots'         AND attribute_id IS NULL;
    'size_bytes':        41,  # UPDATE EventLog SET attribute_id = 41  WHERE attribute_name ='size_bytes'    AND attribute_id IS NULL;
    'source_in':         42,  # UPDATE EventLog SET attribute_id = 42  WHERE attribute_name ='source_in'     AND attribute_id IS NULL;
    'source_out':        43,  # UPDATE EventLog SET attribute_id = 43  WHERE attribute_name ='source_out'    AND attribute_id IS NULL;
    'status':            44,  # UPDATE EventLog SET attribute_id = 44  WHERE attribute_name ='status'        AND attribute_id IS NULL;
    'step':              45,  # UPDATE EventLog SET attribute_id = 45  WHERE attribute_name ='step'          AND attribute_id IS NULL;
    'tagstr':            46,  # UPDATE EventLog SET attribute_id = 46  WHERE attribute_name ='tagstr'        AND attribute_id IS NULL;
    'tasks':             47,  # UPDATE EventLog SET attribute_id = 47  WHERE attribute_name ='tasks'         AND attribute_id IS NULL;
    'type':              48,  # UPDATE EventLog SET attribute_id = 48  WHERE attribute_name ='type'          AND attribute_id IS NULL;
    'usernames':         49,  # UPDATE EventLog SET attribute_id = 49  WHERE attribute_name ='usernames'     AND attribute_id IS NULL;
    'users':             50,  # UPDATE EventLog SET attribute_id = 50  WHERE attribute_name ='users'         AND attribute_id IS NULL;
    'description':       51,  # UPDATE EventLog SET attribute_id = 51  WHERE attribute_name ='description'   AND attribute_id IS NULL;
    'bid_days':          52,  # UPDATE EventLog SET attribute_id = 52  WHERE attribute_name ='bid_days'      AND attribute_id IS NULL;
    'remaining':         53,  # UPDATE EventLog SET attribute_id = 52  WHERE attribute_name ='remaining'     AND attribute_id IS NULL;
	'projectname':       54,  # UPDATE EventLog SET attribute_id = 54  WHERE attribute_name ='projectname'   AND attribute_id IS NULL;
	'hours':             55,  # UPDATE EventLog SET attribute_id = 55  WHERE attribute_name ='hours'         AND attribute_id IS NULL;
	'slatenames':        56,  # UPDATE EventLog SET attribute_id = 56  WHERE attribute_name ='slatenames'    AND attribute_id IS NULL;
	'closed':            57,  # UPDATE EventLog SET attribute_id = 57  WHERE attribute_name ='closed'        AND attribute_id IS NULL;
	'task_id':           58,  # UPDATE EventLog SET attribute_id = 58  WHERE attribute_name ='task_id'       AND attribute_id IS NULL;
	'status_changed':    59,  # UPDATE EventLog SET attribute_id = 59  WHERE attribute_name ='status_changed'AND attribute_id IS NULL;
	'user_id':           60,  # UPDATE EventLog SET attribute_id = 60  WHERE attribute_name ='user_id'       AND attribute_id IS NULL;
	'scenename':         61,  # UPDATE EventLog SET attribute_id = 61  WHERE attribute_name ='scenename'     AND attribute_id IS NULL;
	'link_code':         62,  # UPDATE EventLog SET attribute_id = 62  WHERE attribute_name ='link_code'     AND attribute_id IS NULL;
	'taskgroup_id':      63,  # UPDATE EventLog SET attribute_id = 63  WHERE attribute_name ='taskgroup_id'  AND attribute_id IS NULL;
	'qshot_type':        64,  # UPDATE EventLog SET attribute_id = 64  WHERE attribute_name ='qshot_type'    AND attribute_id IS NULL;
	'scene_id':          65,  # UPDATE EventLog SET attribute_id = 65  WHERE attribute_name ='scene_id'      AND attribute_id IS NULL;
	'linked_entity_type':66,  # UPDATE EventLog SET attribute_id = 66  WHERE attribute_name ='linked_entity_type' AND attribute_id IS NULL;
	'subject':           67,  # UPDATE EventLog SET attribute_id = 67  WHERE attribute_name ='subject'       AND attribute_id IS NULL;
	'taskwork_id':       68,  # UPDATE EventLog SET attribute_id = 68  WHERE attribute_name ='taskwork_id'   AND attribute_id IS NULL;
	'comment':		     69,  # UPDATE EventLog SET attribute_id = 69  WHERE attribute_name ='comment'       AND attribute_id IS NULL;
	'_filetypes':        70,  # UPDATE EventLog SET attribute_id = 70  WHERE attribute_name ='_filetypes'    AND attribute_id IS NULL;
	'ignore':			 71,  # UPDATE EventLog SET attribute_id = 71  WHERE attribute_name ='ignore'        AND attribute_id IS NULL;
	'asset_type':		 72,  # UPDATE EventLog SET attribute_id = 72  WHERE attribute_name ='asset_type'    AND attribute_id IS NULL;
}

"""
"""
