#!/usr/bin/python
import os, sys
import datetime as dt
import socket
import time
import json
import logging

try:
	_PY3 = True
	from urllib.request import Request, urlopen
	from urllib.error import HTTPError
except ImportError:
	_PY3 = False
	from urllib2 import  Request, HTTPError, urlopen


LOG = logging.getLogger(__name__)
LOG.setLevel(logging.INFO)

import qshot
from qshot import report_exception

from qshot.core import credentials
CREDENTIALS = credentials.rest_credentials()

TIMEOUT = 30
if 'dev' in __file__:
	# avoid having the connection die in the middle of debugging
	TIMEOUT = 999999

def _dict_to_str(dct):
	# Make a json friendly string, but without \" and shit
	text = str(dct)
	text = text.replace("u'", "'").replace("'", '"')
	return text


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
			data = json.dumps(data, default=_json_serialize)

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
		"""Run given ``urllib.request.Request`` and handle any errors. Returns fetched data."""
		if qshot._NAVIGATION_HELPER:
			credentials.API_CREDENTIALS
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
			LOG.error('HTTPError {code}: {msg} ({url})'.format(**e.__dict__))
			raise e
		except Exception as e:
			LOG.error('ERROR %s' % e)
			raise e

		finally:
			end = time.time()
			duration = end - start
			LOG.debug('Call completed in {:.2f} seconds'.format(duration))

	def _request_factory(self, url, content_type=None):
		r = Request(url)
		r.add_header('Q-App-Name', CREDENTIALS.api_name)
		r.add_header('Q-Api-Key', CREDENTIALS.api_key)
		r.original_url = url

		if content_type:
			r.add_header('Content-Type', content_type)

		return r


def _dprint(msg, echo, level=logging.DEBUG):
	if echo and '-log_to_stdout' not in sys.argv:
		print(msg + ' # dfw-134')
	LOG._log(level, msg, None)

def _json_serialize(obj):
	if isinstance(obj, dt.datetime):
		return obj.strftime('%Y-%m-%d %H:%M:%S.%f')
	if isinstance(obj, dt.date):
		return obj.strftime('%Y-%m-%d')
	return obj

_URL_OVERIDE_WARNING = 0

def request(
	    endpoint,
	    swallow_errors = False,
	    report_errors = True,
	    *args, **kwargs
	):
	"""
	{'columns': ('id',
             'tb',
             'code',
             'name',
             'shortname',
             'login',
             'email',
             'active',
             'assign_tasks',
             'location',
             'payment_type'),
	'filters': [['login', 'is', 'jo.jurgens']]}
	"""
	echo = kwargs.pop('echo', True)
	return_data = kwargs.pop('return_data', True)

	if 'base_url' in kwargs:
		base_url = kwargs.pop('base_url') # eg 'https://api.qvisten.no/qapi-dev/v1'
		LOG.debug('Using base_url passed to function: ' + base_url)
	else:
		base_url = CREDENTIALS.api_url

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
	url = '{}/{}'.format(base_url, _dict_to_str(endpoint))

	if params:
		_dprint('%s %s' % (url, json.dumps(params, default=_json_serialize)), echo)
	else:
		_dprint('INFO: %s' % url, echo)

	def _do_request(url, params):
		if params:
			return client.post(url, params)
		else:
			return client.get(url)

	if swallow_errors:
		try:
			# eg https://api.qvisten.no/qapi-dev/v1/qclock/qshot/users
			result = _do_request(url, params)
		except HTTPError as err:
			print(repr(err))
			if report_errors:
				qshot.report_exception()
				LOG.error('request error:: ' + repr(err))
			return {}
	else:
		result = _do_request(url, params)

	LOG.debug('      Received data from server in {:.1f} seconds'.format(time.time()-tm))

	if isinstance(result, dict) and result.get('QAPI_ERROR'):
		# FixMe: Return actual error and stuff from QAPi, handle higher up
		import pprint
		pprint.pprint(result)

		if 'exception' in result.get('data', {}):
			msg = 'QAPI Error - {exception}: {message}'.format(**result.get('data', result))
		elif 'message' in result:
			msg = result['message']

		try:
			raise Exception(msg)
		except:
			report_exception(logger=None)
			if result.get('data', {}).get('traceback'):
				LOG.error('SERVER ERROR: ' + '\n'.join(result['data']['traceback']))
			else:
				LOG.error('SERVER ERROR')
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
	_api_request('qclock/fleskesaldo/53')#, base_url='https://api.qvisten.no/qapi/v1')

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
