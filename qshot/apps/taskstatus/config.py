from qshot import Path
import qshot.config_tasks as config_tasks

DEFAULT_IGNORE = {
    'elias': {
        'Shot': [],
        'Sequence': [2827, 2943, 2976, 2874, 2703, 2828, 2829, 2898, 3092, 3102, 2797],
        'shot_steps': ['animatic', 'editorial'],
        },
    'kutoppen': {
        'Shot': [],
        'Sequence': [3181, 3086, 3087, 3185, 3189, 3182, 3184, 3203, 3212, 3216, 3202,
                     3195, 3198, 3199, 3204, 3205, 3206, 3207, 3208, 3196, 3197, 3210,
                     3217, 3218, 3221, 3248, 3367, 3363, 3249, 3312, 3213],
        'shot_steps': ['animatic', 'editorial'],
        },
    'sabeltann': {
        'Shot': [],
        'Sequence': [3343, 3183, 3344, 3345, 3361, 3366, 3300, 3346, 3272, 3322, 3215],
        'shot_steps': ['animatic', 'editorial'],
        },
    'sabeltann': {
        'Shot': [],
        'shot_steps': ['animatic', 'editorial'],
        },
}

TOTAL_SHOTS = {
    'kutoppen': 1055
}
TOTAL_FRAMES = { # elias debug?
    'elias': 107014,
    'kutoppen': 89280,
    'sabeltann': 115549
}
COUNT_TOTAL_FRAMES = False
SHOW_SOLAN_WEEKLY = False

DATABASE_SNAPSHOTS = {
    'elias': [
        [0, '2017-01-01', 'Sunday',    'status_weekly_qshot4_2017-01-01'],
        [1, '2017-01-08', 'Sunday',    'status_weekly_qshot4_2017-01-08'],
        [2, '2017-01-15', 'Sunday',    'status_weekly_qshot4_2017-01-15'],
        [3, '2017-01-22', 'Sunday',    'status_weekly_qshot4_2017-01-22'],
        [4, '2017-01-29', 'Sunday',    'status_weekly_qshot4_2017-01-29'],
        [5, '2017-02-05', 'Sunday',    'status_weekly_qshot4_2017-02-05'],
        [6, '2017-02-12', 'Sunday',    'status_weekly_qshot4_2017-02-12'],
        [7, '2017-02-14', 'Tuesday',   'status_qshot4_2017-02-14'],
        [7, '2017-02-15', 'Wednesday', 'status_qshot4_2017-02-15_11h00m_Wednesday'],
        [7, '2017-02-16', 'Thursday',  'status_qshot4_2017-02-16_11h00m_Thursday'],
        [7, '2017-02-17', 'Friday',    'status_qshot4_2017-02-17_11h00m_Friday'],
        [7, '2017-02-18', 'Saturday',  'status_qshot4_2017-02-18_11h00m_Saturday'],
        [7, '2017-02-19', 'Sunday',    'status_qshot4_2017-02-19_11h00m_Sunday'],

        [8, '2017-02-20', 'Monday',    'status_qshot4_2017-02-20_11h00m_monday'],
        [8, '2017-02-21', 'Tuesday',   'status_qshot4_2017-02-21'],
        [8, '2017-02-22', 'Wednesday', 'status_qshot4_2017-02-22_11h00m_wednesday'],
        [8, '2017-02-23', 'Thursday',  'status_qshot4_2017-02-23_11h00m_thursday'],
        [8, '2017-02-24', 'Friday',    'status_qshot4_2017-02-24__13_40'],
        [8, '2017-02-25', 'Saturday',  'status_qshot4_2017-02-25_11h00m_saturday'],
        [8, '2017-02-26', 'Sunday',    'status_qshot4_2017-02-26_11h00m_sunday'],
        [9, '2017-02-27', 'Monday',    'status_qshot4_2017-02-27_12h00m_monday']
    ],
}

