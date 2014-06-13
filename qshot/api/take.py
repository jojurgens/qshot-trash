from qshot.sql.model import Project, Shot, Take
from qshot.api._base import resolve

def get_code(shotname, layer, takenum=1, exposure=1):
	return '%s_%s_t%s_x%s' % (shot.code, layer, takenum, exposure)


def create_if(project, shot, code, commit=True):
	"""Create a single take if it doesn't exist. If it does, just return it."""
##              shot = '',
##              code = '',
##              name = '',
##              layer = '',
##              takenum = 1,
##              exposure = 1,
##              head = 0,
##              tail = 0,
##              takedir = '',
##              length_full = 0,
##              path_root = '',
##              commit = True,
##              **swallow):
##	"""Create a single take if it doesn't exist. If it does, just return it."""
##	if not project:
##		project = swallow.pop('project_name', swallow.pop('projectname', None))
##	if not shot:
##		shot = swallow.pop('shot_name', swallow.pop('shotname', None))
##	if not shot or not project:
##		raise Exception('ArgumentError: project/shot')

	#takepaths = paths.get_paths(**takedata)

	project = resolve('Project', project)
	#shot = resolve('Shot', shot, project, joinedload=['audio_file'])
	#if not code:
	#	code = '%s_%s_t%s_x%s' % (shot.code, layer, takenum, exposure)
	take = resolve('Take', code, project, errors='ignore')
##	log('db project: %s' % project)
##	log('db shot: %s' % shot)
##	log('db take: %s' % take)
	created = False
	if not take:
		take = Take(code, project)
		"""
Should we set all data over again each time calling create_if
-- it may have changed, but that becomes hard to keep track of
We should probably only call this with the most basic data, then update it afterwards
in a separate function
"""

####		log('Create take')
##		take = Take(code =  code,
##		            name = name or code,
##		            project = project,
##		            shots = [shot],
##		            audio_file = shot.audio_file,
##		            take = takenum,
##		            layer = layer,
##		            exposure = exposure,
##		            #status = 'Created',
##		            head = head,
##		            tail = tail,
##		            length_full = length_full,
##		            path_root = path_root,
##		            seqname = shot.seqname,
##		            shotname = shot.code)
		take.add_to_session()
		created = True
	#take.audio_file = shot.audio_file
	#take.audio = take.audio_file.path
	take.NEW = created

	if commit and created:
		take.commit()
	return take


def update(take,
           code      = -1,
           name      = -1,
           finished  = -1,
           #seqname   = -1,
           #shotname  = -1,
           layer     = -1,
           takenum   = -1,
           exposure_num = -1,
           image_quality = -1,
           status    = -1,
           length_full = -1,
           length_real = -1,
           head      = -1,
           tail      = -1,
           animator  = -1,
           lighting_camera = -1,
           camera_assistant = -1,
           camera    = -1,
           lens      = -1,
           iso       = -1,
           aperture  = -1,
           shutter   = -1,
           camera_motion = -1,
           aspect    = -1,
           comment   = -1,
           path_root = -1,
           audio     = -1,
           audio_offset = -1,
           _thumbnail   = -1,
           xml          = -1,
           commit = True):
	take = resolve(take)
	#if shots!=-1 and not isinstance(shots, )
	args = locals().copy()
	del(args['take'], args['commit'])
	for k, v in args.items():
		if v != -1:
			setattr(take, k, v)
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