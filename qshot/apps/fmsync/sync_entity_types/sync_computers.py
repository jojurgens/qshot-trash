import fm_sync as sync
from qshot.sql.model import User

if __name__ == '__main__':
	syncer = sync.ComputersSyncSpec()
	syncer.self_test() # oh man...