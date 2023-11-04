try:
	import colorama
	from colorama import Fore
	colorama.init(autoreset=True)
	RED, CYAN, YELLOW, RESET = Fore.LIGHTRED_EX, Fore.LIGHTCYAN_EX, Fore.LIGHTYELLOW_EX, Fore.RESET
except ImportError:
	RED = CYAN = YELLOW = RESET = ''

# -----------------------------------------------------------------------------
if __name__=='__main__':
	# set sys.path
	import os, imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# -----------------------------------------------------------------------------

from qshot.qsix import raw_input
from qshot.sql.model import Project, Sequence
from qshot.apps.bid_days.old import sequence_bid_days_old as seq_bid
from qshot.sql.maintenance import sequence_task_status_cls_refactor as seq_status
from qshot.api.sequence import set_length
from qshot.api2 import find2
def seq_flow(projectname):
	project = Project.find_one(Project.code==projectname)

	seqs = Sequence.find(
		Sequence.project_id == project.id,
		Sequence.status != 'omt',
		Sequence.sequence_type.notin_(['extra','test']),
		joinedload = ['shots']
	)
	#seqs2 = find2(
	#	'Sequence', [['id', 'is', 'project.id'], ['status', 'is_not', 'omt'], ['sequence_type', 'is'] )

	# 1: Set seq lengths
	set_length(project.code, seqs, CYAN=CYAN, RESET=RESET)

	# 2: Do biddarooni
	seq_bid.update_bid_days(project, seqs, update_seq_lengths=False, commit=True, echo=False)

	# 3: Set seq task stuff
	seq_status.run(projectname)

if __name__=='__main__':
	import time
	import _qshot_bootstrap
	parser = _qshot_bootstrap.global_argparse(['database', 'logging'])
	parser.add_argument('-project', type=str.lower)
	parser.add_argument('-keep_open', action='store_true')

	args = parser.parse_args()
	if not args.project:
		while 1:
			from qshot.sql.helpers import recycle_session
			recycle_session()
			seq_flow('sabeltann2')

			recycle_session()
			seq_flow('fullgass')

			time.sleep(600)
	else:
		seq_flow(args.project)
		if args.keep_open:
			#for i in range(0, args.keep_open):
			#	print('This window will self destruct in %i seconds' % (args.keep_open-i))
			#	time.sleep(1)
			raw_input('Done. You can close this window now')
