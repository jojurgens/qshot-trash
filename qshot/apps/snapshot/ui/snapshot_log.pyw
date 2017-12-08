import os, sys
sys.path.insert(0, r'C:\qvisten_pipeline\qshot\qshot\scripts')
import qshot_command

if __name__=='__main__':
	qshot_command.snapshot_history(os.path.dirname(os.path.dirname(__file__)))