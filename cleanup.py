import qshot.sql.model as m
from qshot.entities.version.version import get_latest_version
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.sql.events
qshot.sql.events.NO_EVENTS = True
	
def version_cleanup_seqid():
	versions = m.Version.find(m.Version.sequence_id==None)
	for v in versions:
		if v.shot is not None:
			v.sequence_id = v.shot.sequence_id
	m.Version.commit()


def __cleanup_name():
	import qshot.sql.model as m
	import qshot.entities.version.scan_folders2 as skank
	versions = m.Version.find()
	for v in versions:
		if v.projectname in ('pelle2','solan'):
			continue
		name, code = skank.CODE(v.projectname, v['step'],
	                            v['shot']['code'], v['path_base'])
		v.name = name
		v.code = code
	m.Version.commit()
	

def version_cleanup_master(projectnames=None):

	def doBANG(s):
			versions_by_step = {}
			for v in s.versions:
				versions_by_step.setdefault(v.step, [])
				versions_by_step[v.step].append(v)
			for step, step_versions in versions_by_step.items():
				step_versions_data = [v.extract() for v in step_versions]
				master = get_latest_version(step, step_versions_data)

				if master:
					for v in versions_by_step[v.step]:
						v.version_count = len(versions_by_step[v.step])
						v.master = v.id==master['id']

	if not projectnames:
		projects = sqh.execute("SELECT projectname FROM `Version` GROUP BY projectname")
		# WHERE projectname != 'pelle2' AND projectname != 'solan'
		projects = [pr['projectname'] for pr in projects]
	else:
		projects = projectnames
		
	for pr in projects: # pr = 'big_buck_bunny'
		shots = m.Shot.find(m.Shot.projectname==pr, joinedload=['versions'])
		y = 0
		for s in shots:
			try:
				doBANG(s)
			except Exception as err:
				print err
				print s
				print

			if y == 100:
				m.Version.commit()
				y = 0
			y += 1
	m.Version.commit()
	
	
	
def shot_set_thumbnail(projectnames=None):
	from qshot.entities.version.version import get_latest_version

	def doBANG(s):
			versions_by_step = {}
			for v in s.versions:
				versions_by_step.setdefault(v.step, [])
				versions_by_step[v.step].append(v)
			step_versions = versions_by_step['comp']
			#for step, step_versions in versions_by_step.items():
			step_versions_data = [v.extract() for v in step_versions]
			master = get_latest_version('comp', step_versions_data)

			if master and v._thumbnail:
				s._thumbnail = master['_thumbnail']
##				for v in versions_by_step[v.step]:
##					v.version_count = len(versions_by_step[v.step])
##					v.master = v.id==master['id']

	import qshot.sql.model as m
	import qshot.sql.helpers as sqh
	if not projectnames:
		projects = sqh.execute("SELECT projectname FROM `Version` GROUP BY projectname")
		# WHERE projectname != 'pelle2' AND projectname != 'solan'
		projects = [pr['projectname'] for pr in projects]
	else:
		projects = projectnames
		
	for pr in projects: # pr = 'big_buck_bunny'
		shots = m.Shot.find(m.Shot.projectname==pr, joinedload=['versions'])
		y = 0
		for s in shots:
			try:
				doBANG(s)
			except Exception as err:
				print err
				print s
				print

			if y == 100:
				m.Version.commit()
				y = 0
			y += 1
	m.Shot.commit()
	
##def version_pelle_errors():
##	import qshot.sql.model as m
##	versions = m.Version.find(m.Version.projectname=='pelle2')
##	for v in versions:
##		errors = v.errors
##		errors_new = []
##		for e in errors:
##			v


def note_cleanup():
	#tasks = m.Task.query_include_retired(joinedload=['notes', 'tasks']).all()
	notes = m.Note.query_include_retired(joinedload=['tasks'], precommit=False).filter(m.Note.projectname==None).all()
	shots = m.Shot.query_include_retired(precommit=False).all()
	shots = dict((s.id,s) for s in shots)
	
	for i, note in enumerate(notes):
		print '%i/%i' % (i, len(notes))
		try:
			note.step = note.tasks[0].step
			if note.tasks[0].shot_id:
				task_shot = shots[note.tasks[0].shot_id]
				note.shots.append(task_shot) # expensive!
				note.linked_entity_type = 'Shot'
				note.link_code = task_shot.code
			if not note.project_id:
				note.project_id = note.tasks[0].project_id
			note.projectname
		except Exception as err:
			print err
	
	notes.commit()
	
