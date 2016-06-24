from math import floor

OFFSET_SHOT = 1001
OFFSET_MINIMUM_GAP = 100
OFFSET_START_ON_HUNDRED = True
MINUS_ONE = 1
ZERO = 0

try:
	import pymel.all as p
except:
	p = None

class MayaRefactor(object):

def set_shot_offset(SHOTS,
                    offset_value = OFFSET_SHOT,
                    offset_start_on_hundred = OFFSET_START_ON_HUNDRED,
                    offset_minimum_value = OFFSET_MINIMUM_GAP,
                    offset_start_on_hundred_plus_one = True,
                    **swallow):
	options = {'offset_shot':      offset_value,
               'start_on_100':     offset_start_on_hundred,
               'minimum_gap':      offset_minimum_value,
               'start_on_101':     offset_start_on_hundred_plus_one}
	if options['start_on_101'] and not options['start_on_100']:
		options['start_on_100'] = True
	plus_one = 1 if (options['start_on_100'] and options['start_on_101']) else 0

	def set_values(s, cut_in, cut_out):
		##print s['name'], s['cut_in'], s['cut_out'], cut_in, cut_out
		if (cut_in, cut_out) == (None, None):
			s['cut_in']  = s['cut_in_orig']
			s['cut_out'] = s['cut_out_orig']
		else:
			s['cut_in']  = cut_in
			s['cut_out'] = cut_out

	# first reset previous changes
	for i, s in enumerate(SHOTS):
		if 'cut_in_orig' not in s:
			s['cut_in_orig'] = s['cut_in']
			s['cut_out_orig'] = s['cut_out']
		#set_values(s, None, None)
		s['cut_order'] = i
	del(i, s)

	# ----------------------------------------------------------------------
	# APPLY OFFSET
	if options['offset_shot'] is not None:
		options['offset_shot'] = options['offset_shot'] - SHOTS[0]['cut_in']
		for i, s in enumerate(SHOTS):
			set_values(s, s['cut_in_orig']+options['offset_shot'], s['cut_out_orig']+options['offset_shot'])
		del(i, s)

	# ----------------------------------------------------------------------
	# APPLY START ON HUNDRED
	if options['start_on_100']:
		for i, s in enumerate(SHOTS):
			if i==0 and options['offset_shot'] is not None:
				pass
			elif i==0:
				if s['cut_in'] < 100:
					set_values(s, 100+plus_one, s['cut_out']-s['cut_in'] + 100 + plus_one)

			else:
				previous_shot_out = SHOTS[i-1]['cut_out']
				push = int(floor((previous_shot_out + 100) / 100) * 100) + plus_one
				cut_out = push + (s['cut_out'] - s['cut_in'] + ZERO)
				set_values(s, push, cut_out)
				del(previous_shot_out, push, cut_out)
		del(i, s)

	# ----------------------------------------------------------------------
	# APPLY MINIMUM GAP
	if options['minimum_gap']:
		push = 0
		for i, s in enumerate(SHOTS):
			if i==0:
				continue
			elif i <= len(SHOTS):
				distance_to_prev = s['cut_in'] - SHOTS[i-1]['cut_out'] - MINUS_ONE
				#s['name'] += 'c: %s %s' % (s['cut_out'], s['cut_in'])

				if distance_to_prev <= options['minimum_gap'] + plus_one:
					push += options['minimum_gap']
					set_values(s, (s['cut_in']  + push), (s['cut_out'] + push))
				del(distance_to_prev)

			if options['start_on_100']:
				# have to push to hundred again if we applied minimum offset
				for i, s in enumerate(SHOTS):
					if i==0:
						pass
					else:
						previous_shot_out = SHOTS[i-1]['cut_out']
						push = int(floor((previous_shot_out + 100) / 100) * 100) + plus_one
						cut_out = push + (s['cut_out'] - s['cut_in'] + 0)
						if push - previous_shot_out < options['minimum_gap'] + -1:#wtf
							push += options['minimum_gap']
							cut_out += options['minimum_gap']
						set_values(s, push, cut_out)
						del(previous_shot_out, cut_out)
		del(i, s, push)

	# Calculate gaps between shots
	# We needed these when calculating audio offset - deprecate
	for i, s in enumerate(SHOTS):
		if i > 0:
			s['gap_before'] = s['cut_in'] - SHOTS[i-1]['cut_out'] - MINUS_ONE
		if i < len(SHOTS)-1:
			s['gap_after'] = SHOTS[i+1]['cut_in'] - s['cut_out'] - MINUS_ONE
	del(i)

	# wrapping up
	#[_set_duration_summary(s) for s in SHOTS]
	return SHOTS


