import sys
import datetime as dt
from qshot import Path
args = ' '.join(sys.argv[1:])
takedir = Path(sys.argv[-1]).parent
takedir = Path(__file__).parent / 'xml_backup'
now = dt.datetime.now().strftime('%Y-%m-%d__%H.%M.%S')
Path(takedir, now + '__' + '-'.join(sys.argv[4:-1])+'.zip').write(args)