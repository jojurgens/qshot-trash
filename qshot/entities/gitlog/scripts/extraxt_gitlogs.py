# coding: utf-8
import sys
import datetime as dt
"""
UPDATE gitlog SET year=2021 WHeRE `date` like '2021%';
UPDATE gitlog SET year=2022 WHeRE `date` like '2022%';
UPDATE gitlog SET month=1 WHeRE `date` like '%-01-%';
UPDATE gitlog SET month=2 WHeRE `date` like '%-02-%';
UPDATE gitlog SET month=3 WHeRE `date` like '%-03-%';
UPDATE gitlog SET month=4 WHeRE `date` like '%-04-%';
UPDATE gitlog SET month=5 WHeRE `date` like '%-05-%';
UPDATE gitlog SET month=6 WHeRE `date` like '%-06-%';
UPDATE gitlog SET month=7 WHeRE `date` like '%-07-%';
UPDATE gitlog SET month=8 WHeRE `date` like '%-08-%';
UPDATE gitlog SET month=9 WHeRE `date` like '%-09-%';
UPDATE gitlog SET month=10 WHeRE `date` like '%-10-%';
UPDATE gitlog SET month=11 WHeRE `date` like '%-11-%';
UPDATE gitlog SET month=12 WHeRE `date` like '%-12-%';
"""
REPOS = [

    #{'name': 'qapi',
    # 'path': r'C:\qvisten_pipeline\qapi'},
    {'name': 'qdead',
     'path': r'\\storage\repository\custom\qdead'},

    #{'name': 'studio',
    # 'path': r'S:\pipeline\qscripts\studio\studio-dev'},
    #{'name': 'qshot',
    #'path': r'c:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev',
    ##'range': ['20fd889520e58a869654f3e0271f2f6852a4c3ef',
    ##          '153fdc82d208b794195ff43444aea190c447d211']
    #},
    #{'name': 'qshot_releases',
    # 'path': r'c:\qvisten_pipeline\qshot'},
    #{'name': 'qscripts',
    # 'path': 'S:\\pipeline\\qscripts\\qscripts\\qscripts-dev'},
    #{'name': 'qcache',
    # 'path': r'S:\pipeline\qscripts\qcache\qcache-dev'},
    #{'name': 'qnuke',
    #'path': r'S:\pipeline\qscripts\qnuke\qnuke-dev'},
    #{'name': 'qpublish',
    #'path': r'S:\pipeline\qscripts\qpublish\qpublish-dev'},
    #{'name': 'light_toolbox',
    # 'path': r'S:\pipeline\qscripts\light_toolbox\light_toolbox-dev'},
    #{'name': 'qudini',
    # 'path': r'S:\pipeline\qscripts\qudini\qudini-dev'},
    #{'name': 'qcam',
    # 'path': r'S:\pipeline\qscripts\qcam\qcam-dev'},
    #{'name': 'qtemplates',
    # 'path': r'S:\pipeline\qscripts\qtemplates\qtemplates-dev'},
    #{'name': 'qrigmanager',
    # 'path': r'S:\pipeline\qscripts\qrigmanager\qrigmanager-v1.0'},
    #{'name': 'qrig',
    # 'path': r'C:\qvisten_pipeline\qrig\qrig-master'},
    #

]

CACHE = r'c:\qvisten_pipeline\QSHOT_DEPLOY-DEV\gitlogs.pickle'

def get_logs():
    import git
    REPOSITORIES = {}
    for repo_config in REPOS:
        repo = git.Repo(repo_config['path'])
        # repo.iter_commits("{}..{}".format(*repo_config['range']))
        if 'range' in repo_config:
            # Specify first and last sha to limit how much we extract.
            # Oldest commit must be first
            repo.iter_commits("{}..{}".format(*repo_config['range']))
        else:
            iter_commits = repo.iter_commits()

        data = []
        for commit in iter_commits:
            if commit.authored_datetime.year!=2022:
                continue
            entry = {
                'sha': str(commit),
                'author': commit.author.name,
                'message': commit.message,
                'date': commit.authored_datetime
            }
            data.append(entry)
            msgstr = data[-1]['message'].replace('\n', ' ')
            print(u'{name} {datestr} - {author}: {msg}'
                  .format(name=repo_config['name'],
                          datestr=entry['date'].strftime('%Y-%m-%d'),
                          msg=msgstr,
                          author=entry['author']))
        REPOSITORIES[repo_config['name']] = data
    return REPOSITORIES

def save_to_db(REPOSITORIES):
    from sqlalchemy import insert
    from qshot.sql.model import GitLog

    i = 0
    for repo_name, commits in REPOSITORIES.items():
        for commit in commits:
            commit['date'] = commit['date'].replace(tzinfo=None)
            commit['code'] = '%s %s' % (repo_name, commit['date'].strftime('%Y-%m-%d %H:%M:%S'))
            commit['message'] = commit['message'][:2221]
            x = insert(GitLog).values(repo=repo_name, **commit)
            GitLog.session.execute(x)
        GitLog.session.commit()

if __name__=='__main__':
    REPOSITORIES = get_logs()
    save_to_db(REPOSITORIES)
