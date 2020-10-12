from __future__ import print_function as _prnt
import sys
import os, sys, imp, time
import datetime as dt

if __name__=='__main__':
	print(' '.join(sys.argv))
	import _init
	_init.init(print_=True, called_from=__file__)

from qshot.sql.model import Project, Movie, or_
from qshot import api
import qshot.sql.helpers as sqh
import qshot.config.tasks.step

def run(project):
	tm = time.time()
	if not isinstance(project, (Project, api.ProjectEntity)):
		project = api.resolve('Project', project)

	steps = qshot.config.tasks.step.get_steps('Shot', project, playable=True)

	print('='*80)
	print('Scan %s (%s)' % (project.code, ', '.join(steps)))
	api.movie.scan_movies(project.code, steps, print_=True)

	MOVIES = Movie.query().filter(or_(Movie._info==None,
		                              Movie._info=='',
		                              Movie.info_date==None,
		                              Movie.info_date < Movie.file_date),
		                          Movie.project_id==project.id).all()

	api.movie.set_movie_info(MOVIES, clear=True)

	print ('\n{sep}\npython {script} {project}\nFinished in {seconds} seconds, {date}'
               .format(sep= '.'*100,
                       py_exe = sys.executable,
                       script = __file__,
                       project = project.code,
                       date = dt.datetime.now().strftime('%A %d %b, %H:%M:%S'),
                       seconds = round(time.time()-tm, 2)))



if __name__=='__main__':
	# huh, movie.py broke on Carl's machine if Rollbar enabled
	## qshot.attach_rollbar()

	if len(sys.argv)>1 and sys.argv[1]=='others':
		tm_total = time.time()
		projects = api._fnd('Project', [['code', 'is_not', ['kutoppen2', 'knutsen2', 'kardemommeby']],
										['status', 'is', 'Active']])
		for project in projects:
			run(project)
			sqh.replace_sessions()
		print('Updated {} projects in {:.2f} seconds'.format(len(projects), time.time()-tm_total))


	elif len(sys.argv)>1:
		project = sys.argv[1]
		run(project)

	else:
		tm_total = time.time()
		projects = api._fnd('Project', [['code', 'is_not', ['kutoppen2', 'knutsen2', 'sabeltann']],
										['status', 'is', 'Active']])
		for project in projects:
			run(project)
			sqh.replace_sessions()
		print('Updated {} projects in {:.2f} seconds'.format(len(projects), time.time()-tm_total))