import sys
# ------------------------------------------------------------------------------
# set sys.path
import os, imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

import qshot.programs.dragon.solan_audio as aud
import qshot.programs.dragon.create_take as crt
import qshot.programs.dragon.cuts as cuts
import qshot.programs.dragon.paths as take_paths
from qshot.sql.model import Shot

def error_callback(x):
	print '\nERROR:'
	raw_input(x)
	sys.exit(0)

def create_xsheets(projectname, seqname):
	cutlist = cuts.get_cutlist(projectname, seqname)
	cuts.print_table(cutlist)

	for cut in cutlist:
		paths = take_paths.get_paths(projectname, seqname, **cut)
		crt.create_xsheets(xsheet_takedir=paths['xsheet'],
		                  overwrite=0,
		                  error_callback = error_callback,
		                  **cut)
	print 'Created %i xsheet takes' % len(cutlist)
	return paths['xsheet']

def export_audio(projectname, seqname):
	aud.main(error_callback=error_callback, *sys.argv[2:])

if __name__=='__main__':
	print __file__
	do_what = sys.argv[1]

	if do_what == 'export_audio':
		export_audio(*sys.argv[2:])

	if do_what == 'create_xsheets':
		create_xsheets(*sys.argv[2:])

	raw_input('Done')