import datetime as dt

def _magic_datehack(arg):
	if isinstance(arg, (dt.date, dt.datetime)):
		return arg
	elif all([x.isdigit() for x in arg]):
		arg = int(arg)
		date = dt.datetime.now() - dt.timedelta(minutes=updatedAfter)
	elif isinstance(arg, basestring):
		if ':' in arg:
			arg = dt.datetime.strptime(arg, '%Y-%m-%d %H:%M:%S')
		else:
			arg = dt.datetime.strptime(arg, '%Y-%m-%d')
		return arg
	else:
		return TypeError('_magic_datehack arg')