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

def undo_aaneruds_stupid_crap(version_id, projectname, seqname, step, source, dest, dry_run=False):
	name = Path(source).stem
	jobname = '%s: version_mov %s (%%s)'  % (projectname, name)

	batchname = projectname + ' convert %s %s (rvio)' % (seqname, step)
	batchname = projectname + ' convert rvio ---bl-o-c-k @#(@)@!_'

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
	audio_jobdata['Name'] = jobname % 'wav'

	audio_plugindata = plugindata.copy()
	audio_path = dest.split('FRAMENUMBER')[0].split('.%0')[0] + '.wav'
	audio_plugindata = {
		'Executable': r"C:\qvisten_pipeline\programfiles\rv\bin\rvio_hw.exe",
		'Arguments': (' "{source}" -v -err-to-out -o "{audio_path}"'
	                  ).format(**locals())}
	audio_job = con.Jobs.SubmitJob(audio_jobdata, audio_plugindata)


	qshot_jobdata = jobdata.copy()
	qshot_jobdata.update({
		'Name': jobname % 'qshot',
		'Plugin': 'Python',
		'JobDependency0': rvio_job['_id'],
		'JobDependency1': audio_job['_id']
		})

	qshot_plugindata = {
		'ScriptFile': r'S:\pipeline\qscripts\qshot\qshot-3.7.0\qshot\apps\export_versions_to_mov\scripts\mayamov_export__update_qshot.py',
		'Arguments': '-version %i -source %s -dest %s -audio %s' % (version_id, source, deststr, audio_path),
		'Version': 2.7
	}
	qshot_job = con.Jobs.SubmitJob(qshot_jobdata, qshot_plugindata)

	print('Submit Rvio job %s'
		  '\n\tsource: %s'
		  '\n\t  dest: %s'
		  % (rvio_job['_id'], source, dest))


def fuckUglyHack(version):
	mov = Path(version['path_movie_resolved'])
	if not mov:
		if version['path_proxy'].endswith('.mov'):
			return version['path_proxy'], True
		else:
			return version['path_proxy'], False
	if version['path_proxy']:
		if mov == version['path_proxy']:
			CONVERT = mov # path_proxy is already set to mov
		else:
			# If both imseq and movie on version, check date on both and play newest.
			# This is just a temp fix while we're switching from img seq to mov based playback
			img = Path(version['path_proxy'])
			try:
				if sorted(version['_filetypes'].split(',')) == [u'exr', u'mov']:
					# Seems path_proxy is set to the exr path if no proxy actually
					# exists, so need to get dates on those when comparing to movie date
					imgfiles = img.parent.listdir(['*.exr'])
				else:
					imgfiles = img.parent.listdir(['*.jpg', '*png'])
			except:
				imgfiles = []

			if imgfiles:
				if mov: # check if imgfiles are newer than mov
					newest = max([img.modified().datetime for img in imgfiles])
					if newest < mov.modified().datetime:
						CONVERT =  mov # mov is newer
					else:
						CONVERT = version['path_proxy'] # mov is older
				else:
					CONVERT = version['path_proxy']
			else:
				CONVERT = version['path_proxy'] # no imgfiles
			#else:
			#	CONVERT = version['path_proxy']
	else:
		CONVERT = mov
	if '.mov' not in CONVERT:
		print('not mov', CONVERT)
		return CONVERT, False
	return CONVERT, CONVERT.endswith('.mov')

def run(ids):
	versions = api.find('Version', id=ids)
	versions.fetch_shots()

	for i, v in enumerate(versions): # q065.7_s022.0_anim_v001 DUPLICATE (kardemommeby/182718)
		if i % 100 == 0:
			print('%i of %i - %s' % (i+1, len(versions), v['code']))

		if v._metadata and 'converted_mov' in v._metadata:
			continue
		if 'output' in v['path_proxy']:
			continue

		#if v.path_movie:
		path_movie, is_mov = fuckUglyHack(v)
		if not path_movie.exists():
			continue
		if not is_mov:
			print('no movie ', path_movie)
			continue

		sourcepath = fp.join_projectdir(v['project']['path_root'], path_movie)
		if sourcepath.replace('dnxhd', 'maya').exists():
			sourcepath = sourcepath.replace('dnxhd', 'maya')
		outpath = vp._ugly_mayamov_hack__output_path(v.shot, v)
		if not outpath: #'photojpg' not in v.code and 'DUPLICATE' not in v.code
			outpath = vp._ugly_mayamov_hack__output_path(v.shot, v)
			continue
		if not sourcepath.exists():
			continue

		if outpath.parent.exists():
			files = outpath.parent.listdir('*.jpg')
			if files:
				dates = []
				for f in files:
					d = f.modified().datetime
					dates.append((d.year, d.month, d.day))
				dates = sorted(set(dates))
				if dates in [
					[(2021, 11, 3)],
					[(2021, 11, 3), (2022, 5, 1)],
					[(2022, 5, 1)]]:
					print('Removing old conversion: %s' % files[0])
					for f in files:
						f.remove()
				else:
					#print('Skip '+outpath)
					continue
		print(outpath)
		undo_aaneruds_stupid_crap(v.id, v.projectname, v.seqname, v.step, sourcepath, outpath)

if __name__=='__main__':
	from qshot.api import execute_query
	querystr = "SELECT id from Version WHERE projectname='kardemommeby' and Step ='previz'"
	ids = [x['id'] for x in execute_query(querystr)]
	run(ids)