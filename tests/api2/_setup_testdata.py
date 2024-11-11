import os, time

# Make extra sure we call _bootstrap.unittesting_bootstrap() before doing
# anything else. This sets the QSHOT_SQLITE env var, which is pretty darn
# important if you don't want to poulate the production database with tons
# of silly test data (believe me, it's happened!)
import _qshot_bootstrap
_qshot_bootstrap.setup_test_environment(username='auto created by _setup_testdata')


def start_session(create_stuff=True):
	"""Set up a clean SqLite database and replace the one currently in use on
	all model tables - then add default test data.

	We don't need to run this with every test method; only after running
	methods that change the data"""
	import qshot.sql.session

	tm = time.time()
	SESSION = {}
	if os.getenv('QSHOT_SQLITE'):
		SESSION['session'] = qshot.sql.session._setup_sqlite_session()
		create_current_user()

	if create_stuff:
		SESSION['data'] = project_seq_shots(commit=False)
		shots_with_tasks(SESSION['data'], commit=False)
		assets_with_tasks(SESSION['data'], commit=False)
		takes_with_versions(SESSION['data'], commit=True)
	print('init session', round(time.time()-tm, 3))
	return SESSION

def create_current_user(username='unittest-user'):
	"""
	Create current user (qshot.LoggedInUser) so that tests running with an
	empty SqLite db won't fail.
	"""
	# fixme: this overlaps with _qshot_bootstrap.create_unittest_user
	import qshot.sql.model as m
	os.environ['DONT_SET_USER'] = '1'
	if os.name=='nt':
		os.environ['USER'] = username
	else:
		os.environ['USERNAME'] = username

	import qshot
	import qshot.startup as startup
	qshot.USERNAME = username
	startup.USERNAME = username
	startup.LoggedInUser._USERNAME = username

	if not m.User.find(m.User.login==username, precommit=False):
		user = m.User(
			code = username,
			shortname = username,
			email = username+'@qvisten.no',
			login = username
		)
		user.add_to_session()
		startup.LoggedInUser._USER = user
	del os.environ['DONT_SET_USER']


def two_projects_with_assets(commit=True):
	import qshot.sql.model as m

	##print 'setupData1', m.Project.session
	projectA, projectB = (
		m.Project('projectA', status='active'),
		m.Project('projectB', status='active')
	)
	def ass(project, code, subtype=None, description=None):
		a = m.Asset(
			code,
			project=project,
			subtype=subtype,
			description=description
		)
		a.add_to_session()
		return a
	projectA.assets = [
		ass(projectA, 'a1','x'),
		ass(projectA, 'a2','y'),
		ass(projectA, 'a3','z')
	]
	projectB.assets = [
		ass(projectB, 'b1',None,'x'),
		ass(projectB, 'b2',None,'y'),
		ass(projectB, 'b3',None,'z')
	]
	projectA.assets[0].technique = 'pinscreen'
	projectA.assets[1].technique = 'pinscreen'
	projectB.assets[1].technique = 'knitting'
	if commit:
		projectA.commit()

	return projectA, projectB

_COUNT_PROJECTS = 0
def project_seq_shots(commit=True, num_shots=5, project_args=None):
	# type: (bool, int, dict) -> dict[str: list[m.EntityBase]]
	import qshot.sql.model as m
	"""
	{
		'project': Project(code='project'),
		'seq1': Sequence('seq1'),
		'seq2': Sequence('seq2'),
		'shots1': [Shot('q001.0_s001.0'), Shot('q001.0_s002.0'), Shot('q001.0_s003.0'),
				   Shot('q001.0_s004.0'), Shot('q001.0_s005.0')],
		'shots2': [Shot('q002.0_s001.0'), Shot('q002.0_s002.0'), Shot('q002.0_s003.0'),
				   Shot('q002.0_s004.0'), Shot('q002.0_s005.0')],
		'users': {'frank': User('frank', id=3), 'ollie': User('ollie', id=4)}
	}
	"""
	project_args = project_args or {}
	if 'code' not in project_args:
		global _COUNT_PROJECTS
		_COUNT_PROJECTS += 1
		project_args['code'] = 'unittest_project%i' % _COUNT_PROJECTS

	for k, v in [('path_root','c:/'+project_args['code'])]:
		if k not in project_args:
			project_args[k] = v

	project = m.Project(status='Active', **project_args)
	project.add_to_session()

	seq1 = m.Sequence('q001.0', project=project)
	seq2 = m.Sequence('q002.0', project=project)

	shots1 = [
		m.Shot(
			'q001.0_s%03d.0' % (i + 1),
			cut_in = 1  +  (100 * i + 1),
			cut_out = 48  +  (100 * i + 1),
			project = project,
			sequence = seq1
		)
		for i in range(num_shots)
	]

	shots2 = [
		m.Shot(
			'q002.0_s%03d.0' % (i + 1),
			cut_in = 1  +  (100 * i + 1),
			cut_out = 48  +  (100 * i + 1),
			project = project,
			sequence = seq2
		)
		for i in range(num_shots)
	]
	if commit:
		project.commit()

	data = {
	    'project': project,
	    'seq1': seq1,
	    'seq2': seq2,
	    'shots1': shots1,
	    'shots2': shots2
	}
	if 'users' not in data:
		data['users'] = create_users(data)
	return data

