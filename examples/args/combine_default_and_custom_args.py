import sys
sys.path.insert(1, '../../')

import _qshot_bootstrap
parser = _qshot_bootstrap.global_argparse('logging', experimental=True, name='Logging')
parser.add_argument('-hello', action='store_true')
args = parser.parse_args()

if args.hello:
    print('Hey!')