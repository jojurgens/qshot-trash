from __future__ import print_function, division
import os,sys
import time
import datetime as dt
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

from qshot import Path, _entity_hash
import qshot.config
qshot.config.RAISE_ON_THUMBNAIL_FAIL = True
import qshot.api as api
import qshot.thumbnail.modify_thumbnail as modify_thumbnail
from qshot.sql.model import Version
from qshot import Path
LOG = Path(r'S:\pipeline\qscripts\logs\maintenance\log.txt')\
    .append_date(now=True, format='%Y-%m-%d')

def _hash(ent):
	return '%s/%i' % (ent['code'], ent['id'])

CALLBACK_RESULTS = {'error': [], 'success': []}
def thumbnail_callback(result, **data):
	CALLBACK_RESULTS.setdefault(result, [])
	CALLBACK_RESULTS[result].append(data)
# print([int(x['entity']['id']) for x in CALLBACK_RESULTS['error']])

IGNORE = [46911, 46912, 46991, 46765, 47548, 40664, 40901, 40900, 40899, 40280, 40897, 46066, 46087, 47456, 48666, 45434, 40501, 40741,
          40765, 40491, 40789, 45737, 48502, 40536,40732, 40539, 43710, 40532,
		  148098, 148101, 148296, 148302, 148547, 183159, 186889, 148742, 148966, 179531, 167297, 185464, 185467, 162482,
		  179830, 187819, 186734, 161348, 180433, 183024, 163058, 163278, 163695, 181035, 163715, 181053, 163810, 181236, 182672,
		  163952, 181239, 182675, 181402, 167423,

		  # traktorbanen
		  ##179929, 181416, 180258, 180618, 182851, 179985, 180917, 181377, 181378, 181563, 181845, 182278, 182815, 183165, 184062,
		  ##184072, 184073, 184077, 184635, 184636, 184751, 179930, 181339, 180217, 180651, 182850, 179986, 180916, 181375, 181376,
		  ##181560, 181844, 182277, 182812, 183258, 183910, 184078, 184746, 179932, 181414, 180259, 180650, 182849, 179988, 180918,
		  ##182214, 181373, 181374, 181557, 181843, 182216, 182217, 182276, 182810, 184060, 184061, 184121, 184748, 184807, 179933,
		  ##181417, 180260, 180649, 182848, 179989, 181090, 182212, 181371, 181372, 181555, 181842, 182213, 182275, 182808, 184081,
		  ##184818, 179934, 181451, 180261, 180671, 182847, 179990, 184749, 181369, 181370, 181552, 181841, 182274, 182806, 184059,
		  ##184135, 184750, 179935, 181456, 180262, 180670, 182846, 179991, 185736, 185737, 181367, 181368, 181549, 181670, 181671,
		  ##181840, 182273, 182804, 184127, 184752, 179936, 181455, 180251, 180669, 182845, 179992, 181365, 181366, 181546, 181669,
		  ##181839, 181857, 182272, 182802, 184122, 184123, 184753, 179937, 181457, 180263, 180668, 182844, 179993, 181363, 181364,
		  ##181543, 181668, 181838, 182271, 182800, 184134, 184760, 179938, 181515, 180218, 181338, 182843, 179994, 181336, 181337,
		  ##181540, 181837, 182211, 182230, 182270, 182798, 184133, 184776, 179939, 181517, 180253, 181311, 182842, 179995, 181361,
		  ##181362, 181537, 181836, 182269, 182796, 184132, 184799, 179940, 181518, 180264, 180646, 182841, 179996, 181359, 181360,
		  ##181534, 181835, 182268, 182794, 184131, 184826, 179941, 181519, 180265, 181310, 185141, 179997, 181357, 181358, 181531,
		  ##181834, 182267, 182792, 184130, 184825, 185140, 185754, 179942, 181566, 180304, 180325, 183129, 180042, 181494, 181642,
		  ##181983, 181984, 182266, 182840, 184396, 184415, 184814, 181569, 180305, 180329, 183043, 180045, 181493, 181639, 181981,
		  ##181982, 182265, 182853, 184395, 184419, 184811, 179943, 181567, 180302, 180328, 183042, 180043, 181492, 181636, 181979,
		  ##181980, 182264, 184389, 184416, 184806, 179944, 181568, 180295, 180323, 183041, 180044, 180663, 180667, 181633, 181977,
		  ##181978, 182263, 182852, 184402, 184418, 184813, 179945, 182027, 181679, 181335, 184821, 181318, 182009, 182260, 183725,
		  ##184406, 184633, 184809, 179946, 183472, 181678, 181497, 184822, 181319, 182008, 182259, 182327, 183724, 184409, 184808,
		  ##179947, 183473, 181692, 181333, 184820, 181320, 182007, 182258, 183727, 184410, 184620, 184810, 179948, 183474, 181693,
		  ##181334, 184827, 181321, 182004, 182257, 182326, 183728, 184411, 184632, 184812, 179949, 183471, 181694, 181705, 184819,
		  ##181322, 182003, 182256, 183730, 184417, 184824, 184815, 179950, 181870, 181735, 181496, 183040, 181324, 181959, 181929,
		  ##181961, 181924, 181925, 182210, 182255, 182818, 184058, 184816, 179951, 181847, 181785, 181495, 183039, 181325, 181960,
		  ##181930, 181962, 181919, 181920, 182208, 182209, 182254, 182817, 183985, 184817, 179952, 181833, 181786, 181452, 183038,
		  ##181326, 181915, 182205, 182206, 182207, 182253, 182816, 183252, 184129, 184823, 181283, 181315
		  ]

