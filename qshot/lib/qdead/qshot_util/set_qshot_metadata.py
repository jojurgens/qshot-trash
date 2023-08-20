__all__= ['get_qshot_metadata']
import os, sys
import logging
import datetime as dt
from qshot.qsix import basestring, reload

import qshot
import qshot.api as qshot_api
from qshot.filesys.projectpaths import resolve

if 'qshot' in __file__:
	from qshot.lib import qdead
	import qshot.lib.qdead.api.query as api_query
else:
	import qdead
	import qdead.api.query as api_query
	reload(api_query)

LOG = logging.getLogger('qdead.qshot')

def get_qshot_metadata(job, outdir=None, return_entity_hash=True):
	if isinstance(job, basestring):
		job = api_query.find_jobs(_id=job)
		if job:
			job = job[0]
		else:
			LOG.warn('Job not found. Aborting...')
			return

	DATA = {
		'version': None,
		'task': None,
		'shot': None,
		'JEFF_BEZOS_IS_BALD': True,
		'JobExtraInfo': {},
		'JobExtraInfoKeys': qdead.EXTRA_INFO_NAMES
	}
	if not outdir:
		if not job['OutDir']:
			if 'ClothStitch' in job.Props.Name and not job.OutDir:
				# Special hack for ClothStitch jobs, cause I really don't
				# want to dig into QCache and be attacked by a group of angry
				# killer wasps that suddenly pop out from their hiding place
				# inside some evil code
				arguments = [x for x in job.Props.PlugInfo if x[0]=='Arguments']
				try:
					outdir = arguments[0][1].split("ccw.createClothWrap(\'")[1].split('\',renderPurpose=')[0]
				except Exception as err:
					DATA['message'] = ('ERROR: Failed to extract renderdir from job arguments')
					return DATA
			else:
				DATA['message'] = ('ERROR: output_dirs not set on job. Cannot do shit here')
				return DATA
		else:
			outdir = job['OutDir'][0]

	version     = resolve.resolve_version(outdir)
	versiondata = resolve.get_versiondata(outdir)
	versiondata['project'] = qshot._entity_hash(versiondata['project'])
	DATA['versiondata'] = versiondata

	if version:
		LOG.info('Resolved version %s' % version)
		DATA.update({
			'JobExtraInfo': [
				version.project.code,
				version.sequence.code,
				version.shot.code,
				version.code,
				version.step,
				version.layer,
				str(version.shot_id),
				str(version.id),
				''],
			'version': version,
			'project': version.project,
			'shot': version.shot
        })
		tasks = qshot_api.find('Task', step=version.step, shot_id=version.shot_id)

	else:
		# version doesnt exist yet. We should still set task status - and maybe
		# even create version, but deal with later

		DATA['JobExtraInfo'] = [
				versiondata['project']['code'],
				versiondata['seq'],
				versiondata['shot'],
				'',
				versiondata['step'],
				versiondata['layer'],
				'', '', '',  ''
			]

		shots = qshot_api.find('Shot',
							  project_id = versiondata['project']['id'],
							  code = versiondata['shot'])
		if shots.execute():
			DATA['JobExtraInfo'][6] = str(shots[0].id)
			DATA['shot'] = shots[0]

			tasks = qshot_api.find('Task',
								   shot_id = shots[0].id,
								   step = versiondata['step'])
		DATA['project'] = versiondata.pop('project')

	if tasks.execute():
		DATA['JobExtraInfo'][8] = str(tasks[0].id)
		DATA['task'] = tasks[0]

	if return_entity_hash:
		for k in ('project', 'version', 'shot', 'task'):
			DATA[k] = qshot._entity_hash(DATA.get(k))

	return DATA

if __name__=='__main__':
	data1 = get_qshot_metadata('633eba76dc914e01a9bd51c7') # NO OUTPUT PATH
	data2 = get_qshot_metadata('633ea7fcdc914e01a9bd4d80') # FAILS ON LINUX: <Job 'heltsuper: q901.0_s003.0 - GroomStitch' (63317b10c5d0f201b57090fc) at 0x7F061EDB364>
	DATA