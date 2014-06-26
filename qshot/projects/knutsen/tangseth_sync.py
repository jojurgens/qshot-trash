from qshot import Path
import subprocess


def do_it(source, dest):
	logfile = Path(dest, r'.config\robocopy\log.txt').append_date(now=True)
	logfile.parent.mkdir()
	command = 'robocopy {source} {dest} /S /log:"{logfile}"'.format(**locals())
	print command
	process = subprocess.Popen(command, shell=True)
	print process.communicate()
	print

if __name__=='__main__':
	for seqname in ('q029.5', 'q053.0'):
		local  = r'D:\sync\tangseth\N\knutsen\footage\%s' % seqname
		server = r'\\qfile01\feature\knutsen\footage\%s' % seqname
		do_it(local, server)
		do_it(server, local)