from __future__ import print_function
from qshot.qsix import map2

def create_xsheets(projectname, seqname, callback=None,
                   overwrite=False, _swallow=False,
                   shotname='', backup=False,
                   return_created_xsheets = False):
	"""
	Qshot creates a single Dragon project with one take for each shot, in which
	someone can write the x-sheet info and english translation of the
	dialogue.

	Later, when the actual animation takes are created for the shot in question,
	Qshot copies the *take.xml* belonging to the corresponding xsheet into the
	anim take folder.

	**Qshot gui:** Right click a sequence in the Sequence page and select *Create
	X-Sheet*. The audio will be generated first for all shots in the sequence,
	then the x-sheets. ::

	   >>> import qshot.dragon as dr
	   >>> dr.create_xsheet('solan2', 'q001.0', 'q001.0_s001.0', overwrite=False)
	   'N:/solan2/footage/q001.0/xsheet/q001.0_xsheet']

	The xsheet project contains one take for each shot:
	::

	   PROJECTDIR/footage/SEQ/xsheets/xsheet_SEQ.dgn/xsheet_SEQ_Take_s001-0
	   PROJECTDIR/footage/SEQ/xsheets/xsheet_SEQ.dgn/xsheet_SEQ_Take_s002-0

	"""
	DRY_RUN = False
	CREATE_DB_RECORD = True

	from qshot.sql.model import Shot
	import qshot.api.task as api_task
	query = Shot.query(joinedload=['tasks','sequence'])\
	            .filter(Shot.projectname==projectname,
	                    Shot.seqname==seqname)
	if shotname:
		query = query.filter(Shot.code==shotname)
	shots = query.all()

	cutlist = cuts.get_cutlist(projectname, seqname, shots=shots)

	#cuts.print_table(cutlist)
	if overwrite in ('0','False'): # huh?
		overwrite = False
	if overwrite in ('1','True'): # huh? huh?
		overwrite = True

	created = []
	for cut in cutlist:
		paths = take_paths.get_paths(projectname, seqname,
		                             get_audio=False,
		                             **cut)
		import qshot.programs.dragon.create_take as create_take
		xml = create_take.create_xsheets(xsheet_path = paths['xsheet'],
		                                 overwrite = overwrite,
		                                 callback = callback,
		                                 backup = backup,
		                                 dry_run = DRY_RUN,
		                                 **cut)
		if xml:
			created.append(xml)

##	# set xsheet task to ready (create if it doesnt exist)
##	for s in shots: # s = shots[0]
##		xtask = [t for t in s.tasks if t.step=='xsheet']
##		if not xtask:
##			api_task.create(s, 'xsheet', 'rdy', commit=False)
##		else:
##			if xtask[0].status in ('',None,'wtg'):
##				xtask[0].status = 'rdy'
##
##	Shot.commit()

	print('Created %i xsheet takes' % len(cutlist))

	_create_xsheet_activity(created, shots[0].sequence,
	                        dry_run = (DRY_RUN or not CREATE_DB_RECORD))

	if return_created_xsheets:
		return created
	else:
		return paths['xsheet']

def _create_xsheet_activity(created, seq, dry_run=False):
	from qshot.sql.model import Activity
	activity_data = dict(code = 'Created Xsheets %s/%s' % (seq.projectname, seq.code),
	                     name = 'Created Xsheets',
	                     project_id = seq.project_id,
	                     projectname = seq.projectname,
	                     entity_code = seq.code,
	                     entity_type = 'Sequence',
	                     entity_id = seq.id,
	                     sequence_code = seq.code,
	                     sequence_id = seq.id,
	                     text = (('Exported %i xsheets.') % (len(created))),
	                     data = map2(str, created))

	activity = 	Activity(**activity_data)
	if not dry_run:
		activity.add_to_session()
		activity.commit()
