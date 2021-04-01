# -*- coding: utf-8-*-

from __future__ import print_function
import os, sys, time
import socket
import datetime as dt
import pprint
tm = time.time()

sys.path.insert(1, os.path.dirname(os.path.dirname(__file__)))

import qshot
from qshot import Path
from qshot.sql.model import Project
from qshot.api import _fnd
from qshot.api.project import ProjectProperties
import _qshot_bootstrap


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

if __name__=='__main__':
	db_projects = _fnd('Project', [['year', 'larger', 2018]])

	for prj in db_projects:
		PROJECTS[str(prj['code'])] = entry = {}
		for k in Project._cache_columns:
			v = prj[k]
			if isinstance(v, unicode):
				try:
					v = str(v)
				except UnicodeEncodeError:
					pass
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
		u'PROJECTS = %s' % datastr,
		"""\n\nif __name__=='__main__':
    for prj in sorted(PROJECTS):
        print('\\n'+prj)
        for k, v in PROJECTS[prj].items():
            print(u'    {:.<15}{}'.format(k, v))"""])

	#Path(r'C:\qvisten_pipeline\_qshot_projects.py').write(text)
	Path(r'S:\pipeline\qscripts\studio\studio-master\studio\qshot_projects.py').write(text)
	Path(r'S:\pipeline\qscripts\studio\studio-dev\studio\qshot_projects.py').write(text)

	print('Saved _qshot_projects.py in {:.05f}'.format(time.time()-tm))