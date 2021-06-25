import fm_sync as sync
from qshot.sql.model import User

DRY_RUN = False
sync.DRY_RUN = DRY_RUN


if __name__ == '__main__':
	syncer = sync.ComputersSyncSpec()
	syncer.self_test() # oh man...