DATABASE_SNAPSHOTS_WEEKLY = {
    'sabeltann': [],
    'elias': [
        [ 0, '2017-01-01', 'Sunday',    'status_weekly_qshot4_2017-01-01'],
        [ 1, '2017-01-08', 'Sunday',    'status_weekly_qshot4_2017-01-08'],
        [ 3, '2017-01-15', 'Sunday',    'status_weekly_qshot4_2017-01-15'],
        [ 4, '2017-01-22', 'Sunday',    'status_weekly_qshot4_2017-01-22'],
        [ 5, '2017-01-29', 'Sunday',    'status_weekly_qshot4_2017-01-29'],
        [ 6, '2017-02-05', 'Sunday',    'status_weekly_qshot4_2017-02-05'],
        [ 7, '2017-02-14', 'Tuesday',   'status_qshot4_2017-02-14'],
        [ 8, '2017-02-21', 'Tuesday',   'status_qshot4_2017-02-21'],
        [ 9, '2017-02-28', 'Tuesday',   'status_snapshot_2017-02-28_13.56.10'],
        [10, '2017-03-07', 'Tuesday',   'status_snapshot_2017-03-07_10.42.20'],
        [11, '2017-03-14', 'Tuesday',   'status_snapshot_2017-03-14_11.18.06'],
        [12, '2017-03-21', 'Tuesday',   'status_snapshot_2017-03-21_10.52.08'],
        [13, '2017-03-28', 'Tuesday',   'status_snapshot_2017-03-28_16.28.20'],
        [14, '2017-04-04', 'Tuesday',   'status_snapshot_2017-04-04_12.20.18'],
        #[15, '2017-04-10', 'Monday',    'status_snapshot_2017-04-10_11.08.46'],
        [15, '2017-04-11', 'Tuesday',    'status_snapshot_2017-04-11_11.09.32'],
        [16, '2017-04-18', 'Tuesday',    'status_snapshot_2017-04-18_14.52.58'],
        [17, '2017-04-25', 'Tuesday',    'status_snapshot_2017-04-25_12.40.31'],
        [18, '2017-05-02', 'Tuesday',    'status_snapshot_2017-05-02_12.27.40'],
        [19, '2017-05-09', 'Tuesday',    'status_qshot4_2017-05-09_12h00_tuesday'],
        [20, '2017-05-16', 'Tuesday',    'status_qshot4_2017-05-16_12h00m_tuesday'],
        [21, '2017-05-23', 'Tuesday',    'status_snapshot_2017-05-23_13.26.36'],
        [22, '2017-05-27', 'Tuesday',    'status_snapshot_2017-05-27_10.50.37'],
    ],
    'kutoppen': [
        [37, '2017-09-19', 'Tuesday', 'status_qshot4_2017-09-19'],
        [38, '2017-09-26', 'Tuesday', 'status_qshot4_2017-09-26'],
        [39, '2017-10-03', 'Tuesday', 'status_qshot4_2017-10-03'],
        [40, '2017-10-10', 'Tuesday', 'status_qshot4_2017-10-10'],
        [41, '2017-10-17', 'Tuesday', 'status_qshot4_2017-10-17'],
        [42, '2017-10-24', 'Tuesday', 'status_qshot4_2017-10-24'],
        [43, '2017-10-31', 'Tuesday', 'status_qshot4_2017-10-31'],
        [44, '2017-11-07', 'Tuesday', 'status_qshot4_2017-11-07'],
        [45, '2017-11-14', 'Tuesday', 'status_qshot4_2017-11-14'],
        [46, '2017-11-21', 'Tuesday', 'status_qshot4_2017-11-21'],
        [47, '2017-11-28', 'Tuesday', 'status_qshot4_2017-11-28'],
        [48, '2017-12-05', 'Tuesday', 'status_qshot4_2017-12-05'],
        [49, '2017-12-12', 'Tuesday', 'status_qshot4_2017-12-12'],
        [51, '2017-12-19', 'Tuesday', 'status_qshot4_2017-12-19'],
        [ 1, '2018-01-02', 'Tuesday', 'status_qshot4_2018-01-02'],
        [ 2, '2018-01-09', 'Tuesday', 'status_qshot4_2018-01-09'],
        [ 3, '2018-01-16', 'Tuesday', 'status_qshot4_2018-01-16'],
        [ 4, '2018-01-23', 'Tuesday', 'status_qshot4_2018-01-23'],
        [ 5, '2018-01-30', 'Tuesday', 'status_qshot4_2018-01-30'],
        [ 6, '2018-02-06', 'Tuesday', 'status_qshot4_2018-02-06'],
        [ 7, '2018-02-13', 'Tuesday', 'status_qshot4_2018-02-13'],
        [ 8, '2018-02-20', 'Tuesday', 'status_qshot4_2018-02-20'],
        [ 9, '2018-02-27', 'Tuesday', 'status_qshot4_2018-02-27'],
        [10, '2018-03-07', 'Wednesday', 'status_qshot4_2018-03-07'],
        [11, '2018-03-13', 'Tuesday', 'status_qshot4_2018-03-13'],
        [12, '2018-03-20', 'Tuesday', 'status_qshot4_2018-03-20'],
        [13, '2018-03-27', 'Tuesday', 'status_qshot4_2018-03-27'],
        [14, '2018-04-03', 'Tuesday', 'status_qshot4_2018-04-03'],
        [15, '2018-04-10', 'Tuesday', 'status_qshot4_2018-04-10'],
        [16, '2018-04-17', 'Tuesday', 'status_qshot4_2018-04-17'],
        [17, '2018-04-24', 'Tuesday', 'status_qshot4_2018-04-24'],
        [18, '2018-05-01', 'Tuesday', 'status_qshot4_2018-05-01'],
        [19, '2018-05-08', 'Tuesday', 'status_qshot4_2018-05-08'],
        [20, '2018-05-15', 'Tuesday', 'status_qshot4_2018-05-15'],
        [21, '2018-05-22', 'Tuesday', 'status_qshot4_2018-05-22'],
        [22, '2018-05-29', 'Tuesday', 'status_qshot4_2018-05-29'],
        [23, '2018-06-05', 'Tuesday', 'status_qshot4_2018-06-05'],
        [24, '2018-06-13', 'Tuesday', 'status_qshot4_2018-06-13'],
        [25, '2018-06-19', 'Tuesday', 'status_qshot4_2018-06-19'],
        [26, '2018-06-26', 'Tuesday', 'status_qshot4_2018-06-26'],
    ],

    'sabeltann': [
        [ 1, '2018-06-13', 'Tuesday',  'status_qshot4_2018-06-13'],
        [ 2, '2018-06-19', 'Tuesday',  'status_qshot4_2018-06-19'],
        [ 3, '2018-06-26', 'Tuesday',  'status_qshot4_2018-06-26'],
        [ 4, '2018-07-03', 'Tuesday',  'status_qshot4_2018-07-03'],
        [ 5, '2018-07-10', 'Tuesday',  'status_qshot4_2018-07-10'],
        [ 6, '2018-07-24', 'Tuesday',  'status_qshot4_2018-07-24'],
        [ 7, '2018-07-31', 'Tuesday',  'status_qshot4_2018-07-31'],
        [ 8, '2018-08-06', 'Tuesday',  'status_qshot4_2018-08-06'],
        [ 9, '2018-08-14', 'Tuesday',  'status_qshot4_2018-08-14'],
        [10, '2018-08-21', 'Tuesday',  'status_qshot4_2018-08-21'],
        [11, '2018-08-28', 'Tuesday',  'status_qshot4_2018-08-28'],
        [12, '2018-09-04', 'Tuesday',  'status_qshot4_2018-09-04'],
        [13, '2018-09-11', 'Tuesday',  'status_qshot4_2018-09-11'],
        [14, '2018-09-18', 'Tuesday',  'status_qshot4_2018-09-18'],
        [15, '2018-09-25', 'Tuesday',  'status_qshot4_2018-09-25'],
        [16, '2018-10-02', 'Tuesday',  'status_qshot4_2018-10-02'],
        [17, '2018-10-07', 'Tuesday',  'status_qshot4_2018-10-07'],
        [18, '2018-10-14', 'Tuesday',  'status_qshot4_2018-10-14'],
        [19, '2018-10-21', 'Tuesday',  'status_qshot4_2018-10-21'],
        [20, '2018-10-28', 'Tuesday',  'status_qshot4_2018-10-28'],
        [21, '2018-11-04', 'Tuesday',  'status_qshot4_2018-11-04'],
        [22, '2018-11-11', 'Tuesday',  'status_qshot4_2018-11-11'],
        [23, '2018-11-18', 'Tuesday',  'status_qshot4_2018-11-18'],
        [24, '2018-11-25', 'Tuesday',  'status_qshot4_2018-11-25'],
        [25, '2018-12-04', 'Tuesday',  'status_qshot4_2018-12-04'],
        [26, '2018-12-11', 'Tuesday',  'status_qshot4_2018-12-11'],
    ]
}

