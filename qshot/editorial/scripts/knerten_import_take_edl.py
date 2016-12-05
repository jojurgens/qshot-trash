


import time
import qshot
from qshot import Path
import qshot.lib.edl.EDL as edl
import qshot.editorial.import_edit_08 as imped
import qshot.editorial.tools as tools


EDL = r"N:\knerten4\footage\takes\7E\7E_VT1.edl"

class KnertenCuts(edl.EditList):
	pass

class ImportKnertenShots(imped.ImportEdlApp):
	"""Override the default ``ImportEdlApp`` class in order to add
	shot matching and show shot names in html table"""

	def __init__(self, *args, **kwargs):
		self._classes = {'EditList': KnertenCuts}
		self.matches = None
		super(ImportKnertenShots, self).__init__(*args, **kwargs)

	def get_editpaths(self):
		return self._args['path_overrides']

	def match_shots_to_cuts(self):
		from qshot.api import find
		self.shots = find('Shot', projectname='knerten4',
		                  columns=['id','code', 'edit_in','edit_out',
		                           'Shot.cut_in','Shot.cut_out'])

		tools.find_duplicates(self.shots)

		# not really any point for such short edls
		tools.find_duplicates(self.cuts)

		shots_by_startframe = dict((x.edit_in,x) for x in self.shots)
		cuts_by_startframe = dict((x.edit_in.frame,x) for x in self.cuts)

		matches, orphan_shots, orphan_cuts = {},[],[]
		for edit_in, s in shots_by_startframe.items():
			if edit_in in cuts_by_startframe:
				cut = cuts_by_startframe[edit_in]
				matches[edit_in] = (cut, s)
				s.__dict__['_CUT'] = cut
				cut._SHOT = s
				cut.shotname = s.code
				cut.shot_id = s.id
			else:
				orphan_shots.append(s)

		for edit_in, c in cuts_by_startframe.items():
			if edit_in not in shots_by_startframe:
				orphan_cuts.append(s)

		del(c,s, shots_by_startframe, cuts_by_startframe)
		self.matches = matches


	def show_cuts(self, html=True):
		if not self.matches:
			self.match_shots_to_cuts()
		class CutList(object):
			cuts = self.cuts
			def _repr_html_(self):
				import qshot._ipython
				_SHOW_CUTS_TEMPLATE = """
<table
 class="table table-bordered table-striped table-hover table-condensed"
 style="font-size:12px">
    <thead style="background: lightgreen">
    {% for h in headers %}
        <td><b>{{ h }}</b></td>
    {% endfor %}
    </thead>
    <tr>
{% for row in rows %}
    <tr>
    {% for v in row %}
        <td >{{ v }}</td>
    {% endfor %}
    </tr>
{% endfor %}
 </table>"""

				import jinja2
				columns = ('number shotname shot_id clip_name edit_in edit_out edit_in_fr edit_out_fr '
						   'source_in source_out source_in_fr source_out_fr').split(' ')
				headers = ('num shot.code shot.id cut edit_in_tc edit_out_tc edit_in edit_out '
						   'source_in_tc source_out_tc source_in source_out').split(' ')
				data = []
				for i, cut in enumerate(self.cuts): # cut = self[0]
					data.append([cut[x] for x in columns])


				html = jinja2.Environment().from_string(qshot._ipython.LIST_TABLE_TEMPLATE)
				html = html.render(headers=headers, rows=data)
				return html
		return CutList()



# Connect Versions to shots based on cut/source in
"""
#s> 0572 A077R10R 28/A-463-02
#v> 28A_SC28AS015
#   28A_SC28AS021

#s> 1012 A076R10R 68/A-450-02
#v> 68A_SC68AS001
#  68A_SC68AS003


##from qshot.sql.model import Shot, Version
##shots = Shot.find(Shot.projectname=='knerten4')
##shots = dict(('%s-%s' % (s.cut_in,s.cut_out),s) for s in shots)
##
##versions = Version.find(Version.projectname=='knerten4',
##                        Version.layer=='master')
##matches = []
##orphans = []
##for v in versions:
##	key = '%s-%s' % (v.source_in,v.source_out)
##	if key in shots:
##		matches.append([shots[key],v])
##	else:
##		orphans.append(v)
##
##for s,v in matches:
##	if v in s.versions:
##		pass #print 'gottit', s, v
##	else:
##		print 'shitbang', s, v
##		#s.versions.append(v)
##		v.layer = 'master'
##for v in orphans:
##	v.layer = 'orphans'
##
##v.commit()
##for s,v in matches:
##	if s.tagstr and '#Vfx Match' not in s.tagstr:
##		s.tagstr += '#Vfx Match'
##	elif '#Vfx Match' not in s.tagstr:
##		s.tagstr = 'Vfx Match'
"""

##tm = time.time()
##from qshot.api import find
##print 'Imported api in  %s sec' % round(time.time()-tm, 3)
##
##tm = time.time()
##SHOTS = find('Shot', projectname='knerten4',
##            columns=['id','code', 'edit_in','edit_out',
##                     'Shot.cut_in','Shot.cut_out'])
##print 'Got shots in  %s sec' % round(time.time()-tm, 3)


##edls = {}
##for d in Path(r'N:\knerten4\footage\takes').dirs():
##	if d.name not in ('GRIDS','Grids_exr','storyline'):
##		print d.name, [f.stem for f in d.files('*.edl') if f.fnmatch('*_*1*')]
##		print d.name, [f.stem for f in d.files('*.edl')]
##		print

if __name__=='__main__':
	app = ImportKnertenShots(EDL, fps=25,
		                     path_edl = EDL)
	print app.show_cuts()._repr_html_()

	app