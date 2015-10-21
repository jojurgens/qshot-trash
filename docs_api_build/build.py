import os, sys, time
from sphinx import main
sys.path.append(r'C:\Program Files\Autodesk\Maya2014\Python\lib\site-packages')
sys.path.append(r'C:\qvisten_pipeline\qload')
sys.path.append(r'C:\qvisten_pipeline\qrender')
print sys.version

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import qshot

from qshot.lib.qpath import Path
docroot = os.path.dirname(__file__)

SOURCE = docroot
TARGET = qshot.ROOT_PACKAGE + '/docs_api'

"""
c:\Python26\Lib\site-packages\docutils-0.7-py2.6.egg\docutils\parsers\rst\__init__.py
Parser
['--tab-width'],
          {'metavar': '<width>', 'type': 'int', 'default': 4,
           'validator': frontend.validate_nonnegative_int}),
"""

from qshot.qt import QtGui
app = QtGui.QApplication([])

def touch():
	files = Path(docroot, 'generated/packages')
	files = files.files()

	for f in files:
		print f.str
		f.touch()

def build(**kwargs):
	"""::

	  Usage: %s [options] sourcedir outdir [filenames...]
	  Options: -b <builder> -- builder to use; default is html
			   -a        -- write all files; default is to only write new and changed files
			   -E        -- don't use a saved environment, always read all files
			   -t <tag>  -- include "only" blocks with <tag>
			   -d <path> -- path for the cached environment and doctree files
							(default: outdir/.doctrees)
			   -c <path> -- path where configuration file (conf.py) is located
							(default: same as sourcedir)
			   -C        -- use no config file at all, only -D options
			   -D <setting=value> -- override a setting in configuration
			   -A <name=value>    -- pass a value into the templates, for HTML builder
			   -n        -- nit-picky mode, warn about all missing references
			   -N        -- do not do colored output
			   -q        -- no output on stdout, just warnings on stderr
			   -Q        -- no output at all, not even warnings
			   -w <file> -- write warnings (and errors) to given file
			   -W        -- turn warnings into errors
			   -P        -- run Pdb on exception
	  Modi:
	  * without -a and without filenames, write new and changed files.
	  * with -a, write all files.
	  * with filenames, write these."""
	tm = time.time()
	#try:
	import tabulate
	import _build_model_doc
	_build_model_doc.build()
	#except:
	#	print 'Failed to build sql moel docs'
	os.chdir(docroot)
	#mkdir -p build/html build/doctrees

	#import pymel.internal.cmdcache as cmdcache
	#cmdcache.fixCodeExamples()
	opts = ['']
	#opts += '-b html -d build/doctrees'.split()

##	# set some defaults
##	if 'graphviz_dot' not in kwargs:
##		if os.name == 'posix':
##			dot = '/usr/local/bin/dot'
##		else:
##			dot = 'C:\\graphviz\\bin\\dot.exe'
##		if not os.path.exists(dot):
##			raise TypeError( 'cannot find graphiz dot executable' )
##		kwargs['graphviz_dot'] = dot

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
	#p = Path(r'S:\scripts\jjScripts_beta\doc\output\.doctrees\generated\packages\qbrain.files.doctree')
	#t = p.read(pickle=True)

	while 1:
		build()
		raw_input('Done. Press any key to refresh.')
##	while 1:
##		os.system(os.path.dirname(sys.executable)+r'\Scripts\sphinx-build.exe '+\
##				  docroot+\
##				  docroot+r'\output\packages')
##		#print 'Done.\nEnter 1 to update all.'
##		raw_input('Done. Press any key to refresh.')

'''
dts = $('dt')
sidebar = $('.sphinxsidebarwrapper')
sidebar.children().remove()
anchors = $('a[href*=#]')
text = ''
anchors.each(function(){
    split = this.hash.split('.')
    title = split[split.length-1]
    text+= '<a href="'+this.hash+'">'+title +'</a><br>'

})
console.log(text)
sidebar.html(text)
'''
