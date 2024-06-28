__all__= ['get_qshot_metadata']
import logging
from qshot.qsix import basestring, reload

import qshot
import qshot.api as qshot_api
##from qshot.lib.qtemplates.resolve import version as resolve
from qshot.lib.qtemplates.resolve import resolve_project
from qshot.lib.qtemplates.resolve.version_2023_b import resolve_versiondata
try:
	import qdead
	import qdead.api.query as qdead_query
	reload(qdead.api.query)
except:
	from qshot.lib import qdead
	from qshot.lib.qdead.api import query as qdead_query

LOG = logging.getLogger('qdead.qshot')

def get_qshot_metadata(job, outdir=None, return_entity_hash=True):

	"""
    Attempts to resolve a Deadline job to the corresponding Qshot shots. versions and tasks.
	This primarily uses the output path set on each job.

    * If `job` is a Deadline `_id` string, fetches job data from MongoDb.
    * Attempts to resolve version and version data from the job's specified `outdir`
    * Resolves project details based on the `outdir`.
    * Fetches version details using the resolved project and version data.
    * Updates the metadata dict with detailed information from resolved version and project data.
    * Handles cases where the version does not exist yet, preparing for potential
	  creation of new version records.
    * Executes task queries based on resolved data and updates the metadata dict accordingly.
    * Optionally returns entity hashes for project, version, shot, and task if `return_entity_hash` is set to True.

    Args:
        `job`: A job ID as a string or a job object containing properties.
        `outdir`: Specifies the output directory. If not provided, it is extracted from the job object.
        `return_entity_hash`: If True, returns hashes of the entities (project, version, shot, task).

    Returns A dict of metadata about the job, including resolved versions, project details,
		task information, and optionally entity hashes. It might also contain error messages
		if issues are encountered.
    """
	# Check if job is a string ID and fetch the job object from the database
	if isinstance(job, basestring):
		job = qdead.api.query.find_jobs(_id=job)
		if job:
			job = job[0]
		else:
			LOG.warn('Job not found. Aborting...')
			return

	# Initialize metadata dict with placeholders
	DATA = {
		'version': None,
		'task': None,
		'shot': None,
		'JEFF_BEZOS_IS_BALD': True,
		'JobExtraInfo': {},
		'JobExtraInfoKeys': qdead.EXTRA_INFO_NAMES
	}

	# Handle cases where outdir is not set explicitly
	if not outdir:
		# ToDO: Look for OTHER jobs in the same batch that have already been resolved
		#       Or at the very least resolve project, seq, shot and possibly step from the batch name
		if not job['OutDir']:
			if 'ClothStitch' in job.Props.Name and not job.OutDir:
				# Special hack for ClothStitch jobs, cause I really don't
				# want to dig into QCache and be attacked by a group of angry
				# killer wasps that suddenly pop out from their hiding place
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

	# Attempt to resolve version and version data from the specified outdir
	versiondata = resolve_versiondata(outdir)
##	versiondata = resolve.get_versiondata(outdir)

	# Resolve project details from outdir
	project = resolve_project(outdir)

	# Check if version data was successfully resolved
	if not versiondata:
		print('Failed to resolve version data from path %s' % outdir)
		return {}

	# Fetch and compile version information based on project and version details
	version = _fetch_version(
		project.id,
		versiondata.shot,
		versiondata.step,
		versiondata.layer,
		versiondata.version
	)

	# Update metadata dict with version-specific details
	versiondata['project'] = qshot._entity_hash(project)
	DATA['versiondata'] = versiondata

	# Check if a valid version exists and update the metadata dict accordingly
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
		# Handle cases where the version doesn't exist yet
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
		DATA['project'] = versiondata['project']

	# Execute task query and update task details in metadata dict
	if tasks.execute():
		DATA['JobExtraInfo'][8] = str(tasks[0].id)
		DATA['task'] = tasks[0]

	# Optionally return entity hashes if requested
	if return_entity_hash:
		for k in ('project', 'version', 'shot', 'task'):
			DATA[k] = qshot._entity_hash(DATA.get(k))

	return DATA



def _fetch_version(
		project_id, shotname, step, layer, version_number, sqlalchemy=False, **swallow
	):
	"""
	Given a path to a version folder, returns the matching api.Entity -
	or SqlAlchemy record if ``sqlalchemy`` is True.

	ToDo: Deal with duplicate versions! For now, just return the newest
	"""

	if sqlalchemy:
		from qshot.sql.model import Version
		versions = Version.find(
			Version.project_id==project_id,
			Version.shotname==shotname,
			Version.step==step,
			Version.layer==layer,
			Version.code.like('%' + version_number)
		)
	else:
		versions = qshot_api.find(
			'Version',
			[['project_id', 'is', project_id],
			 ['shotname', 'is', shotname],
			 ['step', 'is', step],
			 ['layer', 'is', layer],
			 ['code', 'endswith', version_number]
		]).execute() # type: qshot_api.VersionList

	if not versions:
		return
	elif len(versions)>1:
		print(
			'WARNING: Multiple identical versions exist (%s). Returning the newest'
			% ', '.join([
				  '%s/%s' % (v.code, v.id) for v in versions
			])
		)
		versions = sorted(versions, key=lambda x: x.newest)
		return versions[-1]
	else:
		return versions[0]



if __name__=='__main__':
	import sys
	data = get_qshot_metadata(sys.argv[1])
	data