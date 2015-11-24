import os, sys

USERNAME = os.getenv('USERNAME', os.getenv('USER'))
DEV = USERNAME == 'jo'
LOG_LEVEL = 666


def catch_errors(error_message=''):
	"""Decorator for cathing errors. Takes an optional error message to display"""
	def real_decorator(function):
		def wrapper(*args, **kwargs):
			try:
				res = function(*args, **kwargs)
			except Exception as e:
				if error_message:
					print '%s\nCAUGHT ERROR: %s\nOriginal error: %s\n%s' \
					      % (('.'*80), error_message, repr(e), ('.'*80))
				else:
					print '%s\nCAUGHT ERROR: %s\n%s' % repr(e, ('.'*80))
				if DEV:
					# dont catch Exceptions when dev. We catch everything
					# in the release version, to ensure that Nuke actually starts.
					# re-raise the original exception:
					raise type(e), e, sys.exc_info()[2]
				return
			return res
		return wrapper
	return real_decorator


class _DummyNuke(object):
	_addOnScriptLoad = []
	_pluginAddPath = []

	def addOnScriptLoad(self, x):
		self._addOnScriptLoad.append(x)

	def pluginAddPath(self, x):
		self._pluginAddPath.append(x)

_dummy_nuke = _DummyNuke()


def wing():
	if DEV:
		'''Set up WingIDE as Python debugger'''
		import os, sys
		if os.path.exists(r'C:\Program Files (x86)\Wing IDE 5.1'):
			sys.path.append(r'C:\Program Files (x86)\Wing IDE 5.1')
		else:
			sys.path.append(r'C:\Program Files (x86)\Wing IDE 5.0')
		try:
			import wingdbstub
			wingdbstub.kEmbedded = 1

			Ensure = wingdbstub.Ensure
			Ensure()
			print "Wing'a Ding Ding", __file__
		except Exception as err:
			print 'Connecting to WingIde failed:'
			print repr(err)




# deprecated stuff from init.py
##def _print_globals():
##	import pprint
##	LOC = {}
##	for k, v in locals().copy().items():
##		if not k.startswith('__') and k not in ('LOC','k','v','os','__name__','__package__',
##		                                        '_set_qscripts_paths','__doc__','__builtins__'):
##			LOC[k] = v
##	print pprint.pformat(LOC)
##if LOG_LEVEL>1:
##	_print_globals()

##nuke._scriptload_events = {}
##def onScriptLoad():
##	for key, event_func in nuke._scriptload_events.items():
##		try:
##			print 'Execute onScriptLoad event callback for %s' % key
##			event_func()
##		except:
##			print 'Failed onScriptLoad event callback for %s' % key
##
##nuke.addOnScriptLoad(onScriptLoad)


##@catch_errors
##def _add_py27_paths():
##	if sys.path[0] != r'C:\qvisten_pipeline\qshot\py27':
##		sys.path.insert(0, r'C:\qvisten_pipeline\qshot\py27')
##		import MySQLdb
##
##try:
##	_add_py27_paths()
##except Exception as err:
##	print 'Adding Python paths failed'
##	print repr(err)



##try: # S:\pipeline\qscripts\qScripts_beta\qscripts\apps\nuke\callbacks.py
##	import callbacks
##	callbacks.install()
##except Exception as e:
##	if DEV:
##		raise type(e), e, sys.exc_info()[2]
##	print 'Installing callbacks failed'
##	print repr(e)