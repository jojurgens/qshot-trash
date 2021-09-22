import sys
from qshot import api, Path
import qshot.projectpaths.fix_paths as fp
import qshot.projectpaths.version_path as vp
import deadline_jobtypes as jobtypes

try:
	from Deadline.DeadlinesConnect import DeadlineCon
except ImportError:
	sys.path.append(r'\\qfile02\repository\api\python')
	from Deadline.DeadlineConnect import DeadlineCon


def submit_job(v, source, dest):
	jobname = '%s: version_mov %s (%%s)'  % (v.projectname, v.code)
	#jobname_qshot = '%s: version_mov %s (qshot)' % (v.projectname, v.code)
	batchname = v.projectname + ' convert animatic (rvio)'
	job_extra, plugin_extra = jobtypes._get_extra_info(v)

	source, dest = Path(source), Path(dest)
	jobdata = jobtypes._JOB_DEFAULTS.copy()

	jobdata.update({
		'Name':             jobname % 'rvio',
		'OutputDirectory0': dest.parent.str,
		'OutputFilename0':  dest.name,
		'OutputDirectory1': source.parent.str,
		#'OutputFilename1':  source.name,
		'BatchName':        batchname,
		'Priority':         99,
		'Plugin': 'CommandLine'
	})
	jobdata.update(job_extra)

##	#deststr = dest.replace('FRAMENUMBER',  ('%05d' % v['source_in']))
##	deststr = dest.replace('FRAMENUMBER',  '%05d')
##	deststr = dest.replace('FRAMENUMBER',  '#####')
	deststr = dest.replace('FRAMENUMBER',  ('%i-%i@@@@@' % (v['source_in'], v['source_out'])))
	plugindata = {
		'Executable': r"C:\qvisten_pipeline\programfiles\rv\bin\rvio_hw.exe",
		'Arguments': (' [ "{source}" -in {start} -out {end} ] -v -err-to-out'
					  ' -o "{dest}"').format(source=source, start=v['source_in'], end=v['source_out'],
											 dest=dest.replace('FRAMENUMBER',  '#####')),

	}
	print('{Executable} {Arguments}'.format(**plugindata))
	plugindata.update(plugin_extra)

	con = DeadlineCon('deadline.qvisten.no', 8082)

	rvio_job = con.Jobs.SubmitJob(jobdata, plugindata)
	if isinstance(rvio_job, basestring):
		raise RuntimeError(rvio_job)
	dest.parent.mkdir()

	print('Submit Rvio job %s'
		  '\n\tsource: %s'
		  '\n\t  dest: %s'
		  % (rvio_job['_id'], source, dest))


def submit_job2(projectname, source, dest):
	name = Path(source).stem
	jobname = '%s: version_mov %s (%%s)'  % (projectname, name)
	#jobname_qshot = '%s: version_mov %s (qshot)' % (v.projectname, v.code)
	batchname = projectname + ' convert animatic (rvio)'
	#job_extra, plugin_extra = jobtypes._get_extra_info(v)

	source, dest = Path(source), Path(dest)
	jobdata = jobtypes._JOB_DEFAULTS.copy()

	jobdata.update({
		'Name':             jobname % 'rvio',
		'OutputDirectory0': dest.parent.str,
		'OutputFilename0':  dest.name,
		'OutputDirectory1': source.parent.str,
		#'OutputFilename1':  source.name,
		'BatchName':        batchname,
		'Priority':         99,
		'Plugin': 'CommandLine'
	})
	#jobdata.update(job_extra)

##	#deststr = dest.replace('FRAMENUMBER',  ('%05d' % v['source_in']))
##	deststr = dest.replace('FRAMENUMBER',  '%05d')
##	deststr = dest.replace('FRAMENUMBER',  '#####')
	#deststr = dest.replace('FRAMENUMBER',  ('%i-%i@@@@@' % (v['source_in'], v['source_out'])))
	deststr = dest.replace('FRAMENUMBER',  '%05d')
	plugindata = {
		'Executable': r"C:\qvisten_pipeline\programfiles\rv\bin\rvio_hw.exe",
		'Arguments': (' "{source}"  -v -err-to-out -o "{deststr}"'
	                  ).format(**locals())

	}
	print('{Executable} {Arguments}'.format(**plugindata))
	#plugindata.update(plugin_extra)

	con = DeadlineCon('deadline.qvisten.no', 8082)

	rvio_job = con.Jobs.SubmitJob(jobdata, plugindata)
	if isinstance(rvio_job, basestring):
		raise RuntimeError(rvio_job)
	dest.parent.mkdir()

	print('Submit Rvio job %s'
		  '\n\tsource: %s'
		  '\n\t  dest: %s'
		  % (rvio_job['_id'], source, dest))

if __name__=='__main__':
	shots = api.find('Shot',
		             projectname='kardemommeby',
		             #seqname='q024.0',
		             map_entity=True)
	shots.fetch_master_versions(step='animatic',
		                        columns='this_is_so_lame_but_need_it_for_backwards_compatibility')



	SUBMIT = {}
	for s in shots:
		v = s.version_latest
		if not v:
			continue
		if v.step != 'animatic':
			continue
		if v.seqname in SUBMIT:
			continue

		sourcepath = fp.join_projectdir(v['project']['path_root'],
			                            v['path_base'])
		if '%s' in sourcepath:
			sourcepath = sourcepath % 'mov'
		outpath, version_number = vp._ugly_animatic_hack__output_path(s, v)
		if sourcepath not in SUBMIT:
			print(outpath)
		#submit_job(v, sourcepath, outpath)
		SUBMIT[sourcepath] = outpath

	for source in sorted(SUBMIT):
		dest = SUBMIT[source]
		submit_job2('kardemommeby', source, dest)