TRANSLATE_KEYS = (
    ('cutOrder',          'cut_order'),
    #('name',              'name'),
    #('startTime',         'cut_in'), #
    ('start',             'cut_in'),
    #('endTime',           'cut_out'),
    ('end',               'cut_out'), #
    ('startTime_orig',    'cut_in_orig'),
    ('endTime_orig',      'cut_out_orig'),
    ('sequenceStartTime', 'edit_in'),
    ('sequenceEndTime',   'edit_out'),
    ('sequenceStartTime_orig', 'edit_in_orig'),
    ('sequenceEndTime_orig',   'edit_out_orig'),
    #('length',            'length'),
    #('mute',              'mute'),
    ('clipZeroOffset',    'zero_offset'),
    #('clip',              'clip'),
    ('clipOrig',          'clip_orig')
)

SHOTS = [
    {'code': u'q001.0_s001.0', 'cut_in':    0, 'cut_out':  158, 'clip_name': u'movie.mov',     'id': 'clipitem-26'},
    {'code': u'q001.0_s002.0', 'cut_in':  159, 'cut_out':  254, 'clip_name': u'movie.mov_001', 'id': 'clipitem-27'},
    {'code': u'q001.0_s003.0', 'cut_in':  255, 'cut_out':  288, 'clip_name': u'movie.mov_002', 'id': 'clipitem-28'},
    {'code': u'q001.0_s004.0', 'cut_in':  289, 'cut_out':  327, 'clip_name': u'movie.mov_003', 'id': 'clipitem-29'},
    {'code': u'q001.0_s005.0', 'cut_in':  328, 'cut_out':  379, 'clip_name': u'movie.mov_004', 'id': 'clipitem-30'},
    {'code': u'q001.0_s006.0', 'cut_in':  380, 'cut_out':  440, 'clip_name': u'movie.mov_005', 'id': 'clipitem-31'},
    {'code': u'q001.0_s007.0', 'cut_in':  441, 'cut_out':  501, 'clip_name': u'movie.mov_006', 'id': 'clipitem-32'},
    {'code': u'q001.0_s008.0', 'cut_in':  502, 'cut_out':  639, 'clip_name': u'movie.mov_007', 'id': 'clipitem-33'},
    {'code': u'q001.0_s009.0', 'cut_in':  640, 'cut_out':  667, 'clip_name': u'movie.mov_008', 'id': 'clipitem-34'},
    {'code': u'q001.0_s010.0', 'cut_in':  668, 'cut_out':  718, 'clip_name': u'movie.mov_009', 'id': 'clipitem-35'},
    {'code': u'q001.0_s011.0', 'cut_in':  719, 'cut_out':  798, 'clip_name': u'movie.mov_010', 'id': 'clipitem-36'},
    {'code': u'q001.0_s012.0', 'cut_in':  799, 'cut_out':  826, 'clip_name': u'movie.mov_011', 'id': 'clipitem-37'},
    {'code': u'q001.0_s013.0', 'cut_in':  827, 'cut_out':  876, 'clip_name': u'movie.mov_012', 'id': 'clipitem-38'},
    {'code': u'q001.0_s014.0', 'cut_in':  877, 'cut_out':  927, 'clip_name': u'movie.mov_013', 'id': 'clipitem-39'},
    {'code': u'q001.0_s015.0', 'cut_in':  928, 'cut_out': 1061, 'clip_name': u'movie.mov_014', 'id': 'clipitem-40'},
    {'code': u'q001.0_s016.0', 'cut_in': 1062, 'cut_out': 1213, 'clip_name': u'movie.mov_015', 'id': 'clipitem-41'},
    {'code': u'q001.0_s017.0', 'cut_in': 1214, 'cut_out': 1238, 'clip_name': u'movie.mov_016', 'id': 'clipitem-42'},
    {'code': u'q001.0_s018.0', 'cut_in': 1239, 'cut_out': 1352, 'clip_name': u'movie.mov_017', 'id': 'clipitem-43'},
    {'code': u'q001.0_s019.0', 'cut_in': 1353, 'cut_out': 1464, 'clip_name': u'movie.mov_018', 'id': 'clipitem-44'}]

if __name__=='__main__':
	transmogriffed = set_shot_offset(SHOTS)
	for s in transmogriffed:
		print s