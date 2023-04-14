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

def get_credentials():
	API_URLS, API_NAME, API_KEY = None, None, None
	if os.name=="posix":
		qmenudir = os.getenv("HOME") + '/Library/Application Support/qvisten/qmenu'
		
		print(qmenudir)
		print(os.path.exists(qmenudir))
		
		try:
			sys.path.append(os.getenv("HOME") + '/Library/Application Support/qvisten/qmenu')
			from database_settings import API_URLS, API_NAME, API_KEY
		except:
			# temp hack for machines missing proper Joseph
			sys.path.append(os.getenv("HOME"))
			from database_settings import API_URLS, API_NAME, API_KEY
		sys.path.pop(-1)	
		
	elif os.path.exists(r'\\storage.qvisten.no\pipeline\pipeline\qscripts\studio\database_settings.py'):
		try:
			sys.path.insert(0, r'\\storage.qvisten.no\pipeline\pipeline\qscripts\studio')
			from database_settings import API_URLS, API_NAME, API_KEY # type: ignore
			sys.path.pop(0)
		except:
			print("Something is wrong with your QMenu installation. Please tell pipeline/IT")
	else:
		sys.path.insert(0, r'\\storage.qvisten.no\pipeline\pipeline\qscripts\studio')
		from database_settings import API_URLS, API_NAME, API_KEY # type: ignore
		sys.path.pop(0)

	if os.getenv('QAPI_URL'):
		API_URLS = [os.getenv('QAPI_URL')]
	return API_URLS, API_NAME, API_KEY

API_URLS, API_NAME, API_KEY = get_credentials()
API_URLS.reverse() # DONT FORGET TO CHANGE THIS!
# Uncomment this to replace with debug credentials (if the file actually exists)
## from qshot.lib.daniels_funky_credentials import API_URLS, API_NAME, API_KEY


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
			##				  default=_json_serialize,
			##				  sort_keys=True)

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
		r.add_header('Q-App-Name', API_NAME)
		r.add_header('Q-Api-Key', API_KEY)
		r.original_url = url

		if content_type:
			r.add_header('Content-Type', content_type)

		return r


def request(endpoint, *args, **kwargs):
	return_data = kwargs.pop('return_data', True)
	url = kwargs.pop('url', API_URLS[0])

	if args:
		assert len(args)==1
		assert not kwargs
		params = args[0]
	else:
		params = kwargs

	tm = time.time()

	client = DanielsFunkyWrapper()

	tm = time.time()
	url = '{}/{}'.format(url, _dict_to_str(endpoint))
	print('INFO: %s %s' % (url, params))
	if params:
		result = client.post(url, params)
	else:
		result = client.get(url)
	print('      Received data from server in {:.1f} seconds'.format(time.time()-tm))

	if return_data and isinstance(result, dict):
		return result['data'] # type: dict | list
	else:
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
	kuk = request('qclock/qshot/info')
	pprint.pprint(kuk)