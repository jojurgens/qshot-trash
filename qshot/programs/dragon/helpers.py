import time
import traceback
def _log(prefix, level, text, verbosity, start_time=0):
	tb = traceback.extract_stack()
	line = tb[-2][1]
	prefix = ('[%s] ' % prefix) if prefix else ''

	if level <= verbosity:
		if start_time:
			print '{0}{1:>3}  {2:>5}: {3}'\
			      .format(prefix, tb[-3][1], round(time.time()-start_time, 2), text)
		else:
			print '[%s] %s' % (prefix, text)


def _log_dict(level, data, verbosity):
	if level <= verbosity:
		print '-'*100
		for k in sorted(data.keys()):
			_log('', 2, '{0:>16} - {1}'.format(k, data[k]), verbosity)
		print '-'*100


"""
from __future__ import print_function
import sys
from threadedprint import install
print = lambda x: sys.stdout.write("%s\n" % x)

def svette_pupper():
    #install()
    for i in range(10000):
        print(i)
    print('DONE')
if __name__=='__main__':
    svette_pupper()
"""