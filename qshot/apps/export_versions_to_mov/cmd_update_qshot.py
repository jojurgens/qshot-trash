from __future__ import print_function
import os, sys, pprint
import datetime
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
import argparse
import qshot
from qshot import Path

if qshot.TYPE_CHECKING:
	from qshot.sql.model import Version
	from qshot.api import VersionEntity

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

def update_version(version,  # type: int | Version | VersionEntity
				   moviepath, # type: str
				   force = True,
				   metadata = None,
				   echo = True,
				   overwrite_metadata = False,
				   commit = True):
	from qshot import api
	version = api.resolve('Version', version)
	changes = {}
	for movformat in ('dnxhd', 'h264'):
		date_column, exists_column = 'date_'+movformat, 'has_'+movformat
		old_date = getattr(version, date_column)

		if '%s' in moviepath:
			mov = Path(moviepath % movformat)
		else:
			mov = Path(moviepath)

		if mov.exists():
			new_date = mov.modified().datetime
			if str(old_date) != str(new_date).split('.')[0]: # print('%s, %s' % (str(old_date), str(mov_date).split('.')[0]))
				print('Update {version[code]} (moviepath)'
					  '\n\told date: {old_date}'
					  '\n\tnew date: {new_date}' .format(**locals()))
				setattr(version, date_column, new_date)
				setattr(version, exists_column, True)
				changes[date_column] = (old_date, new_date)
		elif old_date:
			if movformat=='dnxhd':
				print('Missing %s movie for %s' % (movformat, version.code))
			setattr(version, date_column, None)
			setattr(version, exists_column, False)
			changes[date_column] = (old_date, None)

	if metadata:
		version_meta = version._version_get_metadata() # version._metadata
		version_meta.update(metadata)
		version._version_set_metadata(version_meta) # version._metadata

	if commit:
		version.commit()
	return version, changes


if __name__=='__main__':
	parser = argparse.ArgumentParser()
	parser.add_argument('-version', type=int)
	parser.add_argument('-moviepath', type=str)

	parser.add_argument('-deadline_job')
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
	parser.add_argument('-qshot_version', default='NA')
	args, unknown_args = parser.parse_known_args()

	print('*'*100)
	print('ARSEPARSE')
	print(args)
	print('*'*100)

	if args.print_env:
		print('ENVIRONMENT:')
		os_environ_data = os.environ._data if qshot._PY3 else os.environ.data
		pprint.pprint(os_environ_data)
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
		'version': args.version,
		'moviepath': args.dest,
		'force': True,
		'metadata': {
			'mov_conversion': {
				'settings': '{codec}, {params} - {width}x{height} - {fps}fps'.format(**args.__dict__),
				'audio':  args.audio,
				'audio_offset': 0,
				'qshot_version': args.qshot_version
		}}}

	version, changes = update_version(**qshot_args)
	if not changes:
		print('No changes on %s' % version)
	else:
		print('Updated %s:' % version)
		for k, v in changes.items():
			print('   %s = %s' % (k, v))
