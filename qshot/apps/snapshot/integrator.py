import sys
import pprint
import logging
LOG = logging.getLogger(__name__)
import qshot.apps.snapshot as snap
from qshot.apps.snapshot.screengrab import screengrab


def pyblish_snapshot(integrator, context, instance):
	try:
		_do_it(integrator, context, instance)
	except Exception as err:
		LOG.critical(repr(err))
		import qscripts
		qscripts.REPORTER.report_error()
		raise type(err), err, sys.exc_info()[2]

def _do_it(integrator, context, instance):
	import qpublish, qcache

	LOG.info('qshot pyblish_snapshot start')
	context_data = context.data
	instance_data = instance._data.copy()
	results  = {}
	for res in context_data['results']:
		results[res['plugin'].__name__] =  res['success']
##		for k,v in res.items():
##			if k in ('class','plugin'):
##				entry[k] = v.__name__
##			elif k in ('records','duration','asset'):
##				continue
##			else:
##				entry[k] = v

	LOG.debug('start screengrab (%s)' % qshot.apps.snapshot.screengrab)
	image = qshot.apps.snapshot.screengrab.screengrab()
	LOG.debug('end screengrab: %s' % image)

	LOG.debug('end screengrab: %s' % image)

	message = 'Publish'
	try:
		import qpublish.qpublish as qpublish
		if qpublish.USER_MESSAGE:
			message = u'Publish: %s' % qpublish.USER_MESSAGE
		LOG.debug('imported qpublish from %s' % qpublish)
	except Exception as err:
		LOG.error(repr(err))

	metadata = {
	    'publish': True,
	    'qpublish_version': getattr(qpublish, '__version__', None),
	    'qpublish_path':    qpublish.__file__,
	    'qcache_version':   getattr(qcache, '__version__', None),
	    'qcache_path':      qcache.__file__,
	    'qube_cache_job':   getattr(qpublish, 'QUBE_CACHE_JOB', None),
	    'publish_result':   results
	    }

	ARGS = dict(sourcefile = context.data['current_file'],
	            extra_files = instance_data.get('publish_files'),
	            message = message,
	            save_file = False,
	            dialog=False,
	            screengrab_tempfile = image,
	            metadata = metadata
	            )
	LOG.debug('Start snapshot (%s)' % snap)
	snapper = snap.SnapShot(**ARGS)
	#snapper.dialog = None
	#snapper.create_snapshot('Publish', message)

	LOG.info('qshot pyblish_snapshot done')