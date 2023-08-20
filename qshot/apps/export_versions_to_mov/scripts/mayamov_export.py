from __future__ import print_function
import sys
from qshot import api, Path
import qshot.lib.qtemplates as qtp
import qshot.filesys.version_path as vp
import qshot.apps.export_versions_to_mov.deadline_jobtypes as jobtypes
from qshot.qsix import basestring

try:
	from Deadline.DeadlinesConnect import DeadlineCon
except ImportError:
	sys.path.append(r'\\qfile02\repository\api\python')
	from Deadline.DeadlineConnect import DeadlineCon


def undo_aaneruds_stupid_crap(version_id, projectname, seqname, step, source, dest, dry_run=False, version_code=''):
	name = Path(source).stem
	jobname = '%s: version_mov %s (%%s)'  % (projectname, name)

	batchname = projectname + ' convert %s %s %s (rvio)' % (projectname, step, version_code or version_id)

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


def ugly_mayamov_hack__output_path(shot, version):
	v = version
	versionstr = v['code'].split('_v')[-1]
	if all([x.isdigit() for x in versionstr]) and len(versionstr)==3:
		versionstr = 'v'+versionstr
	else:
		return

	from qshot.filesys import PROJECTPATHS_NEEDFIX
	tpl = ('{projectdir}/output/{step}/{seqname}/shots/{shotname}/{versionstr}'
	       '/preview/{shotname}_{step}_{versionstr}.%05d.jpg')
	filepath = tpl.format(projectdir = v['project']['path_root'],
						  versionstr = versionstr,
						  step = version['step'],
						  seqname=shot['seqname'],
						  shotname = shot['code'])
	return Path(filepath)


def run(ids):
	versions = api.find('Version', id=ids)
	versions.fetch_shots()

	for i, v in enumerate(versions): # q065.7_s022.0_anim_v001 DUPLICATE (kardemommeby/182718)
		if i % 100 == 0:
			print('%i of %i - %s' % (i+1, len(versions), v['code']))

		if v._metadata and 'converted_mov' in v._metadata: # version._metadata
			continue
		if 'output' in v['path_proxy']:
			print('SKIP %s' % v['code'])
			continue

		#if v.path_movie:
		path_movie, is_mov = fuckUglyHack(v)
		if not path_movie.exists():
			continue
		if not is_mov:
			print('no movie ', path_movie)
			continue

		sourcepath = qtp.join_rootdir(v['project']['path_root'], path_movie)
		if sourcepath.replace('dnxhd', 'maya').exists():
			sourcepath = sourcepath.replace('dnxhd', 'maya')
		outpath = ugly_mayamov_hack__output_path(v.shot, v)

		if not outpath: #'photojpg' not in v.code and 'DUPLICATE' not in v.code
			outpath = ugly_mayamov_hack__output_path(v.shot, v)
			continue

		if not sourcepath.exists():
			continue

		if outpath.parent.exists():
			files = outpath.parent.listdir('*.jpg')
			if files:
				#dates = []
				#for f in files:
				#	d = f.modified().datetime
				#	dates.append((d.year, d.month, d.day))
				#dates = sorted(set(dates))
				#if dates in [
				#	[(2021, 11, 3)],
				#	[(2021, 11, 3), (2022, 5, 1)],
				#	[(2022, 5, 1)]]:
				#	print('Removing old conversion: %s' % files[0])
				if 1:
					for f in files:
						f.remove()
				#else:
				#	#print('Skip '+outpath)
				#	continue
		print(outpath)
		undo_aaneruds_stupid_crap(v.id, v.projectname, v.seqname, v.step, sourcepath, outpath, version_code=v.code)

if __name__=='__main__':
	# latest booger is mov, momme anim:
	# [u'q021.0_s001.0', u'q026.0_s002.0', u'q026.0_s003.0', u'q026.0_s004.0', u'q026.0_s004.3', u'q026.0_s004.7', u'q026.0_s005.0', u'q026.0_s006.0', u'q026.0_s007.0', u'q026.0_s008.0', u'q026.0_s009.0', u'q026.0_s010.0', u'q026.0_s011.0', u'q026.0_s012.0', u'q026.0_s013.0', u'q026.0_s014.0', u'q026.0_s014.5', u'q026.0_s015.0', u'q026.0_s017.0', u'q026.0_s018.0', u'q026.0_s019.0', u'q026.0_s020.0', u'q026.0_s020.5', u'q026.0_s021.0', u'q026.0_s022.0', u'q026.0_s023.0', u'q026.0_s024.0', u'q026.0_s026.0', u'q026.0_s028.0', u'q026.0_s029.0', u'q026.0_s030.0', u'q026.0_s031.0', u'q026.0_s032.0', u'q026.0_s033.0', u'q026.0_s034.0', u'q026.0_s035.0', u'q031.0_s000.5', u'q033.0_s001.0', u'q089.0_s001.5', u'q089.0_s004.7']

	#from qshot.api import execute_query
	#querystr = "SELECT id from Version WHERE projectname='%s' and Step ='%s'" % (PROJECTNAME, STEP)
	#ids = [x['id'] for x in execute_query(querystr)]

	# kmb block
	#run([191987, 183543, 181887, 146112, 146111, 146110, 146109, 146108, 146107, 166978, 156069, 166977, 156070, 180638, 174038, 178825, 178749, 182218, 182219])

	# kmb anim
	#run([193372, 173896, 173913, 146154, 162432, 156606, 181862, 181861, 180350, 181243, 167322, 174006, 174007, 174009, 174148, 174156, 174236, 174237, 174243, 174251, 174253, 174252, 174254, 174255, 178710, 174010, 172857, 174008, 174012, 174030, 174149, 174150, 174157, 174158, 174179, 174178, 174195, 174194, 174199, 174197, 174198, 174200, 174201, 174203, 174204, 174210, 174211, 174212, 174213, 174217, 174218, 174219, 174226, 174230])

	# hes
	#run([188017, 188141, 188142, 188238, 193810, 193716, 193717, 194216, 193436, 193461, 193437, 193462, 203878, 203915, 203809, 202796, 203496, 203510, 202786, 202877, 202919, 203035, 203026, 203034, 203208, 202473, 203189, 202647, 191317, 202158, 190657, 190662, 190663, 190700, 190699, 190701, 190702, 190704, 192275, 190587, 190835, 187824, 187825, 187832, 187833, 187993, 187994, 188788, 187830, 187831, 187834, 187992, 188183, 188789, 184693, 184694, 184695, 184696, 184697, 184855, 186971, 186945, 188234, 187645, 187644, 187483])

	# kmb all
	run([193953, 191987])