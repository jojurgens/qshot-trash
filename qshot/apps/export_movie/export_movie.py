

import os, sys
def splitnum(path, numstring='', join=False):
	path, ext = os.path.splitext(path)
	reverse = path[::-1]
	num = ''
	for i, t in enumerate(reverse):
		if t.isdigit():
			num += t
		else:
			break
	path = path[0:(i*-1)]
	num = num[::-1]
	#return path + '#' + ext
	#return path + ('#' * len(num)) + ext
	numstring = '%0' + str(len(num)) + 'd'
	return path + numstring  + ext



def _argparse(debug=True):
	import argparse
	parser = argparse.ArgumentParser()


	parser.add_argument('source', help='Path to image sequence, another mov or rv session file')
	parser.add_argument('-fps', type=int, default=24)
	parser.add_argument('-outres', help=('outres of output in pixels, eg 1920x1080. Original outres of'
									   ' source material will be used if neither outres or scale are specified'))
	parser.add_argument('-scale', help=('Blablabla'))
	parser.add_argument('-codec', help=('Not supported'))
	parser.add_argument('-audio', help='Path to audio file that will be added to movie.')
	parser.add_argument('-echo', action='store_true')
	parser.add_argument('-o', help='Path to output mov')
	return parser


if __name__=='__main__':
	parser = _argparse()
	args = parser.parse_args()

	command = [r'C:\qvisten_pipeline\programfiles\rv\bin\rvio_hw.exe']
	
	source_ext = os.path.splitext(args.source)[-1][1:]
	if source_ext in ('rv', 'mov', 'mp4'):
		source = args.source
	else:
		source = splitnum(args.source, '#', join=True)

	if args.audio:
		command.append('[ "%s" "%s" ]' % (source, args.audio))
	else:
		command.append('[ "%s" ]' % source)

	if source_ext in ('exr', 'rv'):
		#command.append('-inlog -outsrgb')
		command.append('-outsrgb')

	if args.outres:
		if 'x' in args.outres:
			command.append('-outres ' + ' '.join(args.outres.split('x')))
		else:
			command.append('-outres ' + args.outres)
	elif args.scale:
		command.append('-scale %s' % args.scale)

	command.append('-fps %s' % args.fps)
	command.append('-v')

	command.append('-codec "libx264" -outparams pix_fmt=yuv420p vcc:b=2000000'
				   ' acc:b=160000 vcc:g=30 vcc:profile=high vcc:bf=0')
	command.append('-o "%s"' % args.o)
	cmdstring = '  '.join(command)

	print(cmdstring)
	if args.echo:
		sys.exit(1)

	os.system(cmdstring)
	os.system(r'explorer /select, "%s"' % args.o)
	
	print('-'*100)
	print('Ran command:\n'+cmdstring)
	print('\nWrote '+args.o)
	raw_input('\nDone. You can close this window now.\n')
