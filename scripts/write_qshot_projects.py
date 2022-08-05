# -*- coding: utf-8-*-
from __future__ import print_function


import os, sys, time
import socket
import datetime as dt
import pprint
from qshot.qsix import unicode
from qshot.qsix import long
tm = time.time()

sys.path.insert(1, os.path.dirname(os.path.dirname(__file__)))

import qshot
from qshot import Path
from qshot.sql.model import Project
from qshot.api import _fnd
from qshot.api.project import ProjectProperties
import _qshot_bootstrap

if qshot.database_config().test_db:
	raise RuntimeError('Currently using test database')


MASTER_CACHE_FILE = r'S:\pipeline\qscripts\studio\studio-master\studio\qshot_projects.py'

NO_PROJECT = dict((k, '') for k in Project._cache_columns)
NO_PROJECT.update({
		'code': 'NO_PROJECT',
		'name': 'NO_PROJECT',
		'id': -1,
		'technique': 'NO_PROJECT',
		#'properties': {},
		'project_type': '3d'
	})
PROJECTS = {
	'NO_PROJECT': NO_PROJECT}

def run(filepath=MASTER_CACHE_FILE):
	db_projects = _fnd('Project', [['year', 'larger', 2018]])

	for prj in db_projects:
		PROJECTS[str(prj['code'])] = entry = {}
		for k in Project._cache_columns:
			v = prj[k]
			if isinstance(v, unicode):
				try:
					v = str(v)
				except UnicodeEncodeError:
					#try:
					#	v = v.decode("cp1252").encode("utf8")
					#except Exception as err:
					#	pass
					pass
				if '\\' in v:
					v = v.replace('\\', '/')
			elif isinstance(v, long):
				v = int(v)
			entry[k] = v

		if entry['_thumbnail']:
			thumb = entry['_thumbnail'].replace('Path', '')
			thumb = qshot.thumbnail.extract_thumbnail(entry)
			entry.pop('_thumbnail')
			entry['thumbnail'] = thumb['thumbnail_path']
		else:
			entry['thumbnail'] = ''
			entry.pop('_thumbnail')

	datastr = pprint.pformat(PROJECTS)
	datastr = datastr.replace('"$', '').replace('$"', '')
	# make sure this is importable
	test = eval(datastr)

	from qshot import PACKAGE_ROOT, Path
	text = u'\n'.join([
		'# -*- coding: utf-8-*-',
		'# Qshot %s' % qshot.__version__,
		'# %s on %s' % (os.getenv('USERNAME', os.getenv('USER')),
						socket.gethostname()),
		'# %s' % dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S'),
		'',
		u'PROJECTS = %s' % datastr])

	text += r"""

if __name__=='__main__':
    import sys
    sys.path.append(r'C:\qvisten_pipeline\qshot\qshot-master\scripts')
    import write_qshot_projects
    write_qshot_projects.run(__file__.replace('.pyc', '.py'))

    print('\n')
    for prj in sorted(PROJECTS):
        print('\n'+prj)
        for k, v in PROJECTS[prj].items():
            print(u'    {:.<15}{}'.format(k, v))"""

	#Path(r'C:\qvisten_pipeline\_qshot_projects.py').write(text)

	Path(filepath).write(text)
	if filepath==MASTER_CACHE_FILE:
		Path(r'S:\pipeline\qscripts\studio\studio-dev\studio\qshot_projects.py').write(text)

	print("Saved '{}' in {:.02f} seconds".format(filepath, time.time()-tm))

if __name__=='__main__':
	run()
