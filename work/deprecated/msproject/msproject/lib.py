from __future__ import print_function
__all__ = ['ConnectionError', 'ActiveDocumentError', 'connect',
           'pytime_to_datetime', 'day2sec']
import time
import traceback
import pythoncom
import win32com.client

import qshot.loggers as _loggers
_LOGNAME = _loggers.getLogName(__file__)
LOG = _loggers.getLogger(_LOGNAME)

class ConnectionError(Exception):
	"""Failed to connect to MS Project"""
	pass

class ActiveDocumentError(Exception):
	"""Could not find an active document in MS Project"""
	pass

def connect(verbosity=3, start_time=None):
	"""
	Connect to MsProject, using ``win32com``.
	Returns the MsProject application as ``<COMObject MSProject.Application>``,
	and the currently active project file (``application.ActiveProject``) as
	``<COMObject <unknown>>``
	"""
	tm = time.time()
	LOG.debug('Connect to MsProject', verbosity, start_time, -2)
	try:
		application = win32com.client.Dispatch('MSProject.Application')
	except Exception as err:
		raise ConnectionError('Could not connect to Project application - ' + repr(err))
	try:
		active_project = application.ActiveProject
	except Exception as err:
		msg = ('\nCould not find any active Project document. Usually, this'
		       '\nmeans that either no document is loaded in Project, or a'
		       '\ndialog box is currently open in it.'
		       '\nPlease make sure that you have loaded am mpp file, and that'
		       '\nProject isnt busy doing something else')
		print(msg)
		raise ActiveDocumentError('Could not find any active Project document - ' + repr(err))
	#_log('', 1, 'Connected to MsProject', verbosity, start_time, -2)
	LOG.debug('Connected in {0:.2f} seconds'.format(time.time()-tm))
	return application, active_project


def pytime_to_datetime(value):
	"""
	The pywin32 extensions package includes an external PyTime type to
	handle time values coming back from COM objects. It was built before the
	Python standard library had the datetime types. If your datetime value
	is "sane" (ie is anywhere between 1970 and 2038) you can use the
	datetime's .from_timestamp constructor method. If not, you'll have to
	use PyTime's individual properties to construct the datetime object.

	http://timgolden.me.uk/python/win32_how_do_i/use-a-pytime-value.html

	This function can be called on all values. It wil silently return the
	original value if it is *not* a PyTime instance, so type checking is not
	necessary.
	"""
	if 'PyTime' in repr(value):
		#value = dt.datetime.strptime(str(value), self.date_format)
		value = dt.datetime.fromtimestamp(int(value))
	return value


def day2sec(v, hours_per_day=8):
	return v * hours_per_day * 60


def _log(prefix, level, text, verbosity, start_time=0, stack=-2):
	tb = traceback.extract_stack()
	line = tb[stack][1]

	if level <= verbosity:
		if start_time:
			print('[{0}] {1:>3}  {2:>5}: {3}'\
			      .format(prefix, tb[-3][1], round(time.time()-start_time, 2), text))
		else:
			print('[%s] %s' % (prefix, text))


def _log_dict(level, data, verbosity):
	if level <= verbosity:
		print('-'*100)
		for k in sorted(data.keys()):
			_log('', 2, '{0:>16} - {1}'.format(k, data[k]), verbosity)
		print('-'*100)