class _DISPLAYCOLUMNS:
	x = ''
	x21_id          = 'id' # Stupid Wing 'Find Points of Use'
	x21_code        = 'code' # Stupid Wing 'Find Points of Use'
	step            = x+'step'
	status          = x+'status'
	entity_type     = 'entity_type'
	frames          = x+'Frames'
	duration        = x+'Duration'
	entity_count    = x+'entities'
	entity_ids      = x+'Shot Ids'
	percent_frames  = x+'percent_frames'
	link_type       = x+'link_type'

	framecount_orig = x+'framecount_orig'
	entcount_orig   = x+'entcount_orig'
	duration_orig   = x+'duration_orig'
	percent_orig     = x+'percent_orig'

	none = 'NONE'
	work = 'WORK'
	done = 'DONE'
	summary_status_names = (none, work, done)

	w_step = 'step'

	class app_load:
		sourcedata = 'sourcedata'
		flatdata = 'flatdata'
		displaydata = 'displaydata'
		weeks = 'weeks'

	def __getitem__(self, key):
		return getattr(_DISPLAYCOLUMNS, key)

DISPLAYCOLUMNS = _DISPLAYCOLUMNS()



def summary_statuses():
	"""Return list of status groups.

	Default result is ::

	  {'NONE': ['wtg','rdy'],
	   'WORK': ['ip','view','rej','tchk','tfix','hld','rev'],
	   'DONE': ['apr','wish','fin']}

	This may be overridden in the TaskStatus gui and saved as a studio-wide
	preference to the database
	"""
	##SUMMARY_STATUSES = {
	##	'NONE': ['wtg','rdy'],
	##	'WORK': ['ip','view','rej','tchk','tfix','hld','rev'],
	##	'DONE': ['apr','wish','fin']}
	##from qshot.sql.model import Config
	##statuses = Config.find(Config.category=='task_summary_status')
	##if not statuses:
	##	st_none = Config(code='shot_none', category='task_summary_status',
	##                     value=','.join(SUMMARY_STATUSES['NONE']))
	##	st_work = Config(code='shot_work', category='task_summary_status',
	##                     value=','.join(SUMMARY_STATUSES['WORK']))
	##	st_done = Config(code='shot_done', category='task_summary_status',
	##                     value=','.join(SUMMARY_STATUSES['DONE']))
	##	[x.add_to_session() for x in [st_none,st_work,st_done]]
	##	Config.commit()
	##	statuses = Config.find(Config.category=='task_summary_status')
    ##
	##result = dict((x.code.split('_')[1].upper(), x.value.split(','))
    ##                              for x in statuses)
	##return result
	groups = config_tasks.get_status_groups()
	return {
	    'NONE': groups['Not started'],
	    'WORK': groups['Work/Apr'],
	    'DONE': groups['Done']
	    }


