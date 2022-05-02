import sys
from qshot import api, Path
import qshot.projectpaths.fix_paths as fp
import qshot.projectpaths.version_path as vp
import qshot.apps.export_versions_to_mov.deadline_jobtypes as jobtypes

try:
	from Deadline.DeadlinesConnect import DeadlineCon
except ImportError:
	sys.path.append(r'\\qfile02\repository\api\python')
	from Deadline.DeadlineConnect import DeadlineCon

def undo_aaneruds_stupid_crap(projectname, step, source, dest, dry_run=False):
	name = Path(source).stem
	jobname = '%s: version_mov %s (%%s)'  % (projectname, name)
	batchname = projectname + ' convert %s (rvio)' % step

	source, dest = Path(source), Path(dest)
	jobdata = jobtypes._JOB_DEFAULTS.copy()

	jobdata.update({
		'Name':             jobname % 'rvio',
		'OutputDirectory0': dest.parent.str,
		'OutputFilename0':  dest.name,
		'OutputDirectory1': source.parent.str,
		'BatchName':        batchname,
		'Priority':         99,
		'Plugin': 'CommandLine'
	})

	deststr = dest.replace('FRAMENUMBER',  '%05d')
	plugindata = {
		'Executable': r"C:\qvisten_pipeline\programfiles\rv\bin\rvio_hw.exe",
		'Arguments': (' "{source}"  -v -err-to-out -o "{deststr}"'
	                  ).format(**locals())

	}
	print('{Executable} {Arguments}'.format(**plugindata))

	con = DeadlineCon('deadline.qvisten.no', 8082)

	rvio_job = con.Jobs.SubmitJob(jobdata, plugindata)
	if isinstance(rvio_job, basestring):
		raise RuntimeError(rvio_job)
	dest.parent.mkdir()

	audio_jobdata = jobdata.copy()
	jobdata['Name'] = jobname % 'wav rvio'

	audio_plugindata = plugindata.copy()
	audio_path = dest.split('FRAMENUMBER')[0] + '.wav'
	audio_plugindata = {
		'Executable': r"C:\qvisten_pipeline\programfiles\rv\bin\rvio_hw.exe",
		'Arguments': (' "{source}" -v -err-to-out -o "{audio_path}"'
	                  ).format(**locals())}
	audio_job = con.Jobs.SubmitJob(audio_jobdata, audio_plugindata)


	qshot_job = jobdata.copy()
	qshot_job.update({
		'Name': jobname % 'qshot',
		'Plugin': 'Python',
		'JobDependency0': rvio_job['_id'],
		'JobDependency1': audio_job['_id']
		})

	qshot_plugindata = {
		'ScriptFile': r'S:\pipeline\qscripts\qshot\qshot-3.7.0\qshot\apps\export_versions_to_mov\scripts\mayamov_export__update_qshot.py',
		'Arguments': qshot_args,
		'Version': 2.7,
		'custom.NisseDildo': 666,
	}

	"S:\pipeline\qscripts\qshot\qshot-3.7.0\qshot\apps\export_versions_to_mov\scripts\mayamov_export__update_qshot.py"

	print('Submit Rvio job %s'
		  '\n\tsource: %s'
		  '\n\t  dest: %s'
		  % (rvio_job['_id'], source, dest))


if __name__=='__main__':
	# 191243 191244 191245 191246 191247 191248 191249 191267 191268
	ids = map(int, sys.argv[1:])
	versions = api.find('Version', id=ids)

	for v in versions:
		sourcepath = fp.join_projectdir(v['project']['path_root'],
			                            v['path_movie'])
		sourcepath = sourcepath.replace('dnxhd', 'maya')
		outpath = vp._ugly_mayamov_hack__output_path(v)

		if not outpath.parent.exists():
			if '%s' in sourcepath:
				sourcepath = sourcepath % 'mov'
			if Path(sourcepath).exists():
				undo_aaneruds_stupid_crap(v.projectname, v.step, sourcepath, outpath)

	print('SUBMITTING %i COCKSUCKERS' % len(SUBMIT))

	for v, sourcepath, outpath in sorted(SUBMIT):
		undo_aaneruds_stupid_crap(v.projectname, v.step, sourcepath, outpath)

	print('%i happy out of %i fuckers' % (len(HAPPY_FUCKMONKEY), len(versions)))
	v.commit()