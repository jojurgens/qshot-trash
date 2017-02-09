# -*- coding: utf-8-*-
import os,sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------


"""
UPDATE Activity SET `group`='tripletex' WHERE CODE LIKE 'tripletex%';
UPDATE Activity SET `group`='set_solan_main_takes' WHERE CODE LIKE 'set_solan_main_takes%';
UPDATE Activity SET `group`='purge_version' WHERE CODE LIKE 'purged_version%';
UPDATE Activity SET `group`='quicktime' WHERE CODE LIKE 'quicktime_%';
UPDATE Activity SET `group`='update_sequence_tasks' WHERE CODE LIKE 'update_sequence_tasks%';
UPDATE Activity SET `group`='update_bid_days' WHERE CODE LIKE 'update_bid_days_%';
UPDATE Activity SET `group`='purge_version' WHERE CODE LIKE 'version_already_purged%';
UPDATE Activity SET `text`='' WHERE `text` IS NULL;
UPDATE Activity SET `description`='' WHERE `description` IS NULL;
SELECT COUNT(`group`), `group` FROM Activity GROUP BY `group`


SELECT *  FROM EventLog WHERE attribute_name='_thumbnail';
DELETE FROM EventLog WHERE attribute_name='_metadata';
DELETE FROM EventLog WHERE attribute_name='projectname';
DELETE FROM EventLog WHERE attribute_name='_path_meta';
DELETE FROM EventLog WHERE entity_type='Version' AND attribute_name IN ('size','age_difference','_filetypes');



"""



##from qshot import Path
##import datetime
##import qshot.api as api
##import qshot.reader2 as read
##seqs = fancyfind('Sequence', project=['solan2'],
##                 joinedload=['shots'])
##for seq in seqs.records:
##	read.add_master_version_to_shot(seq.shots, 'date',
##	                                inject=True, inject_thumbnail=False)
##	shot_thumbnails = []
##	for s in seq.shots:
##		if s.version_latest:
##			if s.version_latest['_thumbnail']:
##				shot_thumbnails.append(eval(s.version_latest['_thumbnail']))
##		if len(shot_thumbnails)<3:
##			continue
##
##		thumbdir, thumbfile, sizes = thumbnail.thumbnail_path('Sequence',seq.id,[320])
##		#filmstrip_path = (thumbdir+'/'+thumbfile.format('jpg')).replace('//','/')
##		filmstrip_path  = Path(thumbdir, thumbfile).parent
##		filmstrip_path = '%s/%s_filmstrip_%s.jpg' % (filmstrip_path, seq.code, '%i')
##		Path(filmstrip_path).parent.mkdir()
##
##		sourcefiles = [t['thumbnail_path'] % 320 for t in shot_thumbnails]
##		strip = filmDEPERACTE#Dstrip.filmstrip_montage('', 320, 180, sourcefiles, filmstrip_path)
##		thumb_enty = seq.thumbnail
##		thumb_enty['filmstrip_frames'] = len(sourcefiles)
##		thumb_enty['filmstrip_gapsize'] = None
##		thumb_enty['filmstrip_path'] = filmstrip_path
##		del(thumb_enty['filmstrip'],thumb_enty['thumbnail'])
##		seq._thumbnail = str(thumb_enty)
##
##		seq.commit()


from qshot import PRINT
import qshot.api as api
import qshot.sql.model as m
from qshot.entities.version.version import get_latest_version
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.sql.events


def find_entities_without_tasks(entity_type, projectname):
	from qshot.config_tasks import get_steps3
	steps = get_steps3(entity_type, projectname)
	steps = [x.code for x in steps]
	steps.pop(steps.index('animatic'))
	steps.pop(steps.index('editorial'))

	entities = api.find(entity_type, projectname=projectname)
	entities.fetch_tasks()
	for e in entities: # e = entities[0]
		#tasks_by_steps = dict((t.step, t) for t in e.tasks)
		#tasks_by_steps
		shot_task_steps = e.tasks.to_dict('step').keys()
		for step in steps:
			if step not in shot_task_steps:
				print 'MISSING', e, step
			


if __name__=='__main__':
	find_entities_without_tasks('Shot','elias')

def _version_cleanup_seqid():
	# not important
	qshot.sql.events.NO_EVENTS = True
	versions = m.Version.find(m.Version.sequence_id==None)
	for v in versions:
		if v.shot is not None:
			print v, v.shot.sequence
			v.sequence_id = v.shot.sequence_id
	m.Version.commit()
	qshot.sql.events.NO_EVENTS = False
##if __name__=='__main__':
##	version_cleanup_seqid()

def version_cleanup_name():
	qshot.sql.events.NO_EVENTS = True
	import qshot.sql.model as m
	import qshot.entities.version.scan_folders4 as skank
	#versions = m.Version.find()
	versions = api.find('Version',
	                    projectname='olsenbanden_2016',
	                    columns=['id','code','name','projectname','step','shot_id'])
	api.entitylist.version_fetch_shots(versions, columns=['id','code'])#columns=['id','code'])
	for v in versions:
		if v.projectname in ('pelle2','solan'):
			continue
		name, code = skank.CODE(v['projectname'], v['step'],
	                            v['shot']['code'], v['path_base'])
		if v.name != name:
			print v.projectname, v.name,'>', name
		v.code = code
	m.Version.commit()
	qshot.sql.events.NO_EVENTS = False
if __name__=='__main__':
	version_cleanup_name()

def __rulletrappen_version_cleanup_name():
	qshot.sql.events.NO_EVENTS = True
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
	qshot.sql.events.NO_EVENTS = False


def version_cleanup_master(projectnames=None):
	qshot.sql.events.NO_EVENTS = True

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
	qshot.sql.events.NO_EVENTS = False


