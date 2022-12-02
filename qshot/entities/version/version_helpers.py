from __future__ import division
import os
import re
import datetime as dt
import qshot.config.naming as qname
import qshot.lib.helpers as h
from qshot.lib.timedate import epoch_to_datetime
from qshot import Path

from qshot import loggers
LOG = loggers.getLogger(__name__)

JPG_ALWAYS_PROXY = True



def extract_version_number(name, raise_if_not_single_number=True):
	splat = [x for x in re.split(r'[\W_]+', name) if x]
	version_numbers = []
	for token in splat:
		if token[0]=='v' and [x.isdigit() for x in token[1:]]:
			version_numbers.append(int(token[1:]))

	if not version_numbers:
		if raise_if_not_single_number:
			raise Exception('No version numbers found')
		else:
			return []

	version_numbers = list(set(version_numbers))
	if len(version_numbers) > 1:
		if raise_if_not_single_number:
			raise Exception('More than one version number found')
		else:
			return version_numbers
	return version_numbers[0]

def is_versionname(name, steps=None):

	def is_version_number(chunk):
		if not chunk:
			return False
		if len(chunk)==1:
			return chunk.isdigit()
		return chunk[0]=='v' and [x.isdigit() for x in chunk[1:]]

	# todo: move steps ONE place
	steps = steps or ['block','anim','light','render','comp',
	                  'clean', 'fx', 'cleanup', 'vfx', ]

	splat = name.replace('-','_').split('_')

	if not len(splat)>2:
		return False

	if not qname.is_shotname('{0}_{1}'.format(*splat)): # no no, assumes too much
		return False

	if not splat[2].split('-')[0] in steps: # cleanup pelle solan version names xxx-v001 or xxx_v001
		# maybe ok if v001 in name after shotname?
		if is_version_number(splat[2].split('-')[0]):
			# QVISTEN SOLAN HACK
			return True
		return False

	if len(splat)>3:
		if not is_version_number(splat[3]):
			# QVISTEN HACK
			if not any([splat[3].startswith(x) for x in ('2011','2012','2013')]):
				return False
	else:
		splot = splat[2].split('-')[-1]
		if not is_version_number(splot[0]):
			return False

	return True

if __name__=='__main__':
	assert is_versionname('q002.0_s001.0_comp_v001.0001.jpeg')
	assert is_versionname('q002.0_s001.0_v001.0001.jpeg')
	assert not is_versionname('q002.0_s001.0_jalla.0001.jpeg')
	assert not is_versionname('q002.0_s001.0_animation_t001_X1.0001.jpeg')
	assert not is_versionname('q002.0_s001.0_main_v001')  # this fails, but supposedly it's correct
	assert is_versionname('q002.0_s001.0_render_v001')

def get_latest_version(step, versions, master_only=False):
	# Only used by get_playlist_from_tasks, maintenance.shot_set_thumbnail_from_version
	versions_all = versions[:]# debug
	if not versions:
		return None
	if versions[0]['projectname'] in ('solan', 'pelle2'):
		if step in ('render', 'light', 'comp'):
			versions = [v for v in versions if is_versionname(v['code'])]

	if step:
		versions_w_step  = [v for v in versions if v['step']==step]
		if master_only:
			versions_w_step = [v for v in versions if v['step']==step and v['master']]
		if not versions_w_step and step in ('layout','block'):
			# rulletrappen hack 2014-01-07
			versions_w_step = [v for v in versions if v['step']=='anim']

	versions_w_step = sorted(versions_w_step, key=lambda v: v['newest'])

	if versions_w_step:
		#prinxt versions[-1]['code']
		return versions_w_step[-1]


def latest_version(versions):#, completion=75, strict_naming=True, auto_skip_test=True):
	'''Figure out latest proper version from a list of
	:class:`qshot.entities.version.model.Version`` objects.'''
	LOG.debug('')
##	# ensure that all versions belomg to same entity
##	# todo: fix this when versions only have one parent - IF they do
##	shots = []
##	for v in versions:
##		if 'shots' not in v.__dict__:
##			prinxt 'SQL lazy query: %s.shots' % v
##		shots.extend(v.shots)
##
##	if not len(set(shots))==1:
##		raise ValueError('List of versions can only belong to a single shot')

	# todo: sql CURRENT setting
	# todoL warning if CURRENT is not latest
	if not versions:
		return None
	if versions[0]['projectname'] in ('solan', 'pelle2'):
		versions_proper = [v for v in versions if is_versionname(v['code'])]
	else:
		versions_proper = versions
	#for v in versions
	versions_sorted = sorted(versions_proper, key=lambda v: v['newest'])
	return versions_sorted and versions_sorted[-1] or None







def get_path_template(projectname, seqname, shotname, step, version='VERSION',
                      projectpaths=None, projectdir=''):
	"""Get the image sequence for a specific pipeline step;
	eg *preview/seq/shot/block, preview/seq/shot/anim/."""
	LOG.debug('get_path_template(**%s)' % str(locals()))
	import qshot.projectpaths as prp
	projectpaths = projectpaths or prp.ProjectPaths(projectname,
	                                                projectdir=projectdir)

	if 'image_sequence_' + step in projectpaths.paths: # ie 'image_sequence_animatic'
		msg = ("projectpaths._ppget('image_sequence_{step}', '{seqname}',"
		       " '{shotname}', step='{step}', version='{version}')").format(**locals())
		LOG.nag(msg)
		pth = projectpaths._ppget(('image_sequence_' + step),
				               seqname=seqname, shotname=shotname, step=step,
				               version=version)
		LOG.nag("path: %s" % pth)
	else:
		LOG.nag('Get generic projectpath')
		msg = ("projectpaths._ppget('image_sequence', '{seqname}',"
		       " '{shotname}', step='{step}', version='{version}')").format(**locals())
		LOG.nag(msg)
		pth = Path(projectpaths._ppget('image_sequence',
		                            seqname=seqname, shotname=shotname, step=step,
		                            version=version))
		LOG.nag("path ('image_sequence') = '%s'" % pth)
		pth = pth.format(step=step)
	return pth





if __name__=='__main__':
	Path.path = Path.str
	files = [Path('a/x.%02d.exr' % i).write('') for i in range(20)]
	from qshot.lib.qpath.file_sequence import extract_sequences
	imseqs = extract_sequences(files)
	v = FileSystemVersion(None, None, imseqs)

	assert len(v._fullres[0].files) == 20
	assert len(v._proxy) == 0
	assert len(v.imseqs) == 1
	assert v.files == v._fullres[0].files
	assert v.parent == 'a'

	assert (v.code, v.name) == ('x','x')
	assert (v.start, v.end, v.length) == (0,19,20)
	assert v.filetypes == ['exr']
	assert v.metadata == {}
	assert v.missing_frameranges == ''
	assert v.missing_frames == []
	assert v.overshoot is None