def _timing(func):
	def wrapper(*args, **kwargs):
		name = str(func).split(' ')[1]
		tm = time.time()
		result = func(*args, **kwargs)
		print '%s: %s seconds' % (name, round(time.time()-tm, 3))
		return result
	return wrapper


def _get_status_weights(entity_type):
	import qshot.config.tasks as config_tasks
	step_config = config_tasks.STEPS3[entity_type]
	statusWeights = dict((st.code, st.weight) \
                         for st in config_tasks.get_statuses('Task', '',  ''))
	# tweak the status weights for better sorting in gui
	statusWeights.update({'omt':    0,
                          'wtg':    1,
                          'rdy':    2,
                          'ip':     2,
                          'rej':   90,
                          'view':  91,
                          'rev':  101,
                          'rej':  100,
                          'apr':  102,
                          'wish': 102,
                          'fin':  103,
                          'NONE': 113,
                          'WORK': 114,
                          'DONE': 115})
	return statusWeights


def shorten_seqname(seq):
	"""Hacky way of reducing seqname to int or float - eg q016.5 > 16.5"""
	if not seq or 'kill' in seq.lower() or 'delete' in seq.lower():
		return ''
	if seq=='08_a-team':
		return '8'
	if seq=='09_tree_trunk':
		return '9'
	if not seq.endswith('.0'):
		try:
			seq = float(seq[1:])
		except:
			print 'FAIL', seq
	else:
		seq = int(seq[1:4])
	return str(seq)