def note_cleanup():
	qshot.sql.events.NO_EVENTS = True
	#tasks = m.Task.query_include_retired(joinedload=['notes', 'tasks']).all()
	notes = m.Note.query_include_retired(joinedload=['tasks'], precommit=False).filter(m.Note.projectname==None).all()
	shots = m.Shot.query_include_retired(precommit=False).all()
	assets = m.Asset.query_include_retired(precommit=False).all()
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
	qshot.sql.events.NO_EVENTS = False

def notes_cleanup2():
	qshot.sql.events.NO_EVENTS = True
	import time
	tm = time.time()
	notes = m.Note.find(joinedload=['tasks','shots','assets'])
	print 'GIGA QUERY', time.time()-tm

	no_entity,no_tasks,no_project = [], [], []
##	no_tasks = m.Note.find(m.Note.id.in_([2934L, 2935L, 2936L, 2937L, 2938L, 2939L,
##	                                      2940L, 2941L, 2942L, 2943L, 2944L, 2945L,
##	                                      2946L, 2947L, 3080L, 3084L, 3085L, 3086L,
##	                                      3087L, 3088L, 3089L, 3090L, 3091L, 3092L]))
##	no_project = m.Note.find(m.Note.id.in_([2934L, 2935L, 2936L, 2937L, 2938L, 2939L,
##	                                      2940L, 2941L, 2942L, 2943L, 2944L, 2945L,
##	                                      2946L, 2947L, 3080L, 3081L, 3082L, 3083L,
##	                                      3084L, 3085L, 3086L, 3087L, 3088L, 3089L,
##	                                      3090L, 3091L, 3092L]))
	no_project = []
	for n in notes:
		if not n.project:
			no_project.append(n)
		if not n.shots and not n.assets:
			no_entity.append(n)
		if not n.tasks:
			no_tasks.append(n)

##	for n in no_entity:
##		prinxt n.subject, n.tasks
	import qshot.entities.note.note_edit_scratch as notescratch
	for n in no_tasks:
		link_type = 'KUK'
		if len(n.shots)>0:
			link_type = 'Shot'
		elif len(n.assets)>0:
			link_type = 'Asset'

		print link_type, n.step, 'shots:', n.shots, 'assets:', n.assets
		print
		if n.step:
			print link_type, n.step, 'shots:', n.shots, 'assets:', n.assets
			print link_type, n.step, 'shots:', n.shots, 'assets:', n.assets
			if n.shots or n.assets:
				notescratch.link_to_task(link_type, n)

	for n in no_project:
		#prinxt n.subject, n.shots, n.assets, n.tasks
		#	notescratch.link_to_task(n)
		if n.assets:
			n.project = n.assets[0].project
		elif n.shots:
			n.project = n.shots[0].project
		elif n.tasks:
			n.project = n.tasks[0].project

	m.Note.commit()
	qshot.sql.events.NO_EVENTS = False

import pprint
def solan_notes_cleanup():
	qshot.sql.events.NO_EVENTS = True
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
	qshot.sql.events.NO_EVENTS = False

def _do_solan_note(f, s, step):
	#qshot.sql.events.NO_EVENTS = True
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
	#qshot.sql.events.NO_EVENTS = False

def knutsen_descr2note():
	qshot.sql.events.NO_EVENTS = True
	assets = m.Asset.find(m.Asset.projectname=='knutsen', joinedload=['tasks'])
	step = 'design'
	for ent in assets:
		prjcode = ent.project.code
		if ent.description:
			tasks = dict((t.step, t) for t in ent.tasks)
			args = dict(code='%s/%s/%s/screenplayAssets'%(prjcode, ent.code, 'design'),
				        author = 'Jo',
				        subject = 'Screenplay Assets',
				        content = ent.description,
				        assets = [ent],
				        link_code = ent.code,
				        linked_entity_type = 'Asset',
				        type = 'comment',
				        step = step,
				        projectname = prjcode,
				        project_id = ent.project_id,
				        tasks = [tasks.get(step)])
			print args
			note = m.Note(**args)
			m.Note.session.add(note)
	m.Note.commit()
	qshot.sql.events.NO_EVENTS = False


def task_cleanup_code(projectname, entity_types=None):
	types = entity_types or ['Asset','Sequence','Shot']
	types = [x.lower() for x in types]

	tasks2 = api.find('Task', projectname=projectname)
	assets = tasks2.assets
	seqs = tasks2.sequences
	shots = tasks2.shots

	tasks = m.Task.find(m.Task.projectname==projectname,
	                    m.Task.custom_task==False,
	                    joinedload=types)
	for t in tasks:
		for typ in types:
			link = getattr(t, typ)
			link_type = typ.capitalize()
			if link:
				code = '%s_%s' % (link.code, t.step)
				if t.code != code:
					PRINT(link_type.ljust(10) + t.code.ljust(60,'.') + code)
					t.code = code
					if t.link_type != link_type:
						PRINT(u'link_type %s=%s' % (t, link_type))
						t.link_type = link_type
	m.Task.commit()


def task_cleanup_retired(projectname):
	tasks = m.Task.find(m.Task.projectname==projectname,
	                    joinedload=['asset','sequence','shot'])
	for t in tasks:
		if not any([t.asset, t.shot, t.sequence, t.custom_task]):
			qshot.PRINT(t)

if __name__=='__main__':
	task_cleanup_code('odd')
	#task_set_thumbnail_asset()

	#knutsen_asset_descr2note()
	#shot_set_thumbnail(['pelle2'])
	#version_cleanup_master(['kongsberg'])
	#version_pelle_errors()
	#version_cleanup_seqid()
	#version_cleanup_master()