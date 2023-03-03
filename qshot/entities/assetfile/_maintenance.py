from __future__ import print_function
from qshot import Path, constants as c
from qshot.sql.model import Asset, Shot, Assetfile, Task
import qshot.sql.events as ev
ev.NO_EVENTS2 = True
Gallery = Assetfile

##g = Assetfile('banana')
##t = Task('basj')
##ass  = Asset('a')
##ass.tasks = [t]
##ass.files = [g]
##g.task = t
##g.add_to_session()
##g.commit()
##g.task
##g.asset.tasks

def set_link_code(items):
	for f in items:
		isinstance(f, Assetfile)
		assert f.projectname==f.project.code
		if f.asset:
			assert f.link_type=='Asset'
			f.link_code = f.asset.code
		elif f.shot:
			assert f.link_type=='Shot'
			f.link_code = f.shot.code
	Assetfile.commit()

def find_task_by_step(item):
	tasks = None
	if item.step:
		if item.link_type=='Shot':
			tasks = [x for x in item.shot.tasks if x.step==item.step]
		if item.link_type=='Asset':
			item.project
			item.shot
			item.task
			asset = item.asset
			shots = asset.shots
			seqs = asset.sequences
			tasks = asset.tasks
			tasks = [x for x in tasks if x.step==item.step]
	if tasks:
		return tasks[0]

if __name__=='__main__':
	PROJECTNAME = 'kutoppen'
	items = Assetfile.find(Assetfile.projectname==PROJECTNAME)#, joinedload=['shot','asset']
	#Shot.find(Shot.projectname==PROJECTNAME, precommit=False)
	#Asset.find(Asset.projectname==PROJECTNAME, precommit=False)
	items = sorted(items, key=lambda x: x.path_origin)

	from qshot.config.tasks	import get_steps
	assteps = [x.code for x in get_steps('Asset',PROJECTNAME)]

	for f in items:
		isinstance(f, Assetfile)
		#assert f.projectname==f.project.code
		if f.step:
			import sqlalchemy.exc
			try:
				print(find_task_by_step(f), f.step, f.link_code)
				task = find_task_by_step(f)
			except sqlalchemy.exc.ResourceClosedError as err:
				print('-'*100)
				print(repr(err))
				print('-'*100)
				# Whaaaaaat - why is THIS happening? One nano second later it's working again
				print(find_task_by_step(f), f.step, f.link_code)
				task = find_task_by_step(f)
			if task:
				f.task = task
	Assetfile.commit()
	Assetfile

##	if f.type.lower() in assteps:
##		print f.type, f.link_type,  f.type, f.link_code, f.asset_id, f.shot_id, f.path_origin
##	elif (f.path_origin
##	    and not f.path_origin.lower().startswith('c:')
##	    and f.link_type=='Asset'):
##		print f.link_type,  f.type, f.link_code, f.asset_id, f.shot_id, f.path_origin
##	#'output/render




def set_project_on_assetfiles():
	ASSETFILES = Assetfile.query(joinedload=['asset','project'])\
	                      .filter(or_(Assetfile.projectname=='',
	                                  Assetfile.projectname==None,
	                                  Assetfile.code=='',
	                                  Assetfile.code==None))
	ASSETFILES = sorted(ASSETFILES, key=lambda af: (af.projectname, af.path))


	changed = False
	for af in ASSETFILES:
		if not af.project_id:
			af.project = af.asset.project
			changed = True

		if not af.projectname:
			af.projectname = af.project.code
			print(af.projectname, af)
			changed = True

		if not af.code:
			af.code = Path(af.path).name
			changed = True
	if changed:
		Assetfile.commit()

if __name__=='__main__':
	set_project_on_assetfiles()


##for af in ASSETFILES:
##	if not Path(af.path).exists():
##		print af.projectname, af.id, af.asset, af.path, af.path_origin

##	if 'qshot_storage' in af.path:
##		continue
##	source = af.path
##	if 'r:' in source.lower():
##		continue
##	source_copy = thumbnail.copy_source_image('Assetfile', af.id, af.path)
##	af.path_origin = af.path
##	af.path = source_copy
##
##	print '\n%s\n%s' % (af.path_origin, af.path)
##
##	if af[c.THUMBNAIL]:
##		thumb_entry = extract_thumbnail(af[c.THUMBNAIL])
##		thumb_entry['thumbnail_origin'] = af.path_origin
##		thumb_entry['thumbnail_source'] = af.path
##		af._thum bnail = str(thumb_entry)

##Assetfile.commit()



# auto update from knutsen design folders
##from qshot.qt import QtGui
##qapp = QtGui.QApplication([])
##
##from qshot.sql.model import Asset, Assetfile, not_
##from qshot import Path
##import qshot.gui.thumbnail.thumbnail as thumbnail
##
##ASSETS = Asset.find(Asset.projectname=='knutsen', not_(Asset.code.like('%_props')))
##ASSETFILES = None#Assetfile.find(Assetfile.path_thumbnail_source.like('%knutsen%'))
##for ASS in ASSETS:
##	path = Path(ASS.path_root, 'design')
##	if not path or not path.exists():
##		continue
##
##	images = path.images()
##	images = [img for img in images if 'thumbnail' not in img.lower()]
##	if images:
##		print('-'*80) + '\n%s\n\t' % ASS.code
##		print '\n\t'.join(images)
##		#status = None
##		#if 'approved' in
##		thumbnail.ASSETFILE_DROP(ASS, images,
##		                         type = 'Design',
##		                         step = 'design',
##		                         format = 'image',
##		                         projectname = 'knutsen')
