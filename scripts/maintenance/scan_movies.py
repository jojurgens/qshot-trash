import sys
import os, sys, imp, time
import datetime as dt

if __name__=='__main__':
	import _init
	_init.init(print_=True, called_from=__file__)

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
		else:
			steps = ['layout', 'block', 'anim', 'outout_cache', 'render', 'comp']

		api.movie.scan_movies(projectname, steps)
		MOVIES = Movie.query().filter(or_(Movie._info==None,
	                                    Movie.info_date==None,
	                                    Movie.info_date < Movie.file_date),
	                                Movie.projectname==projectname).all()

	else:
		tm = time.time()
		#api.movie.scan_movies('kutoppen', ['layout', 'block', 'anim', 'outout_cache', 'render', 'comp'])
		api.movie.scan_movies('sabeltann',  ['layout', 'block', 'anim', 'output_cache', 'render', 'comp'])
		api.movie.scan_movies('kardemomme_pitch', ['layout', 'block', 'anim', 'output_cache', 'render', 'comp'])

		MOVIES = Movie.query().filter(or_(Movie._info==None,
	                                      Movie._info=='',
		                                  Movie.info_date==None,
	                                      Movie.info_date < Movie.file_date),
		                              Movie.projectname.in_(['sabeltann', 'kardemomme_pitch'])).all()

		api.movie.set_movie_info(MOVIES, clear=True)

		print ('\n%s\n%s (%s)\n%s\nFinished in %s seconds. Sleeping for 30 minutes'
	           % ('='*50, sys.executable, __file__, dt.datetime.now().strftime('%A %d %b, %H:%M:%S'),
	              round(time.time()-tm, 2)))
		del MOVIES
		from qshot.sql.helpers import replace_sessions
		replace_sessions()
		import time
		time.sleep(60*1)

