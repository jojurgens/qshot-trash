# ------------------------------------------------------------------------------
# set sys.path
import os, imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)

# ------------------------------------------------------------------------------

from qshot import Path
from qshot.sql.model import Shot, Movie
from qshot.api._base import resolve
from qshot.programs.dragon.paths import get_paths


def create_if(entity, step='', moviefile='', commit=True):
	if not step or not moviefile:
		raise ValueError('not step or not moviefile')

	entity = resolve(entity['entity_type'], entity)
	moviefile = Path(moviefile).fslash
	movie = None

	for m in entity.movies:
		if m.step==step and m.path_base==moviefile:
			movie = m
			break

	if not movie:
		movie = Movie('q009.0_s001.0_comp',
		              step = 'comp',
		              link_type = entity.entity_type,
		              path_base = moviefile,
		              project = entity.project)
		movie.add_to_session()
		movie.NEW = True
		if entity.entity_type=='Sequence':
			movie.sequence = entity
		elif entity.entity_type=='Shot':
			movie.shot = entity
	else:
		movie.NEW = False


	if commit:
		movie.commit()
	return movie

#	movie.date = moviefile.modified().datetime,
#	movie.size = moviefile.size_kb()

if __name__=='__main__':
	shots = Shot.find(Shot.projectname=='solan2', Shot.seqname=='q002.0')
	MOVIES = []
	for s in shots:
		takepaths = get_paths(s)
		animatic_path = 'C:/qvisten/solan2/editorial/sequences/%s/shots/animatic/%s_animatic_v001.mov' % (s.seqname, s.code)
		comp_path = 'C:/qvisten/solan2/editorial/sequences/%s/shots/comp/%s_comp.mov' % (s.seqname, s.code)
		MOVIES.append(create_if(s, 'animatic', animatic_path))
		MOVIES.append(create_if(s, 'comp', comp_path))
	MOVIES