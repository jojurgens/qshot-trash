from qshot.sql.model import Project, Shot, Take

def create_if(project = '',
              shot = '',
              code = '',
              name = '',
              layer = '',
              takenum = 1,
              exposure = 1,
              head = 0,
              tail = 0,
              takedir = '',
              length_full = 0,
              path_root = '',
              commit = True,
              **swallow):
	"""Create a single take if it doesn't exist. If it does, just return it."""
	if not project:
		project = swallow.pop('project_name', swallow.pop('projectname', None))
	if not shot:
		shot = swallow.pop('shot_name', swallow.pop('shotname', None))
	if not shot or not project:
		raise Exception('ArgumentError: project/shot')

	from qshot.api._base import resolve
	#takepaths = paths.get_paths(**takedata)

	project = resolve('Project', project)
	shot = resolve('Shot', shot, project, joinedload=['audio_file'])
	if not code:
		code = '%s_%s_t%s_x%s' % (shot.code, layer, takenum, exposure)
	take = resolve('Take', code, project, errors='ignore')
##	log('db project: %s' % project)
##	log('db shot: %s' % shot)
##	log('db take: %s' % take)

	created = False
	if not take:
##		log('Create take')
		take = Take(code =  code,
		            name = name or code,
		            project = project,
		            shots = [shot],
		            audio_file = shot.audio_file,
		            take = takenum,
		            layer = layer,
		            exposure = exposure,
		            #status = 'Created',
		            head = head,
		            tail = tail,
		            length_full = length_full,
		            path_root = path_root,
		            seqname = shot.seqname,
		            shotname = shot.code)
		take.add_to_session()
		created = True
	#take.audio_file = shot.audio_file
	#take.audio = take.audio_file.path
	take.NEW = created

	if commit and created:
		take.commit()
	return take


if __name__=='__main__':
	from qshot.sql.model import set_sqlite_session
	set_sqlite_session()
	project = Project('test')
	shot = Shot('shot1', project=project)
	project.add_to_session()
	take = create_if(project='test', shot='shot1', layer='anim')
	take2 = create_if(project='test', shot='shot1', layer='anim')
	assert take is take2
	assert take.code == 'shot1_anim_t1_x1'