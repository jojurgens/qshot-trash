from __future__ import division, print_function

import os, sys, subprocess
from qshot.qsix import map2
from qshot.qsix import raw_input
IMAGEMAGICK = 'C:/qvisten_pipeline/programfiles/graphics/ImageMagick-6.7.6-OpenEXR-1.6.1/'

def identify(img, errors='warn'):
	'''http://www.imagemagick.org/script/identify.php'''
	cmd = u'%sidentify.exe "%s"' % (IMAGEMAGICK, img)

	process = subprocess.Popen(cmd, shell=False,
	                           stdin = subprocess.PIPE,
	                           stdout=subprocess.PIPE,
	                           stderr=subprocess.PIPE,
	                           creationflags=0x08000000)
	result = process.communicate()

	if result[1]:
		if errors=='strict':
			raise OSError(result[1])
		if errors=='return':
			return result[1]
		elif errors=='warn':
			print(result[1])
		return {}

	result = result[0].replace(img+' ', '').split(' ')
	width, height = map2(int, result[1].split('x'))
	aspect = float(width) / float(height)
	aspect_str = '%s.%s' % (str(aspect).split('.')[0],
	                          str(aspect).split('.')[1][:3])
	data = {
	    'format':     result[0].lower(),
	    'dimensions': result[1],
	    'width':      width,
	    'height':     height,
	    'aspect':     aspect,
	    'aspect_str': aspect_str,
	    'depth':      result[3],
	    'filesize':   result[5]
	}
	return data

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
	parser.add_argument('-outres', default='',
						help=('outres of output in pixels, eg 1920x1080. Original outres of'
							  ' source material will be used if neither outres or scale are specified'))
	parser.add_argument('-scale', help=('Blablabla'))
	parser.add_argument('-codec', help=('Not supported'))
	parser.add_argument('-audio', help='Path to audio file that will be added to movie.')
	parser.add_argument('-echo', action='store_true')
	parser.add_argument('-o', help='Path to output mov')
	return parser


if __name__=='__main__':
	# "//qfile02/heltsuper/feature/footage/q410.0/shots/q410.0_s010.0/output_block/v001/q410.0_s010.0_block_v001.01001.jpg" -fps 24 -o "\\qfile02\heltsuper\feature\footage\q410.0\shots\q410.0_s010.0\output_block\fasdfasdf.mov"
	parser = _argparse()
	args = parser.parse_args()

	command = [r'C:\qvisten_pipeline\programfiles\rv\bin\rvio_hw.exe']

	source_ext = os.path.splitext(args.source)[-1][1:]
	if source_ext in 'rv mov mpg mpeg mp4 m4v avi mkv wmv mpv'.split(' '):
		is_movie = True
		source = args.source
	else:
		is_movie = False
		source = splitnum(args.source, '#', join=True)

	if args.audio:
		command.append('[ "%s" "%s" ]' % (source, args.audio))
	else:
		command.append('[ "%s" ]' % source)

	if source_ext in ('exr', 'rv'):
		#command.append('-inlog -outsrgb')
		command.append('-outsrgb')

	if not is_movie:
		divisible = True
		imgdata = identify(args.source)
		width, height = imgdata['width'], imgdata['height']
		if not float(width / 2).is_integer():
			print('Source width %i is not divisible by 2. Adding one pixel' % width)
			width += 1
			divisible = False
		if not float(height / 2).is_integer():
			print('Source height %i is not divisible by 2. Adding one pixel' % height)
			height += 1
			divisible = False
		if not divisible:
			#command.append('-resize %ix%i' % (width, height))
			command.append('-outres %i %i' % (width, height))

	#if args.outres:
	#	if 'x' in args.outres:
	#		command.append('-outres ' + ' '.join(args.outres.split('x')))
	#	else:
	#		command.append('-outres ' + args.outres)
	#elif args.scale:
	#	command.append('-scale %s' % args.scale)

	command.append('-fps %s' % args.fps)
	command.append('-v')

	command.append('-codec "libx264" -outparams pix_fmt=yuv420p vcc:b=2000000'
				   ' acc:b=160000 vcc:g=30 vcc:profile=high vcc:bf=0')
	command.append('-o "%s"' % args.o)
	cmdstring = '  '.join(command)

	print('\n'+cmdstring)
	if args.echo:
		sys.exit(1)

	dirname = os.path.dirname(args.o)
	if not os.path.exists(dirname):
		os.makedev(args.o)

	os.system(cmdstring)
	if os.path.exists(args.o):
		os.system(r'explorer /select, "%s"' % args.o.replace('/', '\\'))
		print('-'*100)
		print('Ran command:\n'+cmdstring)
		print('\nWrote '+args.o)
		raw_input('\nDone. You can close this window now.\n')
	else:
		print('Not sure if that worked. Send the complete text above to\n'
			  'jo@qvisten.no (select the text and right click to copy)')