FUCKBALLS = []
def create_missing_thumbnails(projectname, check_exists=False): # create_missing_thumbnails_and_fiomstrips() is kind\a long, right?
	print("create_missing_thumbnails('%s')" % projectname)
	# We don't have link_type on Version?
	versions = api._fnd('Version',
						[#['take_id', 'is', None],
						 ['projectname', 'is', projectname]])

	missing = {k: [] for k in ('both', 'thumb', 'strip')}
	outdated = {k: [] for k in ('both', 'thumb', 'strip')}

	for v in versions:
		if v.id in IGNORE:
			continue
		#if v.length == 1: # huh, not thumbnail?
		#	continue # FIXME: Generate single frame thumb here
		FUCKBALLS.append(v.id)
		match_length = True
		thumb = v.thumbnail

		if not thumb:
			if not v['_thumbnail']:
				print('Empty: ' + _hash(v))
				missing['both'].append(v)

		elif 'source_in' not in thumb:
			print('Missing source_in on ' + _hash(v))
			missing['strip'].append(v)
			missing['thumb'].append(v)

		else:
			thumb_path = _thumb_path(thumb)
			strip_path = _filmstrip_path(thumb)
			if check_exists:
				# First check if files exist on disk - no ppoint checking other tings otherwise
				thumb_exists = thumb_path.exists() if thumb_path else False
				strip_exists = strip_path.exists() if strip_path else False
				if not thumb_exists and not strip_exists:
					missing['both'].append(v)
					continue
				elif not thumb_exists:
					print('Missing thumbnail %s on %s' % (thumb_path, _hash(v)))
					missing['thumb'].append(v)
					#print v, thumb_path
				elif not strip_exists and (v['length'] or 0) > 3:
					missing['strip'].append(v)
				continue

			if thumb['source_in'] != v.source_in or thumb['source_out'] != v.source_out:
				##if v[qshot._LINKTYPE]=='Slate':
				##	# If version is really long, we'll asssume it's a moco.
				##	# Otherwise, we don't really want a filmstrip on it.
				##	# Just ignore for now
				##	continue
				print('thumb.source_out != v.source_out - %s - thmb: %s, v: %s'
					  % (_hash(v), (thumb['source_out']-thumb['source_in']+1),  (v.source_out-v.source_in+1)))
				outdated['strip'].append(v)

			thumb_dates = {
				'v_hash': _hash(v),
				'v_date': v['newest'].strftime('%Y-%m-%d %H:%M:%S'),
				'thumb_old': False, 'thumb_date': None, 'thumb_datestr': '',
				'strip_old': False, 'strip_date': None, 'strip_datestr': ''}

			for what in ('thumb', 'strip'):
				key = 'thumbnail_created_at' if what=='thumb' else 'filmstrip_created_at'
				if thumb.get(key):
					thumb_dates[what+'_date'] = date = thumb[key]
					if isinstance(date, basestring):
						date = dt.datetime.strptime(date.split('.')[0], '%Y-%m-%d %H:%M:%S')
					thumb_dates[what+'_old'] = v['newest'] > date
					thumb_dates[what+'_date'] = date
					thumb_dates[what+'_datestr'] = date.strftime('%Y-%m-%d %H:%M:%S')
					#print('%s\n%s\n' % (v['newest'].strftime('%Y-%m-%d %H:%M:%S'),
					#					date.strftime('%Y-%m-%d %H:%M:%S')))

			if thumb_dates['thumb_old'] and thumb_dates['strip_old']:
				#print('old both: %s' % _hash(v))
				print('\nold both: {v_hash}'
					  '\n\tv: {v_date}'
					  '\n\tt: {thumb_datestr}'
					  '\n\ts: {strip_datestr}, {thumb_old}'
					  .format(**thumb_dates))
				outdated['both'].append(v)
			else:
				for what in ('thumb', 'strip'):
					if thumb_dates[what+'_old']:
						print(('\nold %s: {v_hash}'
							  '\n\tv: {v_date}'
							  '\n\tt: {%s_datestr}, {thumb_old}' % (what, what)).format(**thumb_dates))
						#rint('old {what}: {v}\n'
						#	  '\n\t{v_newest}\n\t{thumb_date}, {is_old}'
						#	  .format(what=what, v=_hash(v),
						#			  v_newest = v['newest'].strftime('%Y-%m-%d %H:%M:%S'),
						#			  thumb_date = thumb_dates[what+'_datestr'],
						#			  is_old = v['newest'] > thumb_dates[what+'_date']))
						outdated[what].append(v)

	for listofthings in (missing, outdated):
		for v in listofthings['both']:
			modify_thumbnail.refresh_thumbnails2('Version', v,
												 thumbnail_callback = thumbnail_callback,
												 refresh_thumbnail=True,
												 refresh_filmstrip=True)
		for what in ('strip', 'thumb'):
			for v in listofthings[what]:
				if v not in listofthings['both']:
					modify_thumbnail.refresh_thumbnails2('Version', v,
														  refresh_thumbnail=what=='thumb',
														  refresh_filmstrip=what=='strip')
	[x['id'] for x in missing['both']+missing['thumb']+missing['strip']]
	return missing

