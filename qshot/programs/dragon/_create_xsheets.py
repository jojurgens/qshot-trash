import sys
import qshot.programs.dragon.create_take as crt
import qshot.programs.dragon.cuts as cuts
import qshot.programs.dragon.paths as take_paths
from qshot.sql.model import Shot

def error_callback(x):
	raw_input(x)
	sys.exit(0)

def main(projectname, seqname):
	cutlist = cuts.get_cutlist(projectname, seqname)
	cuts.print_table(cutlist)

	for cut in cutlist:
		paths = take_paths.get_paths(projectname, seqname, **cut)
		crt.create_xsheet(xsheet_takedir=paths['xsheet'],
		                  overwrite=0,
		                  error_callback = error_callback,
		                  **cut)
	print 'Created %i xsheet takes' % len(cutlist)
	return paths['xsheet']

if __name__=='__main__':
	print __file__
	projectname, seqname = sys.argv[1:]
	main(projectname, seqname)
