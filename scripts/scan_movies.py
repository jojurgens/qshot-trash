import sys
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
##			movs2 = find('Movie', [['info', 'is', None],
##			                           ['info_date', 'smaller', Movie.file_date],
##			                           )
##	else:
##		#_batch_update_solan()
##		scan_movies()
##		#print 'Set info on %i movies' % len(movs)
##		movs = Movie.find(Movie.projectname==projectname,
##		                  or_(Movie.info_date==None,
##			                  Movie.info_date < Movie.file_date))

	api.movie.set_movie_info(movs)
	print 'Done'

	import time
	time.sleep(1)
