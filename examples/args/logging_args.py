"""
usage: loggers.py [-h] [-log_broadcast] [-log_print] [-logwindow]
                  [-loglevel {NAG,DEBUG,INFO,WARN}] [-coverage]

A standardized arg parser with default Qshot arguments that can be reused by
other scripts

optional arguments:
  -h, --help            show this help message and exit

Logging:
  -log_broadcast
  -log_print
  -logwindow
  -loglevel {NAG,DEBUG,INFO,WARN}
  -coverage             Run with Coverage. Output is saved to main Qshot
                        folder unless -coverage_path is given. Note that this
                        must be implemented manually in each script that wants
                        to use Coverage.
"""
import sys
sys.path.insert(1, '../../')

import _qshot_bootstrap
parser = _qshot_bootstrap.global_argparse('logging', experimental=True, name='Logging')
args = parser.parse_args()
print('args: %s' % args)

from qshot import loggers
log = loggers.getLogger('qshot.example')

if __name__=='__main__':
    log.critical('Oh no!')
    log.warn('Look behind you!')
    log.info('The saxophone was invented in 1840s by Adolph Sax')
    log.debug('Debuggy')
    log.nag('Too much information')
    log.nag2('Way too much information')