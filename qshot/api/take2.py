import import os, socket
import qshot
from qshot.sql.model import Project, Shot, Take, Activity
import _base as api_base

def get_code(shotname, layer, takenum=1, exposure=1, **swallow):
	return '%s_%s_t%s' % (shotname, layer, takenum)#, exposure)


def create(project, shot, code, layer, takenum, local_shoot, **kwargs):
	"""Create a single take if it doesn't exist. If it does, UniqueNameError will be raised."""

	project = api_base.resolve('Project', project)
	shot = api_base.resolve('Shot', shot, project)
	take = api_base.resolve('Take', code, project, errors='ignore')
	hostname = socket.gethostname()
	if take:
		raise qshot.UniqueNameError(code)
	created = False

	take = Take(code, project,
                shots = [shot],
                layer = layer,
                takenum = takenum,
                local_shoot = local_shoot)
	if local_shoot:
		take.machine = hostname

	take_columns = take.columns()
	for k,v in kwargs.items():
		if k not in take_columns:
			raise KeyError(k)

	take.add_to_session()
	created = True
	#take.NEW = created

	take.commit()

##	import socket, os
##	hostname = socket.gethostname().capitalize()
##
##	if created:
##		# goddamnit
##		take.machine = hostname
##		take.local_shoot = True
##		take.commit()

	username = qshot.LoggedInUser.name
	#username = os.getenv('USER', os.getenv('USERNAME'))
	if not username:
		activity.created_by_str = hostname
		username = hostname
		text = 'Created on %s' % hostname
	else:
		text = 'Created by %s on %s' % (username, hostname)

	activity_data = take.extract()
	activity_data['qshot_environment'] = qshot.get_environment(False)

	activity = Activity('Created Take: %s/%s (%i)' \
                        % (shot.projectname, code, take.id),
                        name = 'Created Take: %s, take %s' % (activity_data['layer'], activity_data['takenum']),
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
                        data = activity_data)
	activity.created_by_str = username
	activity.add_to_session()
	activity.commit()

	return take


def update(take,
           code         = qshot.NULL,
           name         = qshot.NULL,
           project      = qshot.NULL,
           sequence     = qshot.NULL,
           shots        = qshot.NULL,
           shotname     = qshot.NULL,
           versions     = qshot.NULL,
           finished     = qshot.NULL,

           layer        = qshot.NULL,
           takenum      = qshot.NULL,
##           exposure_num = qshot.NULL,
           exposures    = qshot.NULL,
           status       = qshot.NULL,
           created      = qshot.NULL,

           image_quality= qshot.NULL,
           length_full  = qshot.NULL,
           length_real  = qshot.NULL,
           length_xsheet= qshot.NULL,

           head         = qshot.NULL,
           cut_in       = qshot.NULL,
           cut_out      = qshot.NULL,
           tail         = qshot.NULL,

           animator     = qshot.NULL,
           lighting_camera = qshot.NULL,
           camera_assistant = qshot.NULL,
           camera       = qshot.NULL,
           lens         = qshot.NULL,
           iso          = qshot.NULL,
           aperture     = qshot.NULL,
           shutter      = qshot.NULL,
           camera_motion= qshot.NULL,
           aspect       = qshot.NULL,
           rotate       = qshot.NULL,
           comment      = qshot.NULL,
##           path_root    = qshot.NULL,
           audio        = qshot.NULL,
           audio_offset = qshot.NULL,
           local_shoot  = qshot.NULL,
           moved        = qshot.NULL,
           _thumbnail   = qshot.NULL,
##           xml          = qshot.NULL,
           commit = True):
	take = api_base.resolve('Take', take)
	if status != qshot.NULL:
		status
	#print '\n\nUPDATE TAKE', take
	#print "old ap, new ap: '%s' / '%s'" % (take.aperture, aperture)
	#if shots!=-1 and not isinstance(shots, )
	args = locals().copy()
	del(args['take'], args['commit'])
	changed = []
	for k, v in args.items():
		current_value = getattr(take, k)
		if v != qshot.NULL and v != current_value:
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