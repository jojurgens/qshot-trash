import sys
import os, sys, imp

from os.path import dirname
def add_to_syspath(print_=False):
	import imp;
	qshotdir = dirname(dirname(__file__))+'/qshot'
	module = imp.load_module('startup', *imp.find_module('startup', [qshotdir]))
	module.startup()
	return module

add_to_syspath()


from qshot.sql.model import Movie, or_
from qshot import api
# kutoppen layout,block,anim,outout_cache,render,comp
# solan3 shoot,denoise,cleanup,comp

if __name__=='__main__':
	#if 'qshot-dev' in __file__:
	#	find_outdated_movies('solan2', 'comp')
	#if 'qshot-dev' not in __file__:

	# huh, movie.py broke on Carl's machine if Rollbar enabled
	## qshot.attach_rollbar()

	if len(sys.argv)>1:
		projectname = sys.argv[1]
		if len(sys.argv)>2:
			steps = sys.argv[2].split(',')
##		if 'solan' in projectname or 'solan' in projectname:
##			_batch_update_solan()
##			movs = Movie.find(Movie._info==None,
##			                  or_(Movie.info_date==None,
##			                      Movie.info_date < Movie.file_date),
##			                  Movie.projectname=='solan2')
##		else:
		api.movie.scan_movies(projectname, steps)
		movs = Movie.query().filter(or_(Movie._info==None,
	                                    Movie.info_date==None,
	                                    Movie.info_date < Movie.file_date),
	                                Movie.projectname==projectname).all()
		
	else:
		api.movie.scan_movies('solan3', ['shoot', 'denoise', 'cleanup', 'comp'])
		api.movie.scan_movies('kutoppen', ['layout', 'block', 'anim', 'outout_cache', 'render', 'comp'])
		api.movie.scan_movies('sabeltann', ['layout', 'block', 'anim', 'outout_cache', 'render', 'comp'])
		api.movie.scan_movies('pode', ['layout', 'block', 'anim', 'outout_cache', 'render', 'comp'])
		
		movs = Movie.query().filter(or_(Movie._info==None,
	                                    Movie.info_date==None,
	                                    Movie.info_date < Movie.file_date),
	                                Movie.projectname.in_(['pode', 'kutoppen', 'pode'])).all()

	api.movie.set_movie_info(movs)
	print 'Done'

	import time
	time.sleep(1)
