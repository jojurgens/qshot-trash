#!/usr/bin/python
import os, sys
import datetime as dt
import socket
import time
import json
import logging

try:
	# Py3
	_PY3 = True
	from urllib.request import Request, urlopen
	from urllib.error import HTTPError
except ImportError:
	# Py2
	_PY3 = False
	from urllib2 import (
	    Request,
	    HTTPError,
	    urlopen
	)


LOG = logging.getLogger(__name__)
LOG.setLevel(logging.INFO)

import qshot
from qshot import report_exception
from qshot.core import credentials


TIMEOUT = 30
if 'dev' in __file__:
	# avoid having the connection die in the middle of debugging
	TIMEOUT = 999999

def _dict_to_str(dct):
	# Make a json friendly string, but without \" and shit
	text = str(dct)
	text = text.replace("u'", "'").replace("'", '"')
	return text
"""
def _json_serialize(obj):
    if isinstance(obj, dt.datetime):
        return obj.strftime('%Y-%m-%d%H:%M:%S.%f')
    elif isinstance(obj, dt.date):
        return obj.strftime('%Y-%m-%d')
    elif isinstance(obj, qshot.Path):
        return str(obj)
    return obj
"""

API_URLS, API_NAME, API_KEY = credentials.rest_credentials()


class DanielsFunkyWrapper(object):
	def __init__(self, timeout=TIMEOUT):
		self.timeout = timeout
		socket.setdefaulttimeout(self.timeout)

	def get(self, url, decode_json=True):
		return self._call(
		    request=self._request_factory(url=url),
		    data=None,
		    timeout=self.timeout,
		    decoder=self._json_decoder if decode_json else None
		)

	def post(self, url, data, content_type='application/json',
	         encode_json=True, decode_json=True):
		if encode_json:
			data = json.dumps(data)

			if _PY3:
				data = data.encode('utf-8')

		return self._call(
		    request=self._request_factory(url=url, content_type=content_type),
		    data=data,
		    timeout=self.timeout,
		    decoder=self._json_decoder if decode_json else None
		)

	def _json_decoder(self, str_payload):
		return json.loads(str_payload)

	def _call(self, request, data, timeout, decoder=None):
		LOG.debug('Send request to %s' % request.original_url)
		LOG.debug('Post body: %s' %  _dict_to_str(data))
		start = time.time()

		try:
			response = urlopen(request, data=data, timeout=timeout)
			if response.code > 299:
				raise HTTPError('Non 200-series return code: {} -> {}'.format(
				    response.code,
				    response
				))

			incoming = response.read()
			LOG.debug('Server returned (%s): %s' % (type(incoming), incoming))

			if decoder:
				return decoder(incoming)

			return incoming

		# NOTE: Swallow bitter pills here if you want...
		except HTTPError as e:
			LOG.error('ERROR %s' % e)
			raise
		except Exception as e:
			LOG.error('ERROR %s' % e)
			raise

		finally:
			end = time.time()
			duration = end - start
			LOG.debug('Call completed in {:.2f} seconds'.format(duration))

	def _request_factory(self, url, content_type=None):
		r = Request(url)
		r.add_header('Q-App-Name', API_NAME)
		r.add_header('Q-Api-Key', API_KEY)
		r.original_url = url

		if content_type:
			r.add_header('Content-Type', content_type)

		return r


def _dprint(msg, echo, level=logging.DEBUG):
	if echo and '-log_to_stdout' not in sys.argv:
		print(msg + ' # dfw-134')
	LOG._log(level, msg, None)


_URL_OVERIDE_WARNING = 0

def request(endpoint, *args, **kwargs):
	echo = kwargs.pop('echo', True)
	return_data = kwargs.pop('return_data', True)
	if 'url' in kwargs:
		url = kwargs.pop('url')
		LOG.debug('Using url passed to function: ' + url)
	elif qshot.REST_URL:
		url = qshot.REST_URL
		global _URL_OVERIDE_WARNING
		_URL_OVERIDE_WARNING += 1
		if _URL_OVERIDE_WARNING % 20 == 0:
			# Don't show this warning all the time. It gets rather annoying...
			LOG.debug('Using url specified in qshot.REST_URL override')
	else:
		url = API_URLS[0]

	if args:
		assert len(args)==1
		assert not kwargs
		params = args[0]
	else:
		params = kwargs

	tm = time.time()

	client = DanielsFunkyWrapper()

	tm = time.time()
	if endpoint.startswith('/'):
		endpoint = endpoint[1:]
	url = '{}/{}'.format(url, _dict_to_str(endpoint))

	if params:
		_dprint('%s %s' % (url, json.dumps(params)), echo)
	else:
		_dprint('INFO: %s' % url, echo)

	if params:
		if kwargs.pop('sending_email_dont_swallow_errors_2023', False):
			result = client.post(url, params)
		else:
			try:
				result = client.post(url, params)
			except Exception as err:
				print(repr(err))
				qshot.report_exception(logger=None)
	else:
		result = client.get(url)
		LOG.debug('      Received data from server in {:.1f} seconds'.format(time.time()-tm))

	if isinstance(result, dict) and result.get('QAPI_ERROR'):
		# FixMe: Return actual error and stuff from QAPi, handle higher up
		msg = 'QAPI Error - {exception}: {message}'.format(**result['data'])
		try:
			raise Exception(msg)
		except:
			report_exception(logger=None)
			LOG.error('SERVER ERROR: ' + '\n'.join(result['data']['traceback']))
			return {}

	if return_data and isinstance(result, dict):
		return result['data'] # type: dict | list
	else:
		if isinstance(result, dict):
			result['url'] = url
			if params:
				result['params'] = params
		return result # type: dict | list
_api_request = request


if __name__=='__main__':
	request('qclock/fleskesaldo')
	#params = {
	#    "what": "hours",
	#    "task": {"code": "It - Maintenance/Support 2023\\r", "id": 312216, "entity_type": "Task"},
	#    "taskgroup": 1774, "value": 12,
	#    "user": {"code": "Jo_Jurgens", "name": "Jo Jurgens", "entity_type": "User", "id": 15, "fm": 375, "shortname": "Jo", "login": "jo.jurgens"},
	#    "date": "2023-05-24"
	#}
	#
	#import pprint
	#kuk = request('qclock/save_taskworks', params)

"""
Jo's corner: Rant City
Docker fun - this isn't confusing at all:

Pushing qshot/api/master triggers build of qshot:latest
qshot:latest triggers qdead:latest
qdead:latest triggers qapi:[development|production|latest]
Pushing qdead/master triggers build of qdead:latest
qdead:latest triggers qapi:[development|production|latest]
Pushing qapi/master triggers build of qapi:production and qapi:latest
Pushing qapi/dev triggers build of qapi:development
"""