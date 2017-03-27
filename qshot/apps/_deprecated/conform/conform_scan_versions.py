import os,sys,imp

# ------------------------------------------------------------------------------
# set sys.path
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------


from qshot.shotlist import *
from qshot.sql.session import SESSION
from qshot.sql.model import Shot, Version
import qshot.projectpaths as projectpaths
import qshot.projectpaths._deprecated

S = Shot

def find_versions_on_disk(shot, step='comp'):
	'''Scans shot folders for new image sequeneces'''

	prp = qshot.projectpaths._deprecated.GetImageSequence(projectname='pelle2')

	args = dict(
        seqname  = shot.seqname,
        shotname = shot.code,
        step     = step,
        cut_in   = shot.cut_in,
        cut_out  = shot.cut_out,
        edit_in  = shot.edit_in,
        edit_out = shot.edit_out,
        middle_frame = False,
        local    = False,
        get_info=True
	)
	imseq = prp.get_image_sequence(**args)
	return imseq

def main(seqnames):

	VERSIONS = {}

	for seqname in seqnames:
		shots = Shot.find(S.projectname=='pelle2', S.seqname==seqname)

		# delete existing versions
		kill = {}
		killcount = 0
		for s in shots:
			for v in s.versions:
				kill.setdefault(v.code, {})
				kill[v.code][v.id] = v.extract()
				killcount += 1
				SESSION.delete(v)

		if killcount:
			print '\nDELETE %i EXISTING ENTRIES' % killcount
			SESSION.commit()


		print '-'*80
		for s in shots:
			versions = find_versions_on_disk(s, 'comp')

			if any(['/VERSION/' in v for v in versions]):
				raise NotImplementedError('/VERSION/ is no longer supported')

			for version in versions:
				args = version.__dict__.copy()
				version_db = Version(path=args.pop('path_base'), **args)
				version_Version = version_db.__dict__
				version_db.shots = [s]
				SESSION.add(version_db)

				print 'ADD %s > %s' % (s.code, version.code)
				VERSIONS[version.code] = version, version_db
			else:
				print s.code + ': no versions'

		print 'COMMIT', seqname
		SESSION.commit()

	return VERSIONS

if __name__=='__main__':
	#seqnames = get_seqnames('pelle2')
	sysargv = sys.argv

	if len(sysargv)==1:
		seqnames = get_seqnames('pelle2')
	else:
		seqnames = sysargv[1].split(',')

	main(['q034.0'])
	123