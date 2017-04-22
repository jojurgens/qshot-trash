import datetime as dt
import qshot.entities.qube.page._testdata as _testdata

def load(*args, **kwargs):
	for i, d in enumerate(_testdata.DATA):
		for k,v in d.items():
			if isinstance(v, (int, long)):
				d[k] = str(v)
			elif isinstance(v, (float)):
				d[k] = str(round(v, 2))
			elif isinstance(v, (dt.datetime, dt.timedelta)):
				d[k] = str(v).split('.')[0]

		d.update({'id': str(i),
		          ' ': '',
		          'entity/type': '%s: %s (%s)' % (d['project'],d['shot'],d['type']),
		          'created_at': None,
		          'entity_type': 'Qube',
		          'code': '%s/%s' % (d['job_name'], d['work_name'])})
	return _testdata.DATA