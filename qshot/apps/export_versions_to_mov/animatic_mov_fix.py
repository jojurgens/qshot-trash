import os
import submit_version
from qshot import Path
from qshot.sql.model import Shot, Version
import qshot.projectpaths.version_path as vp
import deadline_jobtypes as jobtypes



def submit(version, overwrite=False):#version, moviepath='', manager='deadline', batchname=None, force=False, dry_run=False):
	#versions = [v for v in s.versions if v.step=='animatic']
	#LOG.info('Submit jobs for %s' % version)
	v = version

	sourcepath = vp.extract_path(v, fullres=False) or vp.extract_path(v, fullres=True)
	sourcepath = os.path.normpath(sourcepath)

	outpath = output_path(v)
	#audio, audio_offset = _get_audio(v)

	print('-'*100)
	print('%s (%i-%i) - %s\n%s' % (v.code, v.source_in, v.source_out, v.newest, sourcepath))

	jobname_rvio = '%s: version_mov %s (ffmpeg)' % (v.projectname, v.code)
	jobname_qshot = '%s: version_mov %s (qshot)' % (v.projectname, v.code)

	job_extra, plugin_extra = jobtypes._get_extra_info(version)
	visitor = jobtypes.Visitor(v.project, v, 'version_mov')
	rvio_args = dict(jobname = jobname_rvio,
					 batchname = v.projectname + ' convert_animatic_movs-2 (fmpeg)',
					 source = sourcepath,
					 dest = os.path.normpath(outpath),
					 #start = v.source_in,
					 #end = v.source_out,
					 #version_id = v.id,
					 #audio = audio,
					 #audio_offset = audio_offset,
					 #fps = v.project.fps or constants.FPS_DEFAULT,
					 #jobdata = job_extra,
					 #plugindata = plugin_extra,
					 #dry_run = dry_run,
					 #visitor = visitor)
					 )

	rvio_job, jobdata, plugindata = jobtypes.deadline_and_rvio_can_go_fuck_themself(**rvio_args)
	return rvio_job, jobdata, plugindata

def output_path(v):
	versionnum = v.code.split('-v')[-1]
	if all([x.isdigit() for x in versionnum]) and len(versionnum)==3:
		versionnum = 'v' + versionnum
	else:
		versionnum = 'v666'

	outpath = Path(v.project.path_root,
	               'output/animatic', v.sequence.code, versionnum,
	               '%s-animatic-%s.%%06d.jpg' % (v.sequence.code, versionnum))
	return outpath

##		return
##	else:
##		rvio_job = jobtypes.submit_rvio_job(**rvio_args)
##
##	qshot_job = jobtypes.submit_qshot_job(jobname_qshot,
##										  batchname,
##										  source = sourcepath,
##										  dest = os.path.normpath(outpath),
##										  rvio_job = rvio_job, audio = audio,
##										  version_id = v.id,
##										  fps = v.project.fps or constants.FPS_DEFAULT,
##										  jobdata_override = job_extra,
##										  plugindata_override = plugin_extra,
##										  dry_run = dry_run,
##										  visitor = visitor)
##	return rvio_job, qshot_job


versions = Version.find(Version.projectname=='heltsuper',
						Version.step=='animatic')
versions_by_mov = {}
for v in versions:
	isinstance(v, Version)
	versions_by_mov.setdefault(v.path_base, [])
	versions_by_mov[v.path_base].append(v)

import qshot.projectpaths.resolve_path2 as resolvepath

for pathversions in versions_by_mov.values():
	version = pathversions[0]
	path = output_path(version)
	if not Path(path % 1).exists():
		submit(pathversions[0])
	for v in pathversions:
		if 'h264' in v.path_base and not v.path_movie:
			splat = resolvepath.split_project(path)
			#print(v.code, v.source_in, resolvepath.split_project(path)[1])
			if v.path_root != splat[0][:-1]:
				print(v), v.path_root, splat[0]
			v.comment = v.path_base
			v.path_base = splat[1].replace('.jpg', '.%s')
			v.source_in += 2
			v.source_out += 2
			v._filetypes = 'jpg'
	Version.commit()

##shots = Shot.find(Shot.id.in_([50270, 50280, 50282, 50286, 50311, 50353, 50352]))
##versions = []
##for s in shots:
##    shotversons = [v for v in s.versions if v.step=='animatic']
##    if shotversons:
##        versions.append(shotversons[0])
##for v in versions:

##	submit(v)


##	""""
##
##
####"""
####ffmpeg -i "N:\heltsuper\feature\editorial\qshot_import\animatic01\q013.0_animatic01_v001\q013.0_animatic01_v001_h264.mov"  -vf "scale=1280:720,fps=24,format=yuv422p" -b:v 110M -c:a pcm_s16le  q013.0_animatic01_v001_dnxhd.mov
####
####-vcodec dnxhd -b <bitrate> -an output.mov
####
####"""
##	#""