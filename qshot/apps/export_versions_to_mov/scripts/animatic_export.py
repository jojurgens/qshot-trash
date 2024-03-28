from __future__ import print_function

import sys
from qshot import api, Path
import qshot.config.environment as qenv
import qshot.lib.qtemplates as qtp
import qshot.filesys.version_path as vp
import deadline_jobtypes as jobtypes
from qshot.qsix import basestring

try:
	from Deadline.DeadlinesConnect import DeadlineCon
except ImportError:
	sys.path.append(r'\\qfile02\repository\api\python')
	from Deadline.DeadlineConnect import DeadlineCon



def ugly_animatic_hack__output_path(shot, version):
	v = version
	versionnum = v['code'].split('-v')[-1]
	if all([x.isdigit() for x in versionnum]) and len(versionnum)==3:
		versionnum = int(versionnum)+1
	else:
		versionnum = 666

	version_code = v['code'].split('-v')[0]
	fuckme = '_'.join(version_code.split('-')[1:])
	seqname = shot['seqname']
	from qshot.filesys import PROJECTPATHS_NEEDFIX
	outpath = Path(v['project']['path_root'],
                   'output/animatic', seqname, 'image_sequence',
	               ('{fuckme}-v{versionnum:03d}/'
	                '{seqname}-{fuckme}-v{versionnum:03d}.%05d.jpg').format(**locals()))
	# N:\kardemommeby\FeaTurE\OutPuT\anim    \q089.0\shots\q089.0_s001.5\v002\preview\q089.0_s001.5_anim_v002.02001.jpg
	# N:\kardemommeby\FeaTurE\OutPuT\animatic\q065.0\shots\q065.0_s000.5\v003\preview\q065.0_s000.5-animatic03-v003.%%05d.jpg
	return outpath

def _ugly_animatic_hack__output_shot_path(shot, version):
	v = version
	versionnum = v['code'].split('-v')[-1]
	if all([x.isdigit() for x in versionnum]) and len(versionnum)==3:
		versionnum = int(versionnum)+1
	else:
		versionnum = 666

	version_code = v['code'].split('-v')[0]
	fuckme = '_'.join(version_code.split('-')[1:])
	seqname = shot['seqname']
	shotname = shot['code']
	from qshot.filesys import PROJECTPATHS_NEEDFIX
	outpath = Path(v['project']['path_root'],
                   'output/animatic', seqname, 'shots',
	               ('{shotname}/{fuckme}-v{versionnum:03d}/preview/'
	                '{shotname}-{fuckme}-v{versionnum:03d}.%05d.jpg').format(**locals()))
	# N:\kardemommeby\FeaTurE\OutPuT\anim    \q089.0\shots\q089.0_s001.5\v002\preview\q089.0_s001.5_anim_v002.02001.jpg
	# N:\kardemommeby\FeaTurE\OutPuT\animatic\q065.0\shots\q065.0_s000.5\v003\preview\q065.0_s000.5-animatic03-v003.%%05d.jpg
	return outpath



def submit_animatic_job(projectname, step, source, dest):
	name = Path(source).stem
	jobname = '%s: version_mov %s (%%s)'  % (projectname, name)
	batchname = projectname + ' convert %s (rvio)' % step

	source, dest = Path(source), Path(dest)
	if Path(dest).parent.exists():
		return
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
		'Executable': qenv.get_rv('rvio'),
		'Arguments': (' "{source}"  -v -err-to-out -o "{deststr}"'
	                  ).format(**locals())

	}
	print('{Executable} {Arguments}'.format(**plugindata))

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
	PROJECTNAME = sys.argv[1]
	STEP = sys.argv[2]

	shots = api.find('Shot',
		             projectname=PROJECTNAME,
		             map_entity=True)
	shots.fetch_master_versions(step=STEP,
		                        columns='this_is_so_lame_but_need_it_for_backwards_compatibility')

	SUBMIT = {}
	for s in shots:
		v = s.version_latest
		if not v:
			continue
		if v.step != STEP:
			continue
		if v.seqname in SUBMIT:
			continue

		sourcepath = qtp.join_rootdir(v['project']['path_root'], v['path_base'])
		if '%s' in sourcepath:
			sourcepath = sourcepath % 'mov'
		outpath = ugly_animatic_hack__output_path(s, v)
		if sourcepath not in SUBMIT:
			print(outpath)
		##submit_job(v, sourcepath, outpath)
		SUBMIT[sourcepath] = outpath

	for source in sorted(SUBMIT):
		dest = SUBMIT[source]
		submit_animatic_job(PROJECTNAME, STEP, source, dest)