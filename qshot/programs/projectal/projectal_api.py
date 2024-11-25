import datetime as dt
from projectal import api
##from . import simple_model


def rest_match(what, filter, keys=None, start=0, limit=-1):
	if not keys:
		keys = ['uuId']
	if 'uuId' not in keys:
		keys.append('uuId')
	WHAT = what.upper()
	columns = [[f'{WHAT}.{k}'] for k in keys]
	for filth in filter:
		if not filth[0].startswith(WHAT):
			filth[0] = f'{WHAT}.{filth[0]}'


	result = api.post(
	     '/api/query/match',
	    {'start': start, 'limit': limit, 'select': columns, 'filter': filter}
	 )
	result2 = [dict(zip(keys, row)) for row in result]
	return result2