def create_users(data, commit=False):
	if 'users' not in data:
		import qshot.sql.model as m
		usr1 = m.User('Frank', firstname='Frank', lastname='Thomas',  shortname='frank', login='frank.thomas')
		usr2 = m.User('Ollie', firstname='Ollie', lastname='Johnston', shortname='ollie', login='ollie.johnston')
		usr1.add_to_session()
		usr2.add_to_session()
		data['users'] = {'frank': usr1, 'ollie': usr2}
	return data['users']


def shots_with_tasks(data, commit=True):
	import qshot.sql.model as m

	data = data or project_seq_shots(commit=False)
	data['tasks'] = {}
	frank, ollie = data['users']['frank'], data['users']['ollie']
	for shot, step, status, user in [
		(data['shots1'][0], 'anim',   'fin', frank),
		(data['shots1'][0], 'light',  'fin', frank),
		(data['shots1'][0], 'comp',   'ip',  ollie),

		(data['shots1'][1], 'layout', 'fin', frank),
		(data['shots1'][1], 'anim',   'fin', frank),
		(data['shots1'][1], 'light',  'rdy', frank),
		(data['shots1'][1], 'comp',   'wtg', frank),

		(data['shots1'][1], 'layout', 'fin', ollie),
		(data['shots1'][2], 'anim',   'ip',  ollie),
		(data['shots1'][2], 'light',  'wtg', ollie),
		(data['shots1'][2], 'comp',   'wtg', frank)
	]:
		# data['shots1'][3/4] has no tasks!
		taskname = shot.code+'_'+step
		data['tasks'][taskname] = m.Task(
			taskname, step=step, status=status,
			shot=shot, project=data['project'],
			users = [user],
			usernames=user.shortname
		)
	if commit:
		m.Project.commit()
	return data
def assets_with_tasks(data, commit=True):
	import qshot.sql.model as m

	data = data or project_seq_shots(commit=False)
	frank, ollie = data['users']['frank'], data['users']['ollie']
	data['assets'] = {
	    'billy':   m.Asset('billy',type='char', project=data['project']),
	    'bobby':   m.Asset('bobby',type='char', project=data['project']),
	    'benny':   m.Asset('benny',type='char', project=data['project']),

	    'chair' :  m.Asset('chair' ,type='prop', project=data['project']),
	    'table' :  m.Asset('table' ,type='prop', project=data['project']),
	    'bottle':  m.Asset('bottle',type='prop', project=data['project']),

	    'house'  : m.Asset('house'  ,type='prop', project=data['project']),
	    'kitchen': m.Asset('kitchen',type='prop', project=data['project'])}

	for ass, step, status, user in [
		(data['assets']['billy'], 'design', 'fin', frank),
		(data['assets']['billy'], 'model',  'fin', frank),
		(data['assets']['billy'], 'rig',    'ip',  ollie),

		(data['assets']['bobby'], 'design', 'fin', frank),
		(data['assets']['bobby'], 'model',  'fin', frank),
		(data['assets']['billy'], 'rig',    'ip',  ollie),

		(data['assets']['house'], 'design', 'fin', ollie),
		(data['assets']['house'], 'model',  'ip',  ollie),
		(data['assets']['house'], 'rig',    'omt', frank)
	]:
		taskname = ass.code+'_'+step
		data['tasks'][taskname] = m.Task(
			taskname, step=step, status=status,
			asset=ass, project=data['project'],
			users = [user],
			usernames=user.shortname
		)

	if commit:
		m.Asset.commit()
	return data

def assign_assets_to_shots(data):
	if 'data' in data and 'session' in data:
		data = data['data']
	a, shots1, shots2 = data['assets'],data['shots1'],data['shots2']
	shots1[0].assets = [a['benny'], a['bobby'], a['bottle'],a['chair']]
	shots1[1].assets = [a['billy'], a['bobby'],]
	shots1[2].assets = [a['benny'], a['billy'], a['bobby'], a['bottle']]
	shots1[3].assets = [a['billy'], a['bobby'], a['chair']]


