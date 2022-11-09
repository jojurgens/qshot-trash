import sys
import socket
import logging

WHAT = 'post_job_script'
logging.basicConfig(stream=sys.stdout,
					level='DEBUG',
					format=WHAT +  " - %(message)s  --  (%(pathname)s, line %(lineno)s)")
LOG = logging.getLogger(__name__)

try:
	qdead_root = r'\\qfile02\repository\custom\qdead'
	if '-dev' in __file__:
		qdead_root += '-dev'
	if qdead_root not in sys.path:
		sys.path.insert(1, qdead_root)
		
	from qdead import helpers
	from qdead.api import qapi_rest 
	if sys.version_info.major==3:
		from importlib import reload
	reload(helpers)
	reload(qapi_rest)
	
except Exception as err:
	print('Importing qapi_rest failed')
	print(repr(err))
	qapi_rest = None

def getPluginData(job):	
	pluginData = {}
	pluginKeys = job.GetJobPluginInfoKeys()
	for key in pluginKeys:
		value = job.GetJobPluginInfoKeyValue(key) # Couldn't think of a more convoluted method name now, could you? Wanker
		if value=='True':
			value = True
		elif value=='False':
			value = False
		elif all([x.isdigit() for x in str(value)]):
			value = int(value)
		pluginData[key] = value
	return pluginData


def submit_request(WHAT, endpoint, job):	
	print('DEADLINE YOU TRASH BUNNY')
	if job.JobPlugin.lower()=='qshot':
		LOG.warn('This is a Qshot job. Aborting %s...' % WHAT)
		return
	
	pluginData = getPluginData(job)
		
	try:
		result = qapi_rest.request(
			endpoint = endpoint, 
			args = {'event': WHAT, 'job_id': job.ID},
			qapi_url = pluginData.get('animpublish.qapi_url')
		)
		helpers.print_result(WHAT, '    ', result)
	except Exception as err:
		print(repr(err))