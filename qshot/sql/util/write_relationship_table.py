import csv
from qshot.sql.schema import SCHEMA

EXCLUDE_TABLES = (
    'SmLightSetup',
    'Stuff',
    'Candidate',
    'Audiofile',
    'Config',
    'Department',
    'Movie',
    'Position',
    'ProjectService',
    'Renderjob',
    'Scene',
    'Shotgroup',
    'UserService'

)
EXCLUDE_COLUMNS = ('updated_by', 'created_by')

def extract_relationships(schema):
    relationships = []

    for table, columns in schema.items():
        if table in EXCLUDE_TABLES:
            continue
        for column, details in columns.items():
            if details['relationship']:
                if column in EXCLUDE_COLUMNS:
                    continue

                # Define `other_side` separately for readability
                other_side = details['relationship'].get('other_side', 'unknown')
                backref_or_populates = details['relationship'].get(
                    'back_populates', details['relationship'].get('backref', '')
                )
                full_other_side = f"{other_side}.{backref_or_populates}".strip('.')

                relationship_data = {
                    'table': table,
                    'relationship': column,
                    'relationship_type': details.get('relationship_type', 'unknown'),
                    'other_side': full_other_side,  # e.g., 'Note.assets'
                    'primaryjoin': details['relationship'].get('primaryjoin', []),
                    'primaryjoin_other': details['relationship'].get(
                        'primaryjoin2', []
                    ),
                    'secondary': details['relationship'].get('secondary', None),
                    'other_side_details': schema.get(other_side, {}),
                }

                relationships.append(relationship_data)

    return relationships


def resolve_primaryjoin_other_side(rel):
    # Extract the table name from the other side of the relationship
    other_table = rel['other_side'].split('.')[0]
    other_side_details = rel['other_side_details']

    # Iterate over columns in the other side details to find the matching relationship
    for column, details in other_side_details.items():
        relationship = details.get('relationship')
        primaryjoin = relationship.get('primaryjoin', []) if relationship else []
        is_matching_secondary = (
            relationship and relationship.get('secondary') == rel['secondary']
        )

        # If the relationship matches the secondary table, format the primaryjoin
        if is_matching_secondary:
            return ' - '.join([f"{pj[0]}.{pj[1]}" for pj in primaryjoin])

    return ''


def generate_markdown_table(relationships):
    markdown = ""
    current_table = None

    for rel in relationships:
        if rel['table'] != current_table:
            # Close the previous table section if it exists
            if current_table:
                markdown += "\n"

            # Create new section header
            markdown += f"## {rel['table']}\n"
            headers = [
                'This Side',
                'Other Side',
                'Type',
                'Join',
                'Join, other side',
            ]
            markdown += "| " + " | ".join(headers) + " |\n"
            markdown += "| " + " | ".join(['-' * len(col) for col in headers]) + " |\n"
            current_table = rel['table']

        # Create row for each relationship
        row = [
            f"`{rel['relationship']}`",
            f"{rel['other_side']}",
            f"*{rel['relationship_type']}*",
        ]

        # For m2m relationships include the table in the middle
        if rel['relationship_type'] == 'm2m' and rel['secondary']:
            primaryjoin = (
                f"{rel['table']}.id - {rel['secondary']}.{rel['primaryjoin'][1][1]}"
            )
            primaryjoin_other = resolve_primaryjoin_other_side(rel)
        else:
            primaryjoin = ' - '.join([f"{pj[0]}.{pj[1]}" for pj in rel['primaryjoin']])
            primaryjoin_other = ' - '.join(
                [f"{pj[0]}.{pj[1]}" for pj in rel['primaryjoin_other']]
            )

        row.extend([primaryjoin, primaryjoin_other])

        markdown += "| " + " | ".join(row) + " |\n"

    return markdown


if __name__ == '__main__':
    relationships = extract_relationships(SCHEMA)
    markdown_table = generate_markdown_table(relationships)
    print('# Model Relationships\n')
    print(markdown_table)
    print('\n\n')
    print("The following tables are excluded from the relationships table:")
    print('- ' + '\n- '.join(EXCLUDE_TABLES))
    print('\n\n')
    print("The following columns are found on pretty much all tables, but have been left out:")
    print('- ' + '\n- '.join(EXCLUDE_COLUMNS))
    # Uncomment if CSV is needed
    # generate_csv(relationships, columns_to_include, 'relationships.csv')
