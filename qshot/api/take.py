import qshot
from qshot.sql.model import Project, Shot, Take, Activity
import qshot.api._base as api_base

def get_code(shotname, layer, takenum=1, exposure=1, **swallow):
	return '%s_%s_t%s' % (shotname, layer, takenum)#, exposure)


def create_if(project, shot, code, commit=True, data=None):
	"""Create a single take if it doesn't exist. If it does, just return it."""

	project = api_base.resolve('Project', project)
	take = api_base.resolve('Take', code, project, errors='ignore')
	created = False
	if not take:
		take = Take(code, project)
		take.add_to_session()
		created = True
	take.NEW = created 

	import socket, os
	hostname = socket.gethostname().capitalize()
	
	if created:
		# goddamnit
		take.machine = hostname
		take.local_shoot = True
		take.commit()

		username = qshot.LoggedInUser.name
		#username = os.getenv('USER', os.getenv('USERNAME'))
		if not username:
			activity.created_by_str = hostname
			username = hostname
			text = 'Created on %s' % hostname
		else:
			text = 'Created by %s on %s' % (username, hostname)

		data = data.copy()
		data['qshot_environment'] = qshot.get_environment(False)

		activity = Activity('Created Take: %s/%s/%i' \
		                    % (shot.projectname, code, shot.id),
		                    name = 'Created Take: %s, take %s' % (data['layer'],data['takenum']),
		                    project_id = shot.project_id,
		                    projectname = shot.projectname,
		                    shotname = shot.code,
		                    shot_id = shot.id,
		                    take_code = take.code,
		                    take_id = take.id,
		                    entity_code = take.code,
		                    entity_type = 'Take',
		                    entity_id = take.id,
		                    text = text,
		                    data = data)
		activity.created_by_str = username
		activity.add_to_session()
		activity.commit()

	elif commit:
		take.commit()

	return take


def update(take,
           code         = qshot.NO_VALUE,
           name         = qshot.NO_VALUE,
           project      = qshot.NO_VALUE,
           sequence     = qshot.NO_VALUE,
           shots        = qshot.NO_VALUE,
           shotname     = qshot.NO_VALUE,
           versions     = qshot.NO_VALUE,
           finished     = qshot.NO_VALUE,

           layer        = qshot.NO_VALUE,
           takenum      = qshot.NO_VALUE,
##           exposure_num = qshot.NO_VALUE,
           exposures    = qshot.NO_VALUE,
           status       = qshot.NO_VALUE,
           created      = qshot.NO_VALUE,

           image_quality= qshot.NO_VALUE,
           length_full  = qshot.NO_VALUE,
           length_real  = qshot.NO_VALUE,
           length_xsheet= qshot.NO_VALUE,

           head         = qshot.NO_VALUE,
           cut_in       = qshot.NO_VALUE,
           cut_out      = qshot.NO_VALUE,
           tail         = qshot.NO_VALUE,

           animator     = qshot.NO_VALUE,
           lighting_camera = qshot.NO_VALUE,
           camera_assistant = qshot.NO_VALUE,
           camera       = qshot.NO_VALUE,
           lens         = qshot.NO_VALUE,
           iso          = qshot.NO_VALUE,
           aperture     = qshot.NO_VALUE,
           shutter      = qshot.NO_VALUE,
           camera_motion= qshot.NO_VALUE,
           aspect       = qshot.NO_VALUE,
           rotate       = qshot.NO_VALUE,
           comment      = qshot.NO_VALUE,
##           path_root    = qshot.NO_VALUE,
           audio        = qshot.NO_VALUE,
           audio_offset = qshot.NO_VALUE,
           local_shoot  = qshot.NO_VALUE,
           moved        = qshot.NO_VALUE,
           _thumbnail   = qshot.NO_VALUE,
##           xml          = qshot.NO_VALUE,
           commit = True):
	take = api_base.resolve('Take', take)
	if status != qshot.NO_VALUE:
		status
	#print '\n\nUPDATE TAKE', take
	#print "old ap, new ap: '%s' / '%s'" % (take.aperture, aperture)
	#if shots!=-1 and not isinstance(shots, )
	args = locals().copy()
	del(args['take'], args['commit'])
	changed = []
	for k, v in args.items():
		current_value = getattr(take, k)
		if v != qshot.NO_VALUE and v != current_value:
			if v in ('',None) and current_value in ('', None):
				continue
			try:
				if v != getattr(take, k):
					print 'Update %s' % take, " > %s = '%s' (was '%s')" % (k, v, getattr(take, k))
			except:
				pass
			changed.append([take, k, v])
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