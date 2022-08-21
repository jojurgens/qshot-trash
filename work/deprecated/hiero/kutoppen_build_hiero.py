from __future__ import print_function
import sys
import qshot
import qshot.programs.hiero.build_reel as hbuild
from qshot.lib.edl.EDL import EditList

import qshot.loggers as _loggers
from qshot.qsix import raw_input
LOG = _loggers.getLogger('qshot.KUTOPP_HIERO')
_loggers.setLevel(_loggers.DEBUG)
if not LOG.handlers:
	_loggers.addSocketHandler(LOG)

import subprocess
subprocess.Popen(r'C:\python27\pythonw.exe "C:\qvisten_pipeline\qshot_testing\qshot-3\external\logview\MAIN.pyw"')


class CutList(object):
	def __init__(self, edl_file='', seqname=''):
		self._edl_file = edl_file
		self.shots = self.get_shots(seqname)
		self.cuts = EditList(edl_file)
		self._match_cuts_to_shots()
		self

	def __repr__(self):
		return ('<%s (%i shots/cuts from "%s") at %s>'
		        % (self.__class__.__name__, len(self.matches), self._edl_file, hex(id(self))))


	def get_shots(self, seq=''):
		import qshot.api as api
		filters = [['project_id', 'is', 999],
	               ['status', 'is_not', 'omt']]
		if seq:
			filters.append(['seqname','is',seq])

		shots = api.find('Shot', filters)
		LOG.debug('Found %i shots' % len(shots))
		versions = shots.fetch_master_versions(step='comp')
		LOG.debug('Found %i versions' % len(versions))
		shots_w_versions = []
		missing = []
		for s in shots:
			if not s.version_latest:
				missing.append(s.code)
				print('Missing version for shot %s' % s.code)
			else:
				shots_w_versions.append(s)
		return shots_w_versions

	def _match_cuts_to_shots(self):# match_by='code'):
		self.orphan_cuts = {}
		self.orphan_shots = {}
		self.duplicates = []
		self.matches = {}

		for s in self.shots:
			s.cuts = []

		shots = dict((s.code, s) for s in self.shots)
		cuts_by_name = {}
		cuts_by_framenum = {}

		for cut in self.cuts:
			name = '_'.join(cut.clip_name.split('_')[:2])
			#cuts_by_names.setdefault(name,[])
			if name in cuts_by_name:
				self.duplicates.append(name)
			#else:
			cut.shotname = name
			cuts_by_name.setdefault(name, [])
			cuts_by_name[name].append(cut)
			cuts_by_framenum[cut.edit_in_fr] = cut

		#if dupes:
		#	raise Exception('Duplicate names in edl: %s' % ', '.join(dupes))

		for framenum in sorted(cuts_by_framenum.keys()): # framenum = cuts_by_framenum.keys()[0]
			cut = cuts_by_framenum[framenum]
			shotname = cut.shotname
			if shotname in shots.keys():
				shot = shots[shotname]
				#LOG('Shot exists: %s' % name)
				#cut.CODE = name
				LOG.debug("Match shot '%s' to cut '%s'" % (shotname, str(cut).replace('  ',' ')))
				cut.shot = shots[shotname]
				shots[shotname].cuts.append(cut) # not needed
				self.matches[framenum] = {'cut': cut, 'shot': shots[shotname]}
			else:
				LOG.debug("Orphan cut: '%s'" % str(cut).replace('  ',' '))
				self.orphan_cuts[shotname] = cut
				cut.shot = None

		for shotname in sorted(shots.keys()):
			if not shots[shotname].cuts:
				LOG.debug('Orphan shot: %s' % shotname)
##			if not hasattr(s, 'CUT') and s.status != 'omt':
##				LOG('Orphan shot: %s' % name)
##				if not self.dry_run:
##					s.status = 'hld'
##				shots_deleted.append(s)
##				shots_all.append(s) # blehhrgg
##				#LOG('Remove shot '+s.code)
##				#msg = ('<font color=red>  Remove <b>%s</b><br>' % (s.code))
##				#self.messages[s.code] = msg
##				self.orphan_shots[s.code] =  s
		LOG.info('Found %i orphan cuts' % len(self.orphan_cuts))
		LOG.info('Found %i orphan shots' % len(self.orphan_shots))
		LOG.info('Found %i matches' % len(self.matches))

# "G:\solan3\offline\MIF_feature\fromPremiere\EDL\2018-05-15_MIF_mainEdit_v086_comp_trk1.edl"
if __name__=='__main__':
	LOG.critical('CLEAR_LOG')
	if len(sys.argv)==1:
		LOG.critical('No edl specified')
		raw_input('No edl specified')
	else:
		edl = sys.argv[1]
		LOG.notice('Loading edl %s' % edl)
		cutlist = CutList(edl, 'q001.0')
		cutlist

		import qshot.programs.hiero.build_reel as hbuild
