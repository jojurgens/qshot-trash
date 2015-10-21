import os, sys, time
from sphinx import main
sys.path.append(r'C:\qvisten_pipeline\qshot-dev\docs_api_build')
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
sys.path.append(r'C:\qvisten_pipeline\qshot-dev')

docroot = os.path.dirname(__file__)
import qshot
qshot.NO_VALUE = None
SOURCE = docroot
TARGET = os.path.dirname(os.path.dirname(__file__))



def build(**kwargs):
	tm = time.time()
	import tabulate
	import _build_model_doc
	_build_model_doc.build()
	os.chdir(docroot)
	opts = ['']

	for key, value in kwargs.iteritems():
		if not key.startswith('-'):
			key = '-'+key
		opts.append('-D')
		opts.append( key.strip() + '=' + value.strip() )
	opts.append(SOURCE)
	opts.append(TARGET)
	main(opts)
	print 'Finished in %s seconds' % round(time.time()-tm, 3)

if __name__=='__main__':
	while 1:
		build()
		raw_input('Done. Press any key to refresh.')