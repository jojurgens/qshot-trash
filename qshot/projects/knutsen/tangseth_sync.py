# set sys.path
print 923829278
import os, sys, imp
x = os.path.dirname(__file__)
print __file__
print 8938
while os.path.basename(x) != 'qshot':
	print x
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------


from qshot import Path
import subprocess


def do_it(source, dest):
	logfile = Path(dest, r'.config\robocopy\log.txt').append_date(now=True)
	logfile.parent.mkdir()
	command = 'robocopy {source} {dest} /S /XF *SyncTemp /XD *.svn /log:"{logfile}"'.format(**locals())
	print command
	process = subprocess.Popen(command, shell=True)
	print process.communicate()
	print
"""
if __name__=='__main__':
	# done = 'q018.0', 'q029.5', 'q049.0', 'q053.0','q067.0', 'q073.0',
	for seqname in ('q041.0', 'q046.0', 'q076.0'):
		local  = r'\\STASJON83\n\knutsen\footage\%s' % seqname
		server = r'\\qfile01\feature\knutsen\footage\%s' % seqname
		do_it(local, server)
		do_it(server, local)
	print 'DONE'
	sys.exit(0)
"""