from __future__ import print_function
import sys
from qshot import Path

if __name__=='__main__':
	name = sys.argv[1]
	dirs = Path(r'\\{name}\c$\Python2x\Lib\site-packages'.format(name=name)).listdir()
	output = Path(__file__).parent + ('\\output\python_site_packages-%s.txt' % name)
	output.write(name + '\n' + ('-'*80) + '\n' + ('\n'.join(dirs)))

	print('{name}: {count} files/folders'.format(name=name, count=len(dirs)))
