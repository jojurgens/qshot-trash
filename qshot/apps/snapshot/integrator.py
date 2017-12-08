import pprint
import qshot.apps.snapshot as snap
from qshot.apps.snapshot.screengrab import screengrab


def pyblish_snapshot(integrator, context, instance):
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

	image = screengrab()

	import qpublish, qcache
	metadata = {
	    'publish': True,
	    'qpublish_version': qpublish.__version__,
	    'qpublish_path':    qpublish.__file__,
	    'qcache_version':   qcache.__version__,
	    'qcache_path':      qcache.__file__,
	    'qube_cache_job':   getattr(qpublish, 'QUBE_CACHE_JOB', None),
	    'publish_result':   results
	    }

	ARGS = dict(sourcefile = context.data['current_file'],
	            extra_files = instance_data.get('publish_files'),
	            message = 'Publish',
	            save_file = False,
	            dialog=False,
	            screengrab_tempfile = image,
	            metadata = metadata
	            )
	snapper = snap.SnapShot(**ARGS)
	snapper.dialog = None
	snapper.create_snapshot('Publish', image)