from __future__ import print_function as _prnt
import sys
import os, sys, imp, time
import datetime as dt

if __name__=='__main__':
	print(' '.join(sys.argv))
	import _init
	_init.init(print_=True, called_from=__file__)

from qshot.sql.model import Movie, or_
from qshot import api
import qshot.sql.helpers as sqh

def run(projectname):
	tm = time.time()
	steps = prj.get_steps('Shot', playable=True)
	if 'animatic' in steps:
		steps.pop(steps.index('animatic'))

	print('='*80)
	print('Scan %s (%s)' % (prj.code, ', '.join(steps)))
	api.movie.scan_movies(prj.code, steps, print_=True)

	MOVIES = Movie.query().filter(or_(Movie._info==None,
		                              Movie._info=='',
		                              Movie.info_date==None,
		                              Movie.info_date < Movie.file_date),
		                          Movie.project_id==prj.id).all()

	api.movie.set_movie_info(MOVIES, clear=True)

	print ('\n{sep}\npython {script} {projectname}\nFinished in {seconds} seconds, {date}'
               .format(sep= '.'*100,
                       py_exe = sys.executable,
                       script = __file__,
                       projectname = prj.code,
                       date = dt.datetime.now().strftime('%A %d %b, %H:%M:%S'),
                       seconds = round(time.time()-tm, 2)))



if __name__=='__main__':
	# huh, movie.py broke on Carl's machine if Rollbar enabled
	## qshot.attach_rollbar()

	if len(sys.argv)>1:
		projectname = sys.argv[1]
		run(projectname)

	else:
		tm_total = time.time()
		projects = api.find('Project', status='Active')
		for prj in projects:
			run(prj.code)
			sqh.replace_sessions()
		print('Updated {} projects in {:.2f} seconds'.format(len(projects), time.time()-tm_total))