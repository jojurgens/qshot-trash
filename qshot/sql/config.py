TABLES_JOIN = {}
"""Populated by qshot.sql.helpers.setup_many_to_many()"""

FLASK_SQA_HACK = False

EXCEPTION_CALLBACK = None
"""Very hacky way of showing sessions errors in Qshot gui.
This is set to a callable by Qshot's gui."""

EVENTLOG_RAW_INSERTS = 'dev' in __file__
"""Experimental: Use raw SQL inserts for EventLog records, rather than SqlAlchemy commmit.
This ought to be a lot faster when dealin with lots of records."""

EVENTLOG_RAW_INSERTS = 'dev' in __file__
"""Experimental: Use raw SQL inserts for EventLog records, rather than SqlAlchemy commmit.
This ought to be a lot faster when dealin with lots of records."""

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

    'BaseRole':            51,
    'Skattefunn':          52,
}


ATTRIBUTE_KEYS = {
    'asset_id':           1,
    'assets':             2,
    'audio':              3,
    'audio_offset':       4,
    'author':             5,
    'code':               6,
    'content':            7,
    'cut_duration':       8,
    'cut_in':             9,
    'cut_out':           10,
    'days':              11,
    'edit_in':           12,
    'edit_out':          13,
    'equal_length':      14,
    'file_created':      15,
    'file_date':         16,
    'layer':             17,
    'length':            18,
    'length_xsheet':     19,
    'link_type':         20,
    'local_purged':      21,
    'master':            22,
    'moved':             23,
    'name':              24,
    'newest':            25,
    'notes':             26,
    'oldest':            27,
    'path':              28,
    'path_base':         29,
    'path_root':         30,
    'project_id':        31,
    'retired':           32,
    'rotate':            33,
    'sched_date':        34,
    'sched_unit':        35,
    'seqname':           36,
    'sequence':          37,
    'sequence_id':       38,
    'shot_id':           39,
    'shots':             40,
    'size_bytes':        41,
    'source_in':         42,
    'source_out':        43,
    'status':            44,
    'step':              45,
    'tagstr':            46,
    'tasks':             47,
    'type':              48,
    'usernames':         49,
    'users':             50,
	'movie_date':        51,
	'shot_id':           52,
	'size':              53,
    'shotname':          54,
}