import os, sys, imp, time
from qshot import loggers

def arseparse():
	# -project rekorden -shots q002.0_s001.0 -steps render
	# -project heltsuper -shots q001.0_s006.0 -steps render -log_broadcast -loglevel NAG
	parser = _qshot_bootstrap.global_argparse(['database', 'logging'])
	parser.add_argument('-project', type=str)
	parser.add_argument('-shots', nargs='*', type=str_to_list)
	#parser.add_argument('-versions', nargs='*', type=str_to_list)
	parser.add_argument('-steps', nargs='*', type=str_to_list, required=True)
	parser.add_argument('-refresh_thumnbnails', action='store_true')
	parser.add_argument('-refresh_filmstrip', action='store_true')
	parser.add_argument('-metadata', type=str)
	return parser

def str_to_list(value):
	if value:
		if value.endswith(','):
			value = value[:-1]
		if all([x.isdigit() for x in value]):
			return int(value)
	return value
ERRORS = []
if __name__=='__main__':
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()

	import _qshot_bootstrap
	_SIMPLE_ARGS = _qshot_bootstrap.simple_argparse()
	#_qshot_bootstrap.STDOUT_TO_LOGGING = True
	_qshot_bootstrap.setup_logging(level=_SIMPLE_ARGS.get('loglevel', loggers.NOTICE),
	                               add_socket_handler=True,
	                               add_stdout_handler=True,
	                               format_template='%(levelname)6s: %(funcName)s: %(message)s')

	import qshot
	if qshot.DEBUGMODE:
		try:
			import qshot.lib.debug as debug
			debug.wing()
		except:
			pass
	from qshot import api
	import qshot.apps.scan_versions.scan_versions as scan
	reload(scan)
	#--------------------------------------------------------------------------

	print('"' + '"'.join(sys.argv) + '"')
	print('-' * 100)
	args = sys.argv
	print('"' + '" "'.join(sys.argv) + '"')
	print('-' * 100)

	args = arseparse().parse_args()

	project = api.resolve('Project', args.project)
	shots, versions = None, None
	#if args.shots:
	#	shots = api.resolve_entities('Shot', args.shots, project=project,
	#								 joinedload=['versions','sequence'])
	#else:
	#	shots = [s for s in project.shots if not s.retired]
	versions = api.find('Version', projectname='heltsuper')
	shot_ids = sorted(set([v.shot_id for v in versions]))
	#if args.versions:
	#	versions = api.resolve('Versions', args.versions, project=project)
	found_versions = []
	for shot_id in shot_ids:
		qshot.sql.helpers.replace_sessions() # This may run for so long that db connection is disconnected
		for step in args.steps:
			try:
				result = scan.scan_shot('heltsuper', shot_id, step, metadata=args.metadata)
				found_versions.extend(result)
			except scan.ExtractAovError as err:
				ERRORS.append(err)
			except qshot.exc.NothingFoundError as err:
				ERRORS.append(unicode(err))
	for err in ERRORS:
		print(err)
	if ERRORS:
		raise RuntimeError('Scanning versions failed')