import pprint	
def solan_notes_cleanup():
	shots = m.Shot.query_include_retired(joinedload=['tasks'], precommit=False)\
	    .filter(m.Shot.projectname=='solan').all()
	for i, s in enumerate(shots):
		if s.comments_cleanup or s.comments:
			print '\n%i/%i' % (i, len(shots))
		if s.comments_cleanup:
			_do_solan_note('comments_cleanup', s, 'cleanup')
		if s.comments:
			_do_solan_note('comments', s, 'comp')
	m.Note.commit()

def _do_solan_note(f, s, step):
	tasks = dict((t.step, t) for t in s.tasks)
	comment = getattr(s, f)
	args = dict(code='solan/%s/%s'%(s.code, 'cleanup'),
	            author = 'Steven',
	            #subject = comment[:25]+'...',
	            content = comment,
	            shots = [s],
	            link_code = s.code,
	            linked_entity_type = 'Shot',
	            type = 'sticky',
	            step = step,
	            projectname ='solan',
	            project_id = s.project_id,
	            tasks = [tasks.get(step)])
	
	print pprint.pformat(args)
	
	note = m.Note(**args)
	m.Note.session.add(note)
			              
TIMEOFDAY = '''
Day/Sunshine	q001.0
Day/Sunshine	q002.0
Day/Sunshine	q003.0
Day/Sunshine	q004.0
Happy Hour	q005.0
Day/Sunshine	q006.0
Day/Sunshine	q008.0
Day/Sunshine	q010.0
Day/Sunshine	q011.0
Day/Sunshine	q012.0
Day/Sunshine	q013.0
Day/Sunshine	q016.0
Day/Sunshine	q018.0
Day/Sunshine	q019.0
Day/Sunshine	q021.0
Day/Sunshine	q022.0
Sunset	q022.5
Sunset	q023.0
Sunset	q024.0
Sunset	q025.0
Sunset	q025.5
Sunset	q026.0
Sunset	q027.0
Sunset	q028.0
Sunset	q029.0
Sunset	q030.0
Blue Dawn	q031.0
TL: Night-Day-Night-Day	q032.0
Day	q033.0
Night	q033.0
TL: Sunset-Grey light-Blue Dawn	q033.0
Morning, Sun	q034.0
Day, Cloudy	q035.0
Blue Dawn	q036.0
Blue Dawn	q037.0
Blue Dawn	q038.0
Morning, Sun	q039.0
Day/Sunshine	q040.0
Day/Sunshine	q041.0
Day/Sunshine	q042.0
Day/Sunshine	q044.0
Day/Sunshine	q045.0
Day/Sunshine	q046.0
Day/Sunshine	q047.0
Day/Sunshine	q048.0
Day/Sunshine	q049.0
Day/Sunshine	q050.0
Day/Sunshine	q051.0
Day/Sunshine	q052.0
Day/Sunshine	q053.0
Grey,lightdir	q054.0
Day, Cloudy	q055.0
Day, Cloudy	q056.0
Day, Cloudy	q057.0
Day, Cloudy	q058.0
Day, Cloudy	q059.0
Day, Cloudy	q060.0
Day, Cloudy	q061.0
Day, Cloudy	q062.0
Day, Cloudy	q063.0
Day, Cloudy	q064.0
Day, Cloudy	q065.0
Day, Cloudy	q066.0
Blue Dawn	q067.0
Blue Dawn	q068.0
Blue Dawn	q069.0
Blue Dawn	q070.0
Night	q071.0
Night	q072.0
Night	q073.0
Night	q075.0
Night, Snow falling	q076.0
Night, Snow falling	q077.0
Night, Snow falling	q078.0
Night, Snow falling	q078.5
Night, Snow falling	q079.0
Night, Snow falling	q079.5
Night, Snow falling	q080.0
Morning/Hazy sun, Snow Level 2	q081.0
Morning/Hazy sun, Snow Level 2	q082.0
Morning/Hazy sun, Snow Level 2	q083.0
Morning/Hazy sun, Snow Level 2	q084.0
Morning/Hazy sun, Snow Level 1	q085.0
Morning/Hazy sun, Snow Level 1	q086.0
Morning/Hazy sun, Snow Level 1	q087.0
Morning/Hazy sun, Snow Level 1	q088.0
Day, Cloudy, Snow Level 2	q089.0
Day, Cloudy, Snow Level 2	q090.0
Day, Cloudy, Snow Level 2	q091.0
Day, Cloudy, Snow Level 2	q092.0
Day, Cloudy, Snow Level 2	q093.0
Day, Cloudy, Snow Level 2	q094.0
Day, Cloudy, Snow Level 2	q095.0
Day, Cloudy, Snow Level 2	q096.0
Day, Cloudy, Snow Level 1	q097.0
Day, Cloudy, Snow Level 2	q098.0
Day, Cloudy, Snow Level 2 | 3	q098.0
Day, Cloudy, Snow Level 1 | 2	q099.0
Day, Cloudy, Snow Level 2	q100.0
Day, Cloudy, Snow Level 2	q101.0
Day, Cloudy, Snow Level 2 | 3	q101.0
Day, Cloudy, Snow Level 3	q102.0
Day, Cloudy, Snow Level 3	q103.0
Day, Cloudy, Snow Level 3	q104.0
Day, Cloudy, Snow Level 3	q105.0
Day, Cloudy, Snow Level 3	q106.0
Day, Cloudy, Snow Level 3	q107.0
Day, Cloudy, Snow Level 3	q108.0
Day, Cloudy, Snow Level 3	q109.0
Day, Cloudy, Snow Level 3	q110.0
Day, Cloudy, Snow Level 3	q111.0
Day, Cloudy, Snow Level 2	q112.0
Day, Cloudy, Snow Level 3	q113.0
Day, Cloudy, Snow Level 3	q114.0
Day, Cloudy, Snow Level 2	q115.0
Day, Cloudy, Snow Level 3	q116.0
Day, Cloudy, Snow Level 2	q117.0
Day, Cloudy, Snow Level 3	q118.0
Day, Cloudy, Snow Level 3	q119.0
Day, Cloudy, Snow Level 3	q120.0
Day, Dark, Snow Level 3	q121.0
Day, Dark, Snow Level 3	q122.0
Day, Dark, Snow Level 3	q123.0
Day, Dark, Snow Level 3	q124.0
Day, Dark, Snow Level 3	q125.0
Day, Dark, Snow Level 3	q126.0
Day, Dark, Snow Level 3	q127.0
Day, Dark, Snow Level 3 [No snow]	q127.0
Day, Dark, Snow Level 3	q128.0
Day, Dark, Snow Level 3 [No snow]	q128.0
Day, Dark, Snow Level 3	q129.0
Day, Dark, Snow Level 3	q130.0
Day, Dark, Snow Level 3	q131.0
Day, Dark, Snow Level 3	q132.0
Day, Dark, Snow Level 3	q133.0
Day, Dark, Snow Level 3	q134.0
Day, Dark, Snow Level 3	q135.0
Day, Dark, Snow Level 3	q136.0
Day, Dark, Snow Level 3	q137.0
Day, Dark, Snow Level 3	q138.0
Day, Dark to Sunset, Snow Level 1	q139.0
Afternoon sun	q140.0
Sunset/Greylight	q141.0
Greylight	q142.0
Greylight	q142.5
Greylight/Blue dawn	q143.0
Blue Dawn	q144.0
Blue Dawn, Snow falling	q145.0
Blue Dawn, Snow falling to heavy snow falling	q146.0
Night, Snow level 0 | 1 easy	q147.0
Night, Snow eases out in beginning of sequence	q148.0
'''
TIMEOFDAY = [x.strip().split('\t') for x in TIMEOFDAY.split('\n') if x]

seqs = m.Sequence.find(m.Sequence.projectname=='solan')
seqs = dict((q.code, q) for q in seqs)
for d, q in TIMEOFDAY:
	seq = seqs.get(q)
	if seq is None:
		seq
	else:
		seq.time_of_day = d
m.Sequence.commit()

if __name__=='__main__':
	solan_notes_cleanup()
	#shot_set_thumbnail(['pelle2'])
	#version_cleanup_master(['kongsberg'])
	#version_pelle_errors()
	#version_cleanup_seqid()
	#version_cleanup_master()