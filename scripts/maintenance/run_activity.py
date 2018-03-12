import sys, time
import datetime as dt

if __name__=='__main__':
	import _init
	_init.init(print_=True, called_from=__file__)

from qshot.api import activity
if __name__=='__main__':
	what = ['all'] if len(sys.argv)==1 else sys.argv[1:]
	activity.main(what)
