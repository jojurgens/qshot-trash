from __future__ import print_function

HEADER ="""
TITLE:   ShitBangBanana
FCM: NON-DROP FRAME
""".strip()

"""
000001  q001.0_s001.0                    V     C        16:28:33:20 16:28:44:20 01:01:00:19 01:01:11:19
*FROM CLIP NAME:  q001.0_s001.0
"""
CUT = """
{num:06d}  {shotname:<33}V     C        {cut_in} {cut_out} {edit_in} {edit_out}
*FROM CLIP NAME:  {shotname}
""".strip()


from qshot import Path
from qshot import constants
from qshot.lib.edl import f2t

def export_edl(entities, filepath='', save_file=True, fps=None):
	# FixMe - only works with shots now. Should work with other types as well
	if not fps:
		try:
			fps = entities[0]['project']['fps']
		except:
			fps = constants.FPS_DEFAULT

	text = [HEADER]
	errors = []
	for i, ent in enumerate(entities):
		if any([x is None for x in (ent['edit_in'], ent['edit_out'], ent['cut_in'], ent['cut_out'])]):
			errors.append('Missing cut/edit numbers on %s' % ent['code'])
			continue

		text.append(CUT.format(num = i+1,
		                       shotname = ent['code'],
		                       edit_in  = f2t(ent['edit_in'], fps),
		                       edit_out = f2t(ent['edit_out']+1, fps),
		                       cut_in   = f2t(ent['cut_in'], fps),
		                       cut_out  = f2t(ent['cut_out']+1, fps)))
	if errors:
		raise TypeError('\n'.join(errors))

	if save_file:
		if not filepath:
			try:
				projectname = entities[0]['project']['code']
			except:
				projectname = 'export'
			filepath = Path('C:\qvisten_pipeline\qshot_dump', '%s.edl' % projectname).append_date(now=True)
			filepath = filepath.append_date(now=True)
		else:
			filepath = Path(filepath)

		filepath.write('\n'.join(text))
		filepath.selectfile()
		return filepath
	else:
		return '\n'.join(text)


if __name__=='__main__':
	from qshot import api
	shots = api._fnd('Shot', [['project_id', 'is', 1006],
	                          ['tagstr', 'contains', 'anim']])
	export_edl(shots)