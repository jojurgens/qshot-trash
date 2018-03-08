import sys
import os, sys, imp, time
import datetime as dt

print ('\n%s - %s\nUser: %s, %s\n\n'
       % (sys.executable, __file__,
          os.getenv('USERNAME', os.getenv('USER')),
          dt.datetime.now().strftime('%A %d %b, %H:%M:%S')))

def add_to_syspath(print_=False):
	from os.path import dirname
	import imp;
	qshotdir = dirname(dirname(dirname(__file__)))+'/qshot'
	module = imp.load_module('startup', *imp.find_module('startup', [qshotdir]))
	module.startup()
	return module

if __name__=='__main__':
	add_to_syspath()


from qshot.sql.model import Movie, or_
from qshot import api
# kutoppen layout,block,anim,outout_cache,render,comp
# solan3 shoot,denoise,cleanup,comp

if __name__=='__main__':
	# huh, movie.py broke on Carl's machine if Rollbar enabled
	## qshot.attach_rollbar()

	if len(sys.argv)>1:
		projectname = sys.argv[1]
		if len(sys.argv)>2:
			steps = sys.argv[2].split(',')
##		if 'solan' in projectname or 'solan' in projectname:
##			_batch_update_solan()
##			MOVIES = Movie.find(Movie._info==None,
##			                  or_(Movie.info_date==None,
##			                      Movie.info_date < Movie.file_date),
##			                  Movie.projectname=='solan2')
##		else:
		api.movie.scan_movies(projectname, steps)
		MOVIES = Movie.query().filter(or_(Movie._info==None,
	                                    Movie.info_date==None,
	                                    Movie.info_date < Movie.file_date),
	                                Movie.projectname==projectname).all()

	else:
		while 1:
			tm = time.time()
			print '\nScanning Solan, Kutoppen, Pode'
			api.movie.scan_movies('solan3', ['shoot', 'denoise', 'cleanup', 'comp'])
			api.movie.scan_movies('kutoppen', ['layout', 'block', 'anim', 'outout_cache', 'render', 'comp'])
			#api.movie.scan_movies('sabeltann', ['layout', 'block', 'anim', 'outout_cache', 'render', 'comp'])
			#api.movie.scan_movies('pode', ['layout', 'block', 'anim', 'outout_cache', 'render', 'comp'])

			MOVIES = Movie.query().filter(or_(Movie._info==None,
			                                  Movie.info_date==None,
			                                  Movie.info_date < Movie.file_date),
				                        Movie.projectname.in_(['pode', 'kutoppen', 'pode'])).all()

			api.movie.set_movie_info(MOVIES)

			print ('\n%s\n%s (%s)\n%s\nFinished in %s seconds. Sleeping for 30 minutes'
			       % ('='*50, sys.executable, __file__, dt.datetime.now().strftime('%A %d %b, %H:%M:%S'),
			          round(time.time()-tm, 2)))
			del MOVIES
			from qshot.sql.helpers import replace_sessions
			replace_sessions()
			import time
			time.sleep(60*1)
