#!/usr/bin/python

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

import qshot
LOG = logging.getLogger(__name__)
LOG.setLevel(logging.INFO)

def _dict_to_str(dct):
	# Make a json friendly string, but without \" and shit
	text = str(dct)
	text = text.replace("u'", "'").replace("'", '"')
	return text

class ApiCredentials:
	app_name = 'dev-jo'
	api_key = 'q_OdzEUFWmJELWi7BClxo-ZMRov1XrHIg_Os21LuCg'


class DanielsFunkyWrapper(object):
	def __init__(self, timeout=30):
		self.timeout = timeout
		socket.setdefaulttimeout(self.timeout)

	def get(self, url, decode_json=True):
		return self._call(
			request=self._request_factory(url=url),
			data=None,
			timeout=self.timeout,
			decoder=self._json_decoder if decode_json else None
		)

	def post(self, url, data, content_type='application/json', encode_json=True, decode_json=True):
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
				#print('Decoding payload with `%s`', decoder.__name__)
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
		r.add_header('Q-App-Name', ApiCredentials.app_name)
		r.add_header('Q-Api-Key', ApiCredentials.api_key)
		r.original_url = url

		if content_type:
			r.add_header('Content-Type', content_type)

		return r

def request(endpoint, url=qshot.API_URL, return_data=True, **args):
	tm = time.time()
	client = DanielsFunkyWrapper()
	url = '{}/{}'.format(url, _dict_to_str(endpoint))
	print('INFO: %s %s' % (url, args))
	if args:
		result = client.post(url, args)
	else:
		result = client.get(url)
	print('      Received data from server in {:.1f} seconds'.format(time.time()-tm))
	if return_data and isinstance(result, dict):
		return result['data'] # type: dict | list
	return result # type: dict | list
_api_request = request

##if __name__=='__main__':
##	data = {
##		'subject': 'QPublish Nagging',
##		'body': 'blablabla',
##		'to': 'jo@qvisten.no'
##	}
##	from qshot.lib.daniels_funky_wrapper import request
##	request('email/send', **data)

if __name__=='__main__':
	import pprint
	kuk = request('qshot/qshot_info')
	pprint.pprint(kuk)