def takes_with_versions(data, commit=False):
	import qshot.sql.model as m

	data['takes'] = {}
	TITS = []
	def make_version(project, shot, layer, takenum, step, master=False, **kwargs):
		take_code = '%s_%s_t%i' % (shot.code, layer, takenum)
		if take_code not in data['takes']:
			data['takes'][take_code] = m.Take(take_code, shots=[shot], project=project,
			                                  layer=layer, takenum=takenum)
			TITS.append(data['takes'][take_code])
		take = data['takes'][take_code]
		return m.Version(
			shot.code+'_%s_t%i_%s' % (layer, takenum, step),
			take = take,
			shot = shot,
			project = project,
			**kwargs
		)

	data = data or project_seq_shots(commit=False)
	p,s1,s2 = data['project'],data['shots1'][0],data['shots1'][1]

##	t = data['takes'] = {
##	    s1.code + '_anim1_t1':  m.Take(s1.code+'_anim1_t1', shots=[s1], project=p, layer='anim1', takenum=1, main=True),
##	    s1.-============n code + '_anim1_t2':  m.Take(s1.code+'_anim1_t1', shots=[s1], project=p, layer='anim1', takenum=1, status='rej'),
##	    s1.code + '_anim2_t1':  m.Take(s1.code+'_anim1_t1', shots=[s1], project=p, layer='anim1', takenum=1),
##	    s1.code + '_clean1_t1': m.Take(s1.code+'_anim1_t1', shots=[s1], project=p, layer='anim1', takenum=1)}
	# api fetch
	from datetime import datetime, timedelta as td
	now = datetime.now()
	data['versions'] = {
	    s1.code + '_anim2_t1_shoot':   make_version(p, s1, 'anim1', 2, 'shoot',   newest=now+td(minutes=22)),
	    s1.code + '_anim1_t2_shoot':   make_version(p, s1, 'anim2', 1, 'shoot',   newest=now+td(minutes=35)),
	    s1.code + '_anim1_t1_shoot':   make_version(p, s1, 'anim1', 1, 'shoot',   master=True, newest=now+td(minutes=12)),
	    s1.code + '_anim1_t1_denoise': make_version(p, s1, 'anim1', 1, 'denoise', master=True, newest=now+td(minutes=15)),
	    s1.code + '_anim1_t2_denoise': make_version(p, s1, 'anim2', 1, 'denoise', newest=now+td(minutes=60)),
	    s1.code + '_anim1_t2_cleanup': make_version(p, s1, 'anim2', 1, 'cleanup', newest=now+td(minutes=90)),
	    s1.code + '_clean1_t1_shoot':  make_version(p, s1, 'clean1',1, 'shoot',   newest=now+td(minutes=105)),

	    # seq 1, shot 2
	    s2.code + '_anim1_t1_shoot':   make_version(p, s2, 'anim1', 1, 'shoot',   master=True, newest=now+td(minutes=1)),
	    s2.code + '_clean1_t1_shoot':  make_version(p, s2, 'clean1',1, 'shoot',   newest=now+td(minutes=1)),
	}

	if commit:
		m.Take.commit()
	return data


def seq2_shot_with_versions(data, commit=False):
	import qshot.sql.model as m

	data = data or project_seq_shots(commit=False)
	shot = data['shots2'][0]
	def make_version(layer, versionnum, step, **kwargs):
		return m.Version(shot.code+'_%s_v%03d' % (layer, versionnum),
		                 shot = shot, project = data['project'],
		                 step = step, **kwargs)
	data['versions'] = {
	    'main_v001':  make_version('anim1', 1, 'render', master=True),
	    'main_v002':  make_version('anim1', 1, 'render', master=True),
	    'main_v003':  make_version('anim1', 2, 'render'),
	    'main_v004':  make_version('anim2', 1, 'render', master=True),
	    'fix_v001':   make_version('fix',   1, 'render'),
	    'fix_v002':   make_version('fix',   2, 'render'),
	    'fix_v003':   make_version('fix',   2, 'render')}

	if commit:
		m.Take.commit()

