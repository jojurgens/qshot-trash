import datetime as dt
from qshot.qsix import basestring
from qshot.qsix import long

def interpret_date_argument(arg):
	"""
	Figure out date argument that is passed to various sync script.
	Valid values are int (minutes), date string or datetime string.

	  >>> interpret_date_argument(60)
	  datetime.datetime(2019, 5, 12, 16, 17, 56, 341000)
	  >>> interpret_date_argument('2019-05-12 17:16:39')
	  datetime.datetime(2019, 5, 12, 17, 16, 39)
	  >>> interpret_date_argument('2019-05-12')
	  datetime.datetime(2019, 5, 12, 0, 0)
	"""
	if isinstance(arg, (dt.date, dt.datetime)):
		return arg
	elif (isinstance(arg, basestring) and all([x.isdigit() for x in arg])
	      or isinstance(arg, (int,long))):
		return dt.datetime.now() - dt.timedelta(minutes=int(arg))
	elif isinstance(arg, basestring):
		if ':' in arg:
			arg = dt.datetime.strptime(arg, '%Y-%m-%d %H:%M:%S')
		else:
			arg = dt.datetime.strptime(arg, '%Y-%m-%d')
		return arg
	else:
		return TypeError('interpret_date_argument arg')

def _date_argparse(default_minutes=6, extra_args=None):
	import argparse
	parser = argparse.ArgumentParser()
	parser.add_argument('-minutes', default=default_minutes)
	parser.add_argument('-hours')
	parser.add_argument('-days')
	parser.add_argument('-date')
	parser.add_argument('-print_all', default='1')
	parser.add_argument('-set_syncpoint', default='1')
	if extra_args:
		for arg, kwargs in extra_args:
			parser.add_argument(arg, **kwargs)
	args = parser.parse_args()
	args.print_all = args.print_all in ('1', 'True', True)
	args.set_syncpoint = args.set_syncpoint in ('1', 'True', True)
	return args

def date_args(default_minutes=6, extra_args=None):
	args = _date_argparse(default_minutes, extra_args)
	if args.hours:
		updated_after = interpret_date_argument(int(args.hours)*60)
	elif args.days:
		updated_after = interpret_date_argument(int(args.days)*60*24)
	elif args.date:
		updated_after = interpret_date_argument(args.date)
	elif args.minutes:
		updated_after = interpret_date_argument(int(args.minutes))
	else:
		updated_after = None

	if extra_args:
		return parser, updated_after
	else:
		return updated_after