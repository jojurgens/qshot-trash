
_RUN_IN_SUBPROCESS = False

COMMAND_FLAGS = {
	'sabeltann2': (
		'cache',
		'assetsim',
		'groom',
		#'assets',
		'stichGroom',
		'stichAssetsim',
		'runup',
		#'args'
	),
	'default':  (
	   'cache',
	   'cacherender',
	   'groomexport',
	   'clothsim',
	   'hairsim',
	   'wrap',
	   'slaprender',
	   'runup',
   )
}

PACKAGES = [
	'studio', 'qcache', 'qudini', 'qsd', 'qhda', 'qpublish'
]