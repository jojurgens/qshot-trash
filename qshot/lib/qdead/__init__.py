import os

__title__ = 'QDead'
__version__ = '1.0.1-beta1'
__description__ = ''
__packagedir__ = os.path.dirname(os.path.realpath(__file__))
__basedir__ = os.path.dirname(__packagedir__)

import sys as _sys
from .bootstrap import LOG_MESSAGES, LOG_MESSAGE_COLUMNS, QDEAD_LOGGER as LOG

EXTRA_INFO_NAMES = ['project', 'seq', 'shot', 'version', 'step',
                    'layer', 'shot_id', 'version_id', 'task_id', 'cloudscale']


# Note: on the Deadline job object, this is called JobExtraInfo0 etc,
# while in MongoDb, it's Ex0 etc. You may find this constant inconsistency
# in how Mongo columns are named incrediby annoying, but just imagine how
# many tens of thousands of dollars we save every year by not having to store
# those extra bytes
EXTRA_INFO_COLUMNS = {}
for _i, _x in enumerate(EXTRA_INFO_NAMES):
    EXTRA_INFO_COLUMNS[_x] = str(_i)


CONNECTION = None
def deadline_connect(refresh=False):
	global CONNECTION
	if CONNECTION is None or refresh:
		try:
			import Deadline.DeadlineConnect
		except ImportError:
			_sys.path.append(r'\\qfile02\repository\api\python')
			import Deadline.DeadlineConnect
		from Deadline.DeadlineConnect import DeadlineCon as Connect
		CONNECTION = Connect('deadline.qvisten.no', 8082)
	return CONNECTION

def update_job(job):
	LOG.info('Update job %s/%s' % (job['_id'], job['Props']['Name']))
	dead = deadline_connect()
	result = dead.Jobs.SaveJob(job)
	if result != 'Success':
		# Deadline's api doesn't raise exceptions - like any other
		# half competent api - it just returns the error as a string.
		raise RuntimeError(result)
	return result
