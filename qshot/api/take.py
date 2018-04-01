import qshot
import qshot.sql.model as m #import Project, Shot, Take, Activity

if qshot.debug.API_REORGANIZE:
	from .. import _base as base
	from .. find import find
else:
	import _base as base
	from find import find

def get_code(shotname, layer, takenum=1, exposure=1, **swallow):
	return '%s_%s_t%s' % (shotname, layer, takenum)#, exposure)


def create_if(project, shot, code, commit=True, data=None):
	"""Create a single take if it doesn't exist. If it does, just return it."""

	project = base.resolve('Project', project)
	take = base.resolve('Take', code, project, errors='ignore')
	created = False
	if not take:
		take = m.Take(code, project)
		take.add_to_session()
		created = True
	take.NEW = created

	import socket, os
	hostname = socket.gethostname().c_apitalize()

	if created:
		# goddamnit
		take.machine = hostname
		take.local_shoot = True
		take.commit()

		username = qshot.LoggedInUser.name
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
		                    group = 'take_created',
		                    text = text,
		                    data = data)
		activity.created_by_str = username
		activity.add_to_session()
		activity.commit()

	elif commit:
		take.commit()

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
           # exposure_num = qshot.NULL,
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
           # path_root    = qshot.NULL,
           audio        = qshot.NULL,
           audio_offset = qshot.NULL,
           local_shoot  = qshot.NULL,
           moved        = qshot.NULL,
           _thumbnail   = qshot.NULL,
           # xml          = qshot.NULL,
           commit = True):
	take = base.resolve('Take', take)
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


def get_master_version(take):

	master_versions = [x for x in take.versions  if x.master]
	return api.version.sort_by_step(master_versions)[-1]


if __name__=='__main__':
	versions = find('Version', projectname='hakkebakke', shotname='q008.7_s062.0')
	takes = find('Take', projectname='hakkebakke', shotname='q008.7_s062.0')
	takes[0].master_version()
	takes
##if __name__=='__main__':
##	from qshot.sql.model import set_sqlite_session
##	set_sqlite_session()
##	project = Project('test')
##	shot = Shot('shot1', project=project)
##	project.add_to_session()
##	take = create_if(project='test', shot='shot1', layer='anim')
##	take2 = create_if(project='test', shot='shot1', layer='anim')
##	assert take is take2
##	assert take.code == 'shot1_anim_t1_x1'