def taskgroups(data):
	tgdefs = {}
	tgdef_data = [
			# num, cat num, category,     label,          qshot_type,  version,
			(1,    1,       'Animasjon',  'Director',     '',          2),
			(2,    1,       'Animasjon',  'Asset Artist', 'Asset',     2),
			(3,    1,       'Animasjon',  'Animator',     'Sequence',  2),
			(4,    2,       'Studio',     'FoozBall',     '',          2),
			(5,    2,       'Studio',     'ShitHead',     '',          2),
		]
	for number, category_number, category, label, qshot_type, version in tgdef_data:
		tgd = m.TaskGroupDefault(
				code = '{number} {category} {label}'.format(**locals()),
				number = number,
				category_number = category_number,
				category = '{category_number} - {category}'.format(**locals()), # some gui silliness
				category_label = category, # some gui silliness
				label = label,
				qshot_type = qshot_type,
				version = version
			)
		tgd.add_to_session()
		tgdefs[number] = tgd


	taskgroups = []
	if 'api2' in __file__:
		from qshot.api2.taskgroup import _create_taskgroup
	else:
		from qshot.api2.taskgroup import _create_taskgroup
	for tgd in tgdefs.values():
		tg = _create_taskgroup(
				taskgroupdefault_id = tgd, # resolve id fails somehow in sqlite
				project_id = data['project'].id,
				category = tgd.category_label,
				label = tgd.label,
				qshot_type = tgd.qshot_type,
				asset_type = tgd.asset_type,
				step = '',
				commit = False,
				return_type = 'declarative',
				#start_date = start_date,
				#end_date = end_date,
				#ended = ended,
				#billable = billable,
			)
		taskgroups.append(tg)
	taskgroups[0].commit()

	import datetime as dt



	#tw = find_or_create(
	#	user = data['users']['frank'],
	#	task = None,
	#	taskgroup = taskgroups[0],
	#	date = dt.date.today(),
	#	entity = None,
	#	step = 'foo',
	#	return_type = 'declarative',
	#	debug = None,
	#	add_to_session = True,
	#	commit = True
	#)
	import qshot.api.taskgroup as api_taskgroup
	import qshot.apps.qclock.api.write as qclock_write
	try:
		task = api_taskgroup.create_studio_task(
			user = data['users']['frank'],
			taskgroup = taskgroups[0],
			project = data['project'],
			error_callback = None
		)
	except:
		task = qclock_write.create_missing_studio_tasks(
			user_id = data['users']['frank']['id'],
			taskgroup_id = taskgroups[0]['id'],
			project_id = data['project']['id'],
			project_code = data['project']['code'],
			category = taskgroups[0]['category'],
			label = taskgroups[0]['label'],
			error_callback = None
		)

	qclock_write.find_or_create_taskwork(
		user = data['users']['frank'],
		task = None,
		date = dt.date.today(),
		taskgroup = taskgroups[0]
	)
	return tgdefs, taskgroups

##def make_ass(self, project, code, subtype=None, description=None):
##	a = m.Asset(code,
##                    project=project,
##                    subtype=subtype,
##                    description=description)
##	a.add_to_session()
##	return a
##
##def test_create_project_assets_shot__basic(self):
##	project = Project('prj')
##	assets = [Asset('a1', project=project),
##              Asset('a2', project=project),
##              Asset('a3', project=project)]
##	seqs   = [Sequence('q1', project=project),
##              Sequence('q2', project=project)]
##	shots  = [Shot('q1_s1', project=project, sequence=seqs[0]),
##              Shot('q1_s2', project=project, sequence=seqs[0]),
##              Shot('q1_s3', project=project, sequence=seqs[0]),
##              Shot('q2_s1', project=project, sequence=seqs[1]),
##              Shot('q2_s2', project=project, sequence=seqs[1])]
##	project.add_to_session()
##	project.commit()
##
##	assert project.id==1
##	assert [x.id for x in project.shots] == [1, 2, 3, 4, 5]
##	assert [x.id for x in project.assets] == [1, 2, 3]
##	assert [x.id for x in project.sequences] == [1, 2]
##
##	assets[0].shots = [shots[0], shots[1], shots[2]]
##	shots[3].assets =  [assets[1], assets[2]]
##
##	from qshot.api._fnd import find, find_one
##	assfind = find_one('Asset', id=assets[0].id)
##	ass_shots = assfind.fetch_shots()


