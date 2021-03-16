import os, sys, pprint
### -----------------------------------------------------------------------------
##if __name__=='__main__':
##	# set sys.path
##	import imp
##	x = os.path.dirname(__file__)
##	while os.path.basename(x) != 'qshot':
##		x = os.path.dirname(x)
##	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
##	startup.startup()
##	del imp, startup
### -----------------------------------------------------------------------------

print('ENVIRONMENT:')
pprint.pprint(os.environ.data)
print('*'*100)
print('SYS.PATH:')
print('\n'.join(sys.path))
print('*'*100)
print('SYS.ARGV:')
print(sys.argv)

import argparse

def print_sys_argv():
	print(sys.argv[0])
	args = sys.argv[1:]
	dct = {}
	if len(args)>1:
		y = 0
		for i in args:
			if y>len(args)-1:
				break
			key, value = args[y], args[y+1].strip()
			print('   %s %s' % ((key, value)))
			y = y+2
print_sys_argv()

##import _qshot_bootstrap


parser = argparse.ArgumentParser(description="some argument description")
parser.add_argument('-deadline_job')
parser.add_argument('-version_id', type=int)
parser.add_argument('-width', type=int, default=0)
parser.add_argument('-height', '--height', dest='height', type=int, default=0)
parser.add_argument('-fps', type=int, default=24)
parser.add_argument('-codec', default='')
parser.add_argument('-params', default='')
parser.add_argument('-source', default='')
parser.add_argument('-dest', default='')
args, unknown_args = parser.parse_known_args()

print('*'*100)
print('ARSEPARSE')
print(args)
print('*'*100)

# Hack to avoid pronems with global ArsePargs in _qshot_bootstrap -- gotta ask Benjamin about this
sys.argv = sys.argv[:1]
import batch

if __name__=='__main__':
	version, changes = batch.update_version(args.version_id, args.dest, force=True,
											metadata = {
												'mov_conversion': {
													'deadline_job': args.deadline_job,
													'width':  args.width,
													'height': args.height,
													'fps':    args.fps,
													'codec':  args.codec,
													'params': args.params
											}})
	if not changes:
		print('No changes on %s' % version)
	else:
		print('Updated version %s:' % version)
		for k, v in changes.items():
			print('%s = %s' % (k, v))