def _thumb_path(thumb):
	thumb_path = thumb.get('thumbnail_path', '')
	if '%' in thumb_path:
		if isinstance(thumb['thumbnail_sizes'], basestring):
			thumb['thumbnail_sizes'] = thumb['thumbnail_sizes'].split(',')
		size = int(thumb['thumbnail_sizes'][0])
		thumb_path = thumb_path % size
	return Path(thumb_path)

def _filmstrip_path(thumb):
	filmstrip = thumb.get('filmstrip_path', '')
	if filmstrip:
		if '%' not in filmstrip:
			filmstrip # breakpoint
		else:
			filmstrip = Path(filmstrip % 320)
	return Path(filmstrip)

def update_thumbdata(projectname):
	print("update_thumbdata('%s')" % projectname)
	# We don't have link_type on Version?
	versions = api._fnd('Version',
						[['projectname', 'is', projectname]])
	missing = {k: [] for k in ('both', 'thumb', 'strip')}

	for v in versions:
		thumb = v.thumbnail
		#print(thumb['thumbnail_sizes'])
		if isinstance(thumb.get('thumbnail_sizes'), list):
			thumb['thumbnail_sizes'] = ','.join(map(str, thumb['thumbnail_sizes']))
			v.setattr('_thumbnail', unicode(thumb))

		stuff_missing = False
		if not thumb:
			continue

		else:
			thumb_path = _thumb_path(thumb)
			strip_path = _filmstrip_path(thumb)
			thumb_exists = thumb_path.exists() if thumb_path else None
			strip_exists = strip_path.exists() if strip_path else None

			if (thumb_exists, strip_exists) == (False, False):
				stuff_missing = True
				thumb = None
				missing['both'].append(v)
			elif thumb_exists is False:
				stuff_missing = True
				[thumb.pop(k) for k in thumb.keys() if k.startswith('thunbnail')]
				missing['strip'].append(v)
			elif strip_exists is False:
				stuff_missing = True
				[thumb.pop(k) for k in thumb.keys() if k.startswith('filmstrip')]
				missing['strip'].append(v)

			if stuff_missing:
				if not thumb:
					v.setattr('_thumbnail', None)
				else:
					if isinstance(thumb['thumbnail_sizes'], list):
						thumb['thumbnail_sizes'] = ','.join(map(str, thumb['thumbnail_sizes']))
					v.setattr('_thumbnail', unicode(thumb))
					v._thumbnail = unicode(thumb)

	v.commit()
	return missing


def main(projectname, check_exists=False):
	tm = time.time()

	now = dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
	LOG.write('\n%s - create_missing_thumbnails %s'  % (now, projectname), append=True)
	create_missing_thumbnails(projectname, check_exists)
	LOG.write(' - %s' % round(time.time()-tm, 3), append=True)

	import qshot.thumbnail
	ERRORS = qshot.thumbnail._ERRORS
	ERRORS

def _argparse():
	import argparse
	parser = argparse.ArgumentParser()
	parser.add_argument('-p', '--projects',
						type=lambda x: x.split(','),
						help='Check thumbnails on specific projects (comma separated list)')
	parser.add_argument('-k', '--kardemommeby', action='store_true',
						help='Check thumbnails on Kardemommeby')
	parser.add_argument('-a', '--all', action='store_true',
						help='Check all active projects')
	parser.add_argument('-a2', '--all2', action='store_true',
						help='Check all active projects except Kardemommeby')
	parser.add_argument('-ex', '--check_exists', action='store_true',
						help='Check if thumbnail files exist on disk (slow)')
	parser.add_argument('-sl', '--sleep', type=int, default=0,
						help='Sleep n seconds before running again')
	return parser

if __name__=='__main__':
	tm = time.time()
	while 1:
		args = _argparse().parse_args()
		exists = args.check_exists
		if args.projects:
			for prj in args.projects:
				main(prj, exists)
				#update_thumbdata(prj)
		elif args.kardemommeby:
			main('kardemommeby', exists)
		else:
			if args.all2:
				projects = api.find('Project', [['status', 'is', 'Active'],
												['code', 'is_not', ['kardemommeby']]])
			else:
				projects = api.find('Project', status='Active')
			for prj in projects:
				main(prj['code'], exists)

		print('Checked thumbnails in %.1f minutes' % ((time.time()-tm) / 60))
		if args.sleep:
			print('Sleeping for %i seconds before running again' % args.sleep)
			time.sleep(args.sleep)
		else:
			break