class LotsOfTasks(object):
	def create_stuff(self, projectname):
		import qshot.sql.model as m
		tm = time.time()
		self.project = m.Project(projectname, status='active')
		self.seqs, self.shots = self.setup_seqs_shots(self.project)
		self.assets = self.setup_assets(self.project)
		self.users  = self.setup_users()
		self.tasks  = self.setup_tasks(self.project, self.users, self.seqs, self.shots, self.assets)

		self.shots['s1'].assets = [self.assets['ass1']]
		self.shots['s2'].assets = [self.assets['ass2']]
		self.shots['s3'].assets = [self.assets['ass1'], self.assets['ass2']]

		for record in self.tasks.values():
			record.add_to_session()
		self.project.commit()
		##print 'setup database', round(time.time()-tm, 3)
		return self

	def setup_seqs_shots(self, project):
		import qshot.sql.model as m
		seqs = {'q1': m.Sequence('q1', project=project),
	            'q2': m.Sequence('q2', project=project)}
		shots = {'s1': m.Shot('s1', sequence=seqs['q1'], project=project),
	             's2': m.Shot('s2', sequence=seqs['q1'], project=project),
	             's3': m.Shot('s3', sequence=seqs['q1'], project=project)}
		[x.add_to_session() for x in seqs.values()]
		[x.add_to_session() for x in shots.values()]
		return seqs, shots

	def setup_assets(self, project):
		import qshot.sql.model as m
		assets = {
	        'ass1': m.Asset('ass1', project=project),
	        'ass2': m.Asset('ass2', project=project),
	        'ass3': m.Asset('ass3_no_task', project=project)
	    }
		[x.add_to_session() for x in assets.values()]
		return assets

	def setup_tasks(self, project, users, seqs, shots, assets):
		if 'api2' in __file__:
			from qshot.api2 import _create_task as create
		else:
			from qshot.api import _create_task as create
		tasks = {
	            's1_anim':     create(shots['s1'],    step='anim',    status='rej',  artist=users['frank'], start_date='2016-12-22', due_date='2016-12-29', commit=False),
	            's1_light':    create(shots['s1'],    step='light',   status='ip',   artist=users['billy'], start_date='2016-12-29', due_date='2014-06-01', commit=False),
	            's1_comp':     create(shots['s1'],    step='comp',    status='wtg',  artist=users['bobby'], start_date='2014-06-02', due_date='2014-06-05', commit=False),

	            's2_anim':     create(shots['s2'],    step='anim',    status='fin',  artist=users['frank'], start_date='2016-12-11', due_date='2016-12-16', commit=False),
	            's2_light':    create(shots['s2'],    step='light',   status='ip',   artist=users['billy'], start_date='2016-12-18', due_date='2016-12-20', commit=False),
	            's2_comp':     create(shots['s2'],    step='comp',    status='wtg',  artist=users['benny'], start_date='2016-12-22', due_date='2016-12-27', commit=False),

	            's3_anim':     create(shots['s3'],    step='anim',    status='fin',  artist=users['ollie'], start_date='2016-12-11', due_date='2016-12-16', commit=False),
	            's3_light':    create(shots['s3'],    step='light',   status='fin',  artist=users['bobby'], start_date='2016-12-18', due_date='2016-12-20', commit=False),
	            's3_comp':     create(shots['s3'],    step='comp',    status='ip',   artist=users['bobby'], start_date='2016-12-22', due_date='2016-12-27', commit=False),

	            'ass1_design': create(assets['ass1'], step='design',  status='rej',  artist=users['frank'], start_date='2016-12-22', due_date='2016-12-29', commit=False),
	            'ass1_model':  create(assets['ass1'], step='model',   status='rej',  artist=users['frank'], start_date='2016-12-22', due_date='2016-12-29', commit=False),
	            'ass1_rig':    create(assets['ass1'], step='rig',     status='rej',  artist=users['frank'], start_date='2016-12-22', due_date='2016-12-29', commit=False),

	            'ass2_design': create(assets['ass2'], step='design',  status='rej',  artist=users['ollie'], start_date='2016-12-22', due_date='2016-12-29', commit=False),
	            'ass2_model':  create(assets['ass2'], step='model',   status='rej',  artist=users['ollie'], start_date='2016-12-22', due_date='2016-12-29', commit=False),
	            'ass2_rig':    create(assets['ass2'], step='rig',     status='rej',  artist=users['ollie'], start_date='2016-12-22', due_date='2016-12-29', commit=False),

	        }
		assert all([x.project==project for x in tasks.values()])
		[setattr(x, 'project', project) for x in tasks.values()]
		[x.add_to_session() for x in tasks.values()]
		return tasks

	def setup_users(self):
		import qshot.sql.model as m
		users = {}
		for k in ('frank', 'ollie', 'billy', 'bobby', 'benny'):
			users[k] = m.User(k, shortname=k)
			users[k].add_to_session()
		return users


if __name__=='__main__':
	shots_with_tasks(None)
