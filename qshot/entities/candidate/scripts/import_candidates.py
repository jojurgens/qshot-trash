import sys
import pandas as pd
import numpy as np
CSV = (r'c:\qvisten_pipeline\qshot-dev\qshot\entities\candidate\scripts'
       r'\job-application-2018-01-29.csv')

sys.path.append(r'c:\qvisten_pipeline\qshot-dev')
_merge_func = lambda x: '/'.join([x[0].lower(), str(x[1]).split(' ')[0]])


def get_csv_data(filepath=CSV, remove_duplicates=True):
    df = pd.read_csv(filepath)

    # Merge contents of two columns to new one, to try to weed out duplicates
    df['merge_column'] = df[['Email','Entry Date']].apply(_merge_func, axis=1)

    # Replace numpy.NaN entries with empty string
    df = df.astype(object).replace(np.nan, '')

    if remove_duplicates:
        # Find rows with duplicate email - eg 'walt@disney.com/2017-11-27'
        dupes = pd.concat(g for _, g in df.groupby("merge_column") if len(g) > 1)
        dupe_mail_date = [x[0] for x in dupes.groupby('merge_column')['merge_column'].unique()]

        # Replace "Stilling" on the dupe entries
        df.loc[df.merge_column.isin(dupe_mail_date), 'Stilling'] = 'Anything'

        # Remove duplicates - keep first
        df2 = df.drop_duplicates(subset='merge_column', keep='first', inplace=False)

        #def _check_dupes():
        #    # just assert we did it correctly
        #    seen = []
        #    dupelist = {'1':[],'2':[]}
        #    data1 = df.to_dict(orient='records')
        #    for x in data1:
        #        if x['merge_column'] in seen:
        #            #print 'df1', x['merge_column']
        #            dupelist['1'].append(x['merge_column'])
        #        seen.append(x['merge_column'])
        #
        #    seen = []
        #    data2 = df2.to_dict(orient='records')
        #    for x in data2:
        #        if x['merge_column'] in seen:
        #            #print 'df2', x['merge_column']
        #            dupelist['2'].append(x['merge_column'])
        #        seen.append(x['merge_column'])
        #    assert len(dupelist['2'])==0
        #_check_dupes()
        return df2
    else:
        return df

def cleanup_csv(df):
    _merge = lambda x: ' '.join([y for y in x if y])
    df['name'] = df[['Name (First)', 'Name (Middle)', 'Name (Last)']].apply(_merge, axis=1)

    _merge = lambda x: ' - '.join([y for y in x if y])
    df['how_find'] = df[['Where did you hear of us?', 'Where?']].apply(_merge, axis=1)

    return df

def map_columns(df):
    # Rename columns
    MAPPING = [('merge_column',                 'ID'                ),
               ('name',                         'name'              ),
               ('Entry Date',                   'submitted'         ),
               ('Stilling',                     'position'          ),
               ('Email',                        'email'             ),
               ('Phone number (or similar)',    'phone'             ),
               ('Nationality',                  'nationality'       ),
               ('Current City',                 'city'              ),
               ('Upload CV',                    'url_cv'            ),
               ('Showreel',                     'url_showreel'      ),
               ('Showreel-password',            'showreel_password' ),
               ('From when are you available for hire?', 'from_when'),
               ('Years of relevant experience', 'years'             ),
               ('Norwegian Work Permit',        'work_permit_nor'   ),
               ('Eu Work Permit',               'work_permit_eu'    ),
               ('Eu Work Permit',               'work_permit_eu'    ),
               ('Application "essay"',          'main_text'         ),]

    df = df_csv.rename(columns=dict(x for x in MAPPING))
    df2 = df[[x[1] for x in MAPPING]]
    return df2

##
### ------------------------------------------------------------------------------

def get_sql_records():
    # Read candidates from Qshot
    from sqlalchemy import create_engine
    from qshot import database_config
    url = database_config._get('_mysql_url').split('/qshot')[0]+'/pfx_dw'
    engine = create_engine(database_config._mysql_url)

    df = pd.read_sql_query('SELECT * FROM Candidate WHERE retired=0', engine)

    # Add a merge column to db records, so that we can weed out duplicates from csv list
    # We might want to add this as a text key to the db table
    df['merge_column'] = df[['email','submitted']].apply(_merge_func, axis=1)

    # Replace numpy.NaN entries with empty string
    df = df.astype(object).replace(np.nan, '')

    return df












































"""

















##merged = pd.merge(df_csv, df_sql, on="email")




### Dupes in db
##recdupes = pd.concat(g for _, g in records.groupby("email") if len(g) > 1)
##dupe_ids = [x[0] for x in recdupes.groupby('id')['id'].unique()]


### Oh, just fuck this
##data2 = df2.to_dict(orient='records')
##data2 = dict(((x['Email'],x["Entry Date"].split(' ')[0]),x) for x in data2)
##
##for new in data2:
##	if data2['Email'] in records_by_email:
##		print data2['Email']


