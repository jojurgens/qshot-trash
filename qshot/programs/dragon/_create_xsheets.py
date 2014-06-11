import qshot.programs.dragon.create_take as crt
import qshot.programs.dragon.cuts as cuts
import qshot.programs.dragon.paths as take_paths
from qshot.sql.model import Shot

if __name__=='__main__':
	cutlist = cuts.get_cutlist('solan2', 'q349.8')
	cuts.print_table(cutlist)

	for cut in cutlist:
		paths = take_paths.get_paths('solan2', 'q349.8', **cut)
		crt.create_xsheet(xsheet_takedir=paths['xsheet'],
		                  overwrite=True,
		                  **cut)

		#takedir=paths['xsheet'],
##		paths = take_paths.get_paths('solan2', 'q349.8', cut['shotname'])
##		#paths = cut['paths']
##		crt.create_xsheet(takedir=paths['xsheet'],
##		                  audio_file=paths['audio_shot'],
##		                  **cut)

