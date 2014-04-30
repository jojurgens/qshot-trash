import sys
from qshot import Path
f = Path(__file__).parent / 'kakak.txt'
f.write('\n'+str(sys.argv[1:]), append=True)