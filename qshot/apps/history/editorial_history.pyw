import sys
import history
if __name__=='__main__':
	if len(sys.argv)>1:
		history.show_history('Editorial', True, sys.argv[1])
	else:
		history.show_history('Editorialx', True, 'hakkebakke')