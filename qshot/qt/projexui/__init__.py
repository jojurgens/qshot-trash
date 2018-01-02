import os, sys
HERE = os.path.dirname(__file__)
if (HERE+'\\projex') not in sys.path:
    sys.path.append(HERE)
    sys.path.append(HERE+'\\projex')
    sys.path.append(HERE+'\\projexui')