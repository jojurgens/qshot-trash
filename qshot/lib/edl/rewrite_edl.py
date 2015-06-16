# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

from EDL import EditList
from  qshot import Path


if __name__=='__main__':
	while 1:
		print 'Please enter a filepath, or drag and drop an edl here, then press Enter:'
		edlFile = raw_input('')
		edlFile = edlFile.replace('"','')
		#edlFile = r"N:\knutsen\editorial\publish\edl_reels\Knutsen - Whole Movie - 2015-04-29.edl"
		edl = EditList(edlFile, skip_black=False)

		lines = []
		for cut in edl:
			#['002  AX       V     C        00:00:00:01 00:00:51:19 01:00:00:00 01:00:51:18',
			# '* FROM CLIP NAME: q001.0_s001.0_comp_v001.mov'],
			reel = ['AX','BL'][cut.black]#       V     C        '
			num = cut.number
			source_in, source_out, edit_in, edit_out = (cut['source_in'], cut['source_out'],
				                                        cut['edit_in'], cut['edit_out'])
			lines.append('{num:03d}  {reel}       V     C        {edit_in} {edit_out} {edit_in} {edit_out}'\
				         .format(**locals()))

			if cut.blip:
				lines.append('* FROM CLIP NAME: %s' % cut.clip_name)
			elif not cut.black:
				lines.append('* FROM CLIP NAME: BOBBY_BANG')
			lines.append('')

			if len(cut.lines)>2:
				print 'WARNING: More than two lines in edl entry for cut %i (%s)' % (cut.number, cut.edit_in)

		text = '\n'.join(lines)
		pth = Path(edlFile).replace('.edl','-REWRITE.edl').replace('.EDL','-REWRITE.edl')
		Path(pth).write(text)
		print '\nSaved '+pth
		print '-' * 80


