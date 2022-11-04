from __future__ import print_function
import os
env = dict((k,v) for k,v in os.environ.items() if k.startswith('NUKE_'))

print('SATAN ' * 10)
for k,v in env.items():
    if v and all([x.isdigit() for x in v]):
        env[k] = int(v)
    elif v and all([x in list('01234567890.') for x in v]):
        env[k] = float(v)

def main():
    print('EXECUTING GIGA MAIN')
    import pprint
    pprint.pprint(env)