# MOMME ERRORS:
"""
exr/jpg frames mismatch (275/12): N:/kardemommeby/feature/output/render/q007.0/shots/q007.0_s006.0/char-v001/q007.0_s006.0-char-v001.%05d.exr
Did not find pair of exr and jpg: N:/kardemommeby/feature/output/render/q016.0/shots/q016.0_s002.0/shadow_contact-v002/q016.0_s002.0-shadow_contact-v002.%05d.exr
Did not find pair of exr and jpg: N:/kardemommeby/feature/output/render/q016.0/shots/q016.0_s005.0/shadow_contact-v002/q016.0_s005.0-shadow_contact-v002.%05d.exr
exr/jpg frames mismatch (173/8): N:/kardemommeby/feature/output/render/q016.0/shots/q016.0_s007.0/char_bastian-v002/q016.0_s007.0-char_bastian-v002.%05d.exr
exr/jpg frames mismatch (65/62): N:/kardemommeby/feature/output/render/q016.0/shots/q016.0_s009.0/char_line01-v001/q016.0_s009.0-char_line01-v001.%05d.exr
Did not find pair of exr and jpg: N:/kardemommeby/feature/output/render/q016.0/shots/q016.0_s010.0/shadow_contact-v002/q016.0_s010.0-shadow_contact-v002.%05d.exr
exr/jpg frames mismatch (35/54): N:/kardemommeby/feature/output/render/q018.0/shots/q018.0_s003.0/shadow_direct-v002/q018.0_s003.0-shadow_direct-v002.%05d.exr
Unknown error 7356: N:/kardemommeby/feature/output/render/q018.0/shots/q018.0_s006.0/shadow_direct-v002/q018.0_s006.0-shadow_direct-v002.%05d.exr
exr/jpg frames mismatch (58/57): N:/kardemommeby/feature/output/render/q018.0/shots/q018.0_s033.0/char_stage-v001/q018.0_s033.0-char_stage-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q018.0/shots/q018.0_s035.0/char_line02-v001/q018.0_s035.0-char_line02-v001.%05d.exr
exr/jpg frames mismatch (48/46): N:/kardemommeby/feature/output/render/q018.0/shots/q018.0_s042.0/char_line01-v004/q018.0_s042.0-char_line01-v004.%05d.exr
exr/jpg frames mismatch (50/151): N:/kardemommeby/feature/output/render/q018.0/shots/q018.0_s044.0/char_line03-v004/q018.0_s044.0-char_line03-v004.%05d.exr
exr/jpg frames mismatch (228/226): N:/kardemommeby/feature/output/render/q018.0/shots/q018.0_s045.0/char_line01-v003/q018.0_s045.0-char_line01-v003.%05d.exr
exr/jpg frames mismatch (50/267): N:/kardemommeby/feature/output/render/q021.0/shots/q021.0_s001.0/char-v001/q021.0_s001.0-char-v001.%05d.exr
Did not find pair of exr and jpg: PADDING ERROR:N:/kardemommeby/feature/output/render/q049.0/shots/q049.0_s001.0/main-v001/q049.0_s001.0-main-v001-beauty.1000.png
Did not find pair of exr and jpg: N:/kardemommeby/feature/output/render/q049.0/shots/q049.0_s002.0/main-v001/q049.0_s002.0-main-v001-beauty.%04d.png
Did not find pair of exr and jpg: N:/kardemommeby/feature/output/render/q049.0/shots/q049.0_s003.0/main-v001/q049.0_s003.0-main-v001-beauty.%04d.png
Did not find pair of exr and jpg: N:/kardemommeby/feature/output/render/q049.0/shots/q049.0_s004.0/main-v001/q049.0_s004.0-main-v001-beauty.%04d.png
Did not find pair of exr and jpg: N:/kardemommeby/feature/output/render/q049.0/shots/q049.0_s005.0/main-v001/q049.0_s005.0-main-v001-beauty.%04d.png
Did not find pair of exr and jpg: N:/kardemommeby/feature/output/render/q049.0/shots/q049.0_s006.0/main-v001/q049.0_s006.0-main-v001-beauty.%04d.png
Did not find pair of exr and jpg: N:/kardemommeby/feature/output/render/q049.0/shots/q049.0_s007.0/main-v001/q049.0_s007.0-main-v001-beauty.%04d.png
Did not find pair of exr and jpg: N:/kardemommeby/feature/output/render/q049.0/shots/q049.0_s008.0/main-v001/q049.0_s008.0-main-v001-beauty.%04d.png
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q058.0/shots/q058.0_s004.0/char-v001/q058.0_s004.0-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/preview/q058.0/shots/q058.0_s004.0/main-v002/q058.0_s004.0-main-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q058.0/shots/q058.0_s005.0/char-v001/q058.0_s005.0-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/preview/q058.0/shots/q058.0_s005.0/main-v002/q058.0_s005.0-main-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q058.0/shots/q058.0_s006.0/char-v001/q058.0_s006.0-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/preview/q058.0/shots/q058.0_s006.0/main-v002/q058.0_s006.0-main-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q058.0/shots/q058.0_s007.0/char_butcher-v001/q058.0_s007.0-char_butcher-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/preview/q058.0/shots/q058.0_s007.0/main-v002/q058.0_s007.0-main-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q058.0/shots/q058.0_s008.0/char-v001/q058.0_s008.0-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/preview/q058.0/shots/q058.0_s008.0/main-v002/q058.0_s008.0-main-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q058.0/shots/q058.0_s009.0/char_butcher-v001/q058.0_s009.0-char_butcher-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/preview/q058.0/shots/q058.0_s009.0/main-v002/q058.0_s009.0-main-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q058.0/shots/q058.0_s010.0/char-v001/q058.0_s010.0-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/preview/q058.0/shots/q058.0_s010.0/main-v002/q058.0_s010.0-main-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q058.0/shots/q058.0_s011.0/char_butcher-v001/q058.0_s011.0-char_butcher-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/preview/q058.0/shots/q058.0_s011.0/main-v002/q058.0_s011.0-main-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q058.0/shots/q058.0_s012.0/char-v001/q058.0_s012.0-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/preview/q058.0/shots/q058.0_s012.0/main-v002/q058.0_s012.0-main-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q058.0/shots/q058.0_s013.0/char_butcher-v001/q058.0_s013.0-char_butcher-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/preview/q058.0/shots/q058.0_s013.0/main-v002/q058.0_s013.0-main-v002.%05d.exr
exr/jpg frames mismatch (59/11): N:/kardemommeby/feature/output/render/q058.0/shots/q058.0_s014.0/char-v002/q058.0_s014.0-char-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/preview/q058.0/shots/q058.0_s014.0/main-v002/q058.0_s014.0-main-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q058.0/shots/q058.0_s015.0/char-v001/q058.0_s015.0-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/preview/q058.0/shots/q058.0_s015.0/main-v002/q058.0_s015.0-main-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q058.0/shots/q058.0_s016.0/char_bg-v001/q058.0_s016.0-char_bg-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/preview/q058.0/shots/q058.0_s016.0/main-v002/q058.0_s016.0-main-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q058.0/shots/q058.0_s017.0/char_butcher-v001/q058.0_s017.0-char_butcher-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/preview/q058.0/shots/q058.0_s017.0/main-v002/q058.0_s017.0-main-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q058.0/shots/q058.0_s021.0/char-v001/q058.0_s021.0-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/preview/q058.0/shots/q058.0_s021.0/main-v002/q058.0_s021.0-main-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q058.0/shots/q058.0_s022.0/char-v001/q058.0_s022.0-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/preview/q058.0/shots/q058.0_s022.0/main-v002/q058.0_s022.0-main-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q058.0/shots/q058.0_s023.0/char-v001/q058.0_s023.0-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/preview/q058.0/shots/q058.0_s023.0/main-v002/q058.0_s023.0-main-v002.%05d.exr
exr/jpg frames mismatch (129/119): N:/kardemommeby/feature/output/render/q058.0/shots/q058.0_s024.0/char-v002/q058.0_s024.0-char-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/preview/q058.0/shots/q058.0_s024.0/main-v002/q058.0_s024.0-main-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q062.5/shots/q062.5_s009.0/char_book-v001/q062.5_s009.0-char_book-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q062.5/shots/q062.5_s010.0/char_book-v001/q062.5_s010.0-char_book-v001.%05d.exr
exr/jpg frames mismatch (49/47): N:/kardemommeby/feature/output/render/q062.5/shots/q062.5_s011.0/char_baker-v003/q062.5_s011.0-char_baker-v003.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q062.5/shots/q062.5_s012.0/char_book-v001/q062.5_s012.0-char_book-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q062.5/shots/q062.5_s014.0/char_book-v001/q062.5_s014.0-char_book-v001.%05d.exr
exr/jpg frames mismatch (6/3): N:/kardemommeby/feature/output/render/q062.5/shots/q062.5_s015.0/char-v002/q062.5_s015.0-char-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q062.5/shots/q062.5_s027.0/char-v001/q062.5_s027.0-char-v001.%05d.exr
exr/jpg frames mismatch (82/80): N:/kardemommeby/feature/output/render/q062.5/shots/q062.5_s032.0/char-v002/q062.5_s032.0-char-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q062.5/shots/q062.5_s036.0/char-v001/q062.5_s036.0-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q062.5/shots/q062.5_s038.0/char-v001/q062.5_s038.0-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q062.5/shots/q062.5_s042.0/char-v008/q062.5_s042.0-char-v008.%05d.exr
exr/jpg frames mismatch (88/87): N:/kardemommeby/feature/output/render/q062.5/shots/q062.5_s048.0/char-v003/q062.5_s048.0-char-v003.%05d.exr
exr/jpg frames mismatch (139/137): N:/kardemommeby/feature/output/render/q062.5/shots/q062.5_s049.0/char_fg-v002/q062.5_s049.0-char_fg-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q062.5/shots/q062.5_s050.0/char-v001/q062.5_s050.0-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q062.5/shots/q062.5_s054.0/char-v001/q062.5_s054.0-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q062.5/shots/q062.5_s056.0/char-v001/q062.5_s056.0-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q063.0/shots/q063.0_s005.0/char-v002/q063.0_s005.0-char-v002.%05d.exr
exr/jpg frames mismatch (88/48): N:/kardemommeby/feature/output/render/q063.0/shots/q063.0_s006.0/char-v002/q063.0_s006.0-char-v002.%05d.exr
exr/jpg frames mismatch (139/35): N:/kardemommeby/feature/output/render/q063.0/shots/q063.0_s007.0/char-v002/q063.0_s007.0-char-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/preview/q065.0/shots/q065.0_s009.0/main-v001/q065.0_s009.0-main-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q065.3/shots/q065.3_s001.0/char_water-v002/q065.3_s001.0-char_water-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q065.3/shots/q065.3_s002.0/char-v002/q065.3_s002.0-char-v002.%05d.exr
exr/jpg frames mismatch (54/51): N:/kardemommeby/feature/output/render/q065.3/shots/q065.3_s003.0/char_jonatan-v001/q065.3_s003.0-char_jonatan-v001.%05d.exr
exr/jpg frames mismatch (205/192): N:/kardemommeby/feature/output/render/q065.3/shots/q065.3_s005.0/char-v002/q065.3_s005.0-char-v002.%05d.exr
exr/jpg frames mismatch (91/1): N:/kardemommeby/feature/output/render/q065.3/shots/q065.3_s006.0/char-v002/q065.3_s006.0-char-v002.%05d.exr
exr/jpg frames mismatch (20/1): N:/kardemommeby/feature/output/render/q065.3/shots/q065.3_s007.0/char-v002/q065.3_s007.0-char-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/preview/q065.3/shots/q065.3_s009.0/main-v003/q065.3_s009.0-main-v003.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q065.3/shots/q065.3_s010.0/main-v004/q065.3_s010.0-main-v004.%05d.exr
exr/jpg frames mismatch (18/17): N:/kardemommeby/feature/output/preview/q065.3/shots/q065.3_s012.0/main-v002/q065.3_s012.0-main-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q065.7/shots/q065.7_s023.0/char-v001/q065.7_s023.0-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/preview/q065.7/shots/q065.7_s023.0/main-v004/q065.7_s023.0-main-v004.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q065.7/shots/q065.7_s026.0/char-v007/q065.7_s026.0-char-v007.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q065.7/shots/q065.7_s027.0/char-v001/q065.7_s027.0-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q065.7/shots/q065.7_s032.0/vol-v003/q065.7_s032.0-vol-v003.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q065.7/shots/q065.7_s034.0/char-v001/q065.7_s034.0-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q065.7/shots/q065.7_s035.0/char-v001/q065.7_s035.0-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q065.7/shots/q065.7_s043.0/char-v001/q065.7_s043.0-char-v001.%05d.exr
exr/jpg frames mismatch (69/2): N:/kardemommeby/feature/output/render/q065.7/shots/q065.7_s046.0/char-v006/q065.7_s046.0-char-v006.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q065.7/shots/q065.7_s047.0/char-v002/q065.7_s047.0-char-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/preview/q065.7/shots/q065.7_s054.0/main-v002/q065.7_s054.0-main-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/preview/q065.7/shots/q065.7_s055.0/main-v001/q065.7_s055.0-main-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q065.7/shots/q065.7_s063.0/char-v001/q065.7_s063.0-char-v001.%05d.exr
exr/jpg frames mismatch (139/138): N:/kardemommeby/feature/output/render/q065.7/shots/q065.7_s064.0/char-v001/q065.7_s064.0-char-v001.%05d.exr
Did not find pair of exr and jpg: N:/kardemommeby/feature/output/render/q204.0/shots/q204.0_s001.0/main-v001/q204.0_s001.0-main-v001-beauty.%04d.exr
Did not find pair of exr and jpg: N:/kardemommeby/feature/output/preview/q204.0/shots/q204.0_s001.0/preview-v002/q204.0_s001.0-preview-v002-beauty.%04d.exr
Did not find pair of exr and jpg: N:/kardemommeby/feature/output/render/q204.0/shots/q204.0_s002.0/main-v001/q204.0_s002.0-main-v001-beauty.%04d.exr
Did not find pair of exr and jpg: N:/kardemommeby/feature/output/preview/q204.0/shots/q204.0_s002.0/preview-v001/q204.0_s002.0-preview-v001-beauty.%04d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q009.0/shots/q009.0_s008.5/char_line02-v002/q009.0_s008.5-char_line02-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q012.0/shots/q012.0_s006.5/char_mask-v004/q012.0_s006.5-char_mask-v004.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q012.0/shots/q012.0_s015.0/char_mask-v003/q012.0_s015.0-char_mask-v003.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q021.0/shots/q021.0_s004.5/char-v002/q021.0_s004.5-char-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q032.0/shots/q032.0_s001.0/char_baker-v001/q032.0_s001.0-char_baker-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q032.0/shots/q032.0_s002.0/char-v001/q032.0_s002.0-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q032.0/shots/q032.0_s004.0/char_baker-v001/q032.0_s004.0-char_baker-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/preview/q032.0/shots/q032.0_s004.0/main-v002/q032.0_s004.0-main-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q032.0/shots/q032.0_s006.0/char_baker-v001/q032.0_s006.0-char_baker-v001.%05d.exr
exr/jpg frames mismatch (7/155): N:/kardemommeby/feature/output/render/q033.0/shots/q033.0_s001.0/char-v002/q033.0_s001.0-char-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q033.0/shots/q033.0_s002.0/char-v002/q033.0_s002.0-char-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q033.0/shots/q033.0_s003.0/char-v003/q033.0_s003.0-char-v003.%05d.exr
exr/jpg frames mismatch (25/17): N:/kardemommeby/feature/output/render/q033.0/shots/q033.0_s010.0/char-v001/q033.0_s010.0-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q033.0/shots/q033.0_s013.0/char-v003/q033.0_s013.0-char-v003.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q033.0/shots/q033.0_s014.0/char-v002/q033.0_s014.0-char-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q033.0/shots/q033.0_s016.0/char-v001/q033.0_s016.0-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q033.0/shots/q033.0_s017.0/char-v001/q033.0_s017.0-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q033.0/shots/q033.0_s018.0/char-v001/q033.0_s018.0-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q033.0/shots/q033.0_s019.0/char_lamp-v001/q033.0_s019.0-char_lamp-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q033.0/shots/q033.0_s020.0/char-v001/q033.0_s020.0-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q033.0/shots/q033.0_s021.0/char-v001/q033.0_s021.0-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q033.0/shots/q033.0_s022.0/char_bg-v001/q033.0_s022.0-char_bg-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q033.0/shots/q033.0_s024.0/char_bg-v001/q033.0_s024.0-char_bg-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q310.0/shots/q310.0_s001.0/BG-v002/q310.0_s001.0-BG-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q004.0/shots/q004.0_s001.3/char-v002/q004.0_s001.3-char-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q004.0/shots/q004.0_s001.5/char-v002/q004.0_s001.5-char-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q004.0/shots/q004.0_s007.5/char_bastian-v002/q004.0_s007.5-char_bastian-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q004.0/shots/q004.0_s007.7/char_tram-v002/q004.0_s007.7-char_tram-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q018.0/shots/q018.0_s004.5/shadow_contact-v002/q018.0_s004.5-shadow_contact-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q018.0/shots/q018.0_s010.5/shadow_contact-v001/q018.0_s010.5-shadow_contact-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q018.0/shots/q018.0_s023.7/shadow_contact-v002/q018.0_s023.7-shadow_contact-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q018.0/shots/q018.0_s040.5/char_line02-v001/q018.0_s040.5-char_line02-v001.%05d.exr
exr/jpg frames mismatch (41/3): N:/kardemommeby/feature/output/render/q007.7/shots/q007.7_s010.3/shadow_contact-v001/q007.7_s010.3-shadow_contact-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q007.0/shots/q007.0_s006.7/char-v001/q007.0_s006.7-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q065.7/shots/q065.7_s066.3/main-v002/q065.7_s066.3-main-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q065.3/shots/q065.3_s004.5/char-v001/q065.3_s004.5-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q073.0/shots/q073.0_s010.0/setExtension-v001/q073.0_s010.0-setExtension-v001.%05d.exr
exr/jpg frames mismatch (22/1): N:/kardemommeby/feature/output/render/q007.7/shots/q007.7_s011.5/shadow_contact-v001/q007.7_s011.5-shadow_contact-v001.%05d.exr
Did not find pair of exr and jpg: N:/kardemommeby/feature/output/render/q204.0/shots/q204.0_s003.0/main-v001/q204.0_s003.0-main-v001-beauty.%04d.exr
exr/jpg frames mismatch (64/46): N:/kardemommeby/feature/output/render/q065.0/shots/q065.0_s000.5/main-v001/q065.0_s000.5-main-v001.%05d.exr
Did not find pair of exr and jpg: N:/kardemommeby/feature/output/render/q204.0/shots/q204.0_s004.0/main-v001/q204.0_s004.0-main-v001-beauty.%04d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q016.0/shots/q016.0_s001.5/char_bastian-v001/q016.0_s001.5-char_bastian-v001.%05d.exr
exr/jpg frames mismatch (51/50): N:/kardemommeby/feature/output/render/q012.0/shots/q012.0_s000.5/char_line03-v001/q012.0_s000.5-char_line03-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q012.0/shots/q012.0_s015.7/char_mask-v003/q012.0_s015.7-char_mask-v003.%05d.exr
exr/jpg frames mismatch (153/151): N:/kardemommeby/feature/output/preview/q002.5/shots/q002.5_s001.0/main-v004/q002.5_s001.0-main-v004.%05d.exr
exr/jpg frames mismatch (55/54): N:/kardemommeby/feature/output/render/q002.5/shots/q002.5_s006.0/shadow_contact-v002/q002.5_s006.0-shadow_contact-v002.%05d.exr
exr/jpg frames mismatch (198/197): N:/kardemommeby/feature/output/render/q002.5/shots/q002.5_s010.0/shadow_contact-v002/q002.5_s010.0-shadow_contact-v002.%05d.exr
Did not find pair of exr and jpg: N:/kardemommeby/feature/output/render/q009.0/shots/q009.0_s021.5/shadow_direct-v006/q009.0_s021.5-shadow_direct-v006.%05d.exr
exr/jpg frames mismatch (295/280): N:/kardemommeby/feature/output/preview/q007.0/shots/q007.0_s004.9/main-v002/q007.0_s004.9-main-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q004.0/shots/q004.0_s000.7/char-v004/q004.0_s000.7-char-v004.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q058.0/shots/q058.0_s017.2/char_bg-v001/q058.0_s017.2-char_bg-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/preview/q058.0/shots/q058.0_s017.2/main-v002/q058.0_s017.2-main-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q058.0/shots/q058.0_s018.5/char_butcher-v001/q058.0_s018.5-char_butcher-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/preview/q058.0/shots/q058.0_s018.5/main-v002/q058.0_s018.5-main-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q058.0/shots/q058.0_s019.5/char-v001/q058.0_s019.5-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/preview/q058.0/shots/q058.0_s019.5/main-v002/q058.0_s019.5-main-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q058.0/shots/q058.0_s020.5/char-v001/q058.0_s020.5-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/preview/q058.0/shots/q058.0_s020.5/main-v002/q058.0_s020.5-main-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q310.0/shots/q310.0_s002.0/BG-v002/q310.0_s002.0-BG-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q310.0/shots/q310.0_s003.0/BG-v004/q310.0_s003.0-BG-v004.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q033.0/shots/q033.0_s020.5/char-v001/q033.0_s020.5-char-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q310.0/shots/q310.0_s004.0/BG-v003/q310.0_s004.0-BG-v003.%05d.exr
Did not find pair of exr and jpg: N:/kardemommeby/feature/output/render/q009.0/shots/q009.0_s009.6/shadow_contact-v007/q009.0_s009.6-shadow_contact-v007.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q062.5/shots/q062.5_s013.3/char-v003/q062.5_s013.3-char-v003.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q062.5/shots/q062.5_s013.5/char-v003/q062.5_s013.5-char-v003.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q014.0/shots/q014.0_s007.0/char_lineChar01-v004/q014.0_s007.0-char_lineChar01-v004.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q221.0/shots/q221.0_s001.0/main-v001/q221.0_s001.0-main-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q310.0/shots/q310.0_s005.0/BG-v001/q310.0_s005.0-BG-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q310.0/shots/q310.0_s006.0/BEARD-v002/q310.0_s006.0-BEARD-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q310.0/shots/q310.0_s007.0/BG-v001/q310.0_s007.0-BG-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q310.0/shots/q310.0_s008.0/BG-v001/q310.0_s008.0-BG-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q310.0/shots/q310.0_s009.0/BG-v001/q310.0_s009.0-BG-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q310.0/shots/q310.0_s010.0/BG-v001/q310.0_s010.0-BG-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q310.0/shots/q310.0_s011.0/BG-v001/q310.0_s011.0-BG-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q310.0/shots/q310.0_s012.0/BG-v001/q310.0_s012.0-BG-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q310.0/shots/q310.0_s013.0/BG-v001/q310.0_s013.0-BG-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q310.0/shots/q310.0_s014.0/BG-v001/q310.0_s014.0-BG-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q310.0/shots/q310.0_s015.0/BG-v004/q310.0_s015.0-BG-v004.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q310.0/shots/q310.0_s016.0/BG-v001/q310.0_s016.0-BG-v001.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q310.0/shots/q310.0_s017.0/BG-v002/q310.0_s017.0-BG-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q310.0/shots/q310.0_s018.0/BG-v002/q310.0_s018.0-BG-v002.%05d.exr
this_is_just_fucking_madness 1: N:/kardemommeby/feature/output/render/q310.0/shots/q310.0_s019.0/BG-v002/q310.0_s019.0-BG-v002.%05d.exr
"""
##	"""
##	rekorden 891
##	elkompis 108
##	supersilly_pilot 5
##	likefintsomfor 2
##	accellerator 12
##	aukrust_preshow 21
##	battlefield 5
##	traktorbanen 172
##	aukrustdoku 198
##	2020_partnertrailer 124
##	"""
##	from qshot.sql.model import Version
##	projects = 'kardemommeby heltsuper'.split(' ')
##	projects = 'rekorden elkompis supersilly_pilot likefintsomfor accellerator aukrust_preshow battlefield traktorbanen aukrustdoku 2020_partnertrailer'.split(' ')
##	versions = Version.find(Version.projectname.in_(projects),
##							#Version.id.in_([197573]),
##							Version._filetypes=='exr',
##							#Version.tagstr!='exr ok',
##							joinedload=['shot'],
##							precommit=False)
##	shots = {v.shot.id: v.shot for v in versions}
##
##	found_versions = []
##	for shotname in sorted(shots):
##		for step in ['render', 'preview']:
##			try:
##				result = scan_shot(versions[0].project, shots[shotname], step, metadata={})
##				found_versions.extend(result)
##			except Exception as err:
##				print(repr(err))
##	found_versions
##	time.sleep(600)