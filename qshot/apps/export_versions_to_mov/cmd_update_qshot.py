from __future__ import print_function
import os, sys, pprint
print(sys.executable)
# -----------------------------------------------------------------------------
if __name__=='__main__':
	# set sys.path
	import imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del imp, startup
# -----------------------------------------------------------------------------
##import qshot
##qshot.wing()
import argparse

def print_sys_argv():
	print('python '+sys.argv[0])
	text = []
	args = sys.argv[1:]
	dct = {}
	if len(args)>1:
		y = 0
		for i in args:
			if y>len(args)-1:
				break
			if y!=len(args)-1 and args[y+1].startswith('-'):# and  args[y]!='-audio_offset':
				print('   ' + args[y])
				y += 1
				text.append(args[y])
			elif y==len(args)-1:
				print('   %s' % args[y])
				text.append(args[y])
				break
			else:
				key, value = args[y], args[y+1].strip()
				if ' ' in value:
					value = '"%s"' % value
				print('   %s %s' % ((key, value)))
				text.append('%s %s' % ((key, value)))
				y = y+2
	print('python %s %s' % (sys.argv[0], ' '.join(text)))

def update_version(version, moviepath, force=True, metadata=None,
				   echo=True, overwrite_metadata=False):
	from qshot import api
	version = api.resolve('Version', version)
	print('Resolved %s' % version)

	if not force:
		# Check if movie date in shot is same as date of file we're adding
		moviepath = Path(moviepath)
		if moviepath.exists():
			if version.movie_date:
				dates = (version.movie_date.strftime('%Y-%m-%d %H:%M:%S'),
						 moviepath.modified().str)
				if dates[0] == dates[1]:
					print('Version movie data already updated')
					return version, {}
	changes = api.version.add_movie_to_version(version, moviepath,
											   metadata=metadata, echo=True,
											   overwrite_metadata=overwrite_metadata)
	return version, changes


if __name__=='__main__':


	#print('SYS.PATH:')
	#print('\n'.join(sys.path))
	#print('*'*100)
	#print('SYS.ARGV:\n%s\n' % sys.argv)
	#print_sys_argv()


	parser = argparse.ArgumentParser(description="some argument description")
	parser.add_argument('-deadline_job')
	parser.add_argument('-version_id', type=int)
	parser.add_argument('-width', type=int)
	parser.add_argument('-height', '--height', dest='height', type=int)
	parser.add_argument('-fps', type=int, default=24)
	parser.add_argument('-audio', default='')
	#parser.add_argument('-audio_offset', type=float)
	parser.add_argument('-codec', default='')
	parser.add_argument('-params', default='')
	parser.add_argument('-source', default='')
	parser.add_argument('-dest', default='')
	parser.add_argument('-print_env', action='store_true')
	parser.add_argument('-print_syspath', action='store_true')
	parser.add_argument('-overwrite_metadata', action='store_true')
	parser.add_argument('-movfix', action='store_true')
	args, unknown_args = parser.parse_known_args()

	print('*'*100)
	print('ARSEPARSE')
	print(args)
	print('*'*100)
	
	if args.print_env:
		print('ENVIRONMENT:')
		pprint.pprint(os.environ.data)
		print('*'*100)
	
	if args.print_env:
		print('SYS.PATH:')
		print('\n'.join(sys.path))
		print('*'*100)
		
	print_sys_argv()		

	# Hack to avoid problems with global ArsePargs in _qshot_bootstrap -
	# simply clear any args that have been passed to here before we hit qshot_bootstrap.py
	sys.argv = sys.argv[:1]

	qshot_args = {
		'overwrite_metadata': args.overwrite_metadata,
		'version': args.version_id,
		'moviepath': args.dest,
		'force': True,
		'metadata': {
			'mov_conversion': {
				'deadline_job': args.deadline_job,
				'width':  args.width,
				'height': args.height,
				'fps':    args.fps,
				'codec':  args.codec,
				'params': args.params,
				'movfix': args.movfix
		}}}
	if args.audio:
		qshot_args['metadata']['mov_conversion']['audio'] = args.audio
	#if args.audio_offset:
	#	qshot_args['metadata']['mov_conversion']['audio_offset'] = args.audio_offset

	version, changes = update_version(**qshot_args)
	if not changes:
		print('No changes on %s' % version)
	else:
		print('Updated %s:' % version)
		for k, v in changes.items():
			print('   %s = %s' % (k, v))
