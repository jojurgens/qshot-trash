##from qshot.sql.model import Project
##projects = Project.query().all()
##for p in projects:
##	for k in ('path_root', 'path_online', 'path_movie', 'path_thumbnail_source'):
##		if p[k] and 'Q:/archive' in p[k]:
##			p[k] = p[k].replace('Q:/archive','R:')
##p.commit()

from qshot.sql.model import Project
from qshot.lib.qpath import Path
projects = Project.query().order_by(Project.path_root).all()
for p in projects:
	for k in ('path_root', 'path_online', 'path_movie', 'path_thumbnail_source'):
		if p[k] and not Path(p[k]).exists():
			print p.code, p[k]