def __asset_query(ignore, ignore_types, projectname):
	query = """SELECT Asset.id, Asset.type, Asset.code, Task.step, Task.status
	           FROM Asset
	           LEFT OUTER JOIN Task ON Asset.id = Task.Asset_id
	           WHERE Asset.retired = 0
	               AND Task.retired = 0
	               AND Task.projectname = '%s'
	               AND Task.link_type = 'Asset'
	               GROUP BY Asset.id, Task.step, Task.status
	               ORDER BY Asset.code, Task.step"""

	ignorestring = ''
	if ignore:
		ignores =  "', '".join(ignore)
		ignorestring += " AND Asset.code NOT IN ('%s') " % ignores
		query = query.replace('retired = 0', 'retired = 0 '+ignorestring)

	ignoretypesstring = ''
	if ignore_types:
		ignores =  "', '".join(ignore_types)
		ignoretypesstring += " AND Asset.type NOT IN ('%s') " % ignores
		query = query.replace('retired = 0', 'retired = 0 '+ignoretypesstring)

	all_records = _execute_query(("SELECT id, type from Asset where retired=0 "+\
	                             ignorestring + ignoretypesstring+\
	                             "AND projectname='%s' ")% projectname)

	result = _execute_query(query  % projectname)
	return query, result, all_records


##def model_doGroupColSummary(columnNames, ROWDATA):
##	result = {}
##	if len(ROWDATA) < 2:
##		return {}
##	sourcedata = ROWDATA[0]['id']._rowSourceData
##	# this is too hard. aassets are lazy
##	if sourcedata['entity_type']=='Shot' and sourcedata['projectname']=='solan3':
##		result = dict((x,0) for x in CONFIG.SOLAN3_PUPPET_COUNT)
##		for k in result.keys():
##			result[k] = len([k for row in ROWDATA if row[k].value])
##			if not result[k]:
##				result[k] = ''
##	elif 'bid_days' in columnNames:
##		for k in ('bid_days','days_adjust','worked','remaining'):
##			result[k] = sum([x[k].value for x in ROWDATA if x[k ].value])
##			result[k] = round(result[k], 1)
##	return result


FLOAT_TO_INT = True
def _float_to_int(value, ndigits=1):
	"""If float is between 0 and 1 - or 99 and 100, return rounded float. Otherwise, return int"""
	#	if (value > 99.5 and value < 100) or (value > 100 and value < 101):
	#		value = 100
	if not FLOAT_TO_INT:
		return value
	if (value > 0 and value < 1)\
	   or (value > 99.5 and value < 100):
		return round(value, ndigits)
	return int(value)

##def snapshot_dir(projectname):
##	if projectname=='elias':
##		cachepath = Path('N:/elias/.config/database_snapshots')
##	else:
##		cachepath = Path('N:/%s/.config/database_snapshots/weekly')
##	localcache = Path('C:/qvisten_pipeline/qshot_db_snapshots/%s/weekly' % projectname,
##                      snapshot_filename + '.pcl')
##	if localcache.exists():
##		cachepath = loca
##
##def snapshot_path(projectname, snapshot_filename):
##	if projectname=='elias':
##		cachepath = Path('N:/elias/.config/database_snapshots', snapshot_filename + '.pcl')
##	else:
##		cachepath = Path('N:/%s/.config/database_snapshots/weekly' % projectname,
##	                     snapshot_filename + '.pcl')
##	localcache = Path('C:/qvisten_pipeline/qshot_db_snapshots/%s/weekly' % projectname,
##                      snapshot_filename + '.pcl')
##	if localcache.exists():
##		cachepath = loca