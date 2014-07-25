from qshot.sql.model import Project, Shot, Take
import qshot.api._base as api_base

def get_code(shotname, layer, takenum=1, exposure=1, **swallow):
	return '%s_%s_t%s' % (shotname, layer, takenum)#, exposure)


def create_if(project, shot, code, commit=True):
	"""Create a single take if it doesn't exist. If it does, just return it."""

	project = api_base.resolve('Project', project)
	take = api_base.resolve('Take', code, project, errors='ignore')
	created = False
	if not take:
		take = Take(code, project)
		take.add_to_session()
		created = True
	take.NEW = created

	if commit and created:
		take.commit()
	return take


def update(take,
           code      = -1,
           name      = -1,
           project   = -1,
           sequence  = -1,
           shots     = -1,
           shotname  = -1,
           versions  = -1,
           finished  = -1,

           layer     = -1,
           takenum   = -1,
           exposure_num = -1,
           exposures = -1,
           status    = -1,

           image_quality = -1,
           length_full = -1,
           length_real = -1,
           length_xsheet = -1,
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
	take = api_base.resolve('Take', take)
	#if shots!=-1 and not isinstance(shots, )
	args = locals().copy()
	del(args['take'], args['commit'])
	for k, v in args.items():
		if v != -1:
			setattr(take, k, v)
	if commit:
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