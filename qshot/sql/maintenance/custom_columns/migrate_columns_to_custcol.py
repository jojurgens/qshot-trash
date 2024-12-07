from __future__ import annotations

from typing import Optional as op
from sqlalchemy.orm import Session
from sqlalchemy import text
import logging

# Assuming qshot.api and qshot.sql.model are properly imported
from qshot.api import execute_query, custom_columns
from qshot.sql.model import (
    TABLES,
    Project,
    ColumnSchema,
    CustomColumn,
    Base,
    and_
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_custom_columns(
##    session: Session,
    project: Project,
    link_type: str,
    datatype: str,
    orig_colname: str,
    column_code: op[str] = '',
    column_label: op[str] = '',
    description: str = '',
    tagstr: str = '',
    category: str = 'Custom Columns',
    schema_only: bool = False,
    commit: bool = True
) -> tuple[ColumnSchema, list[CustomColumn]]:
    """
    Create custom columns and migrate data from a deprecated column.

    Args:
        session (Session): SQLAlchemy session.
        project (Project): Project object.
        link_type (str): The entity type (e.g., 'Shot').
        datatype (str): Data type of the column ('str', 'int', 'bool', 'date').
        orig_colname (str): Name of the deprecated column.
        column_code (op[str]): Code for the new custom column.
        column_label (op[str]): Label for the new custom column.
        description (str): Description of the custom column.
        tagstr (str): Tags for the custom column.
        category (str): Category of the custom column.
        schema_only (bool): If True, only create schema without migrating data.
        commit (bool): If True, commit changes to the database.

    Returns:
        tuple[ColumnSchema, list[CustomColumn]]: The schema and list of custom columns created.
    """
    print(
        f"Creating custom columns for project '{project.code}', link_type '{link_type}', column '{orig_colname}'"
    )

    # Get the table class from TABLES
    table_class = TABLES[link_type]

    # Build the WHERE clause based on datatype
    if datatype == 'str':
        value_clause = f"{orig_colname} IS NOT NULL AND {orig_colname} != ''"
    elif datatype == 'bool':
        value_clause = f"{orig_colname} IS NOT NULL AND {orig_colname} != 0"
    else:
        value_clause = f"{orig_colname} IS NOT NULL"

    # Build the SQL query to fetch records with non-null values in the deprecated column
    query_str = (
        f"SELECT id, code, {orig_colname} FROM {link_type} "
        f"WHERE {value_clause} AND project_id = {project.id} AND retired = 0"
    )

    # Execute the query
    rows = execute_query(query_str)

    if not rows:
        print(
            f"No records found for project '{project.code}' with column '{orig_colname}'"
        )
        return None, []

    print(
        f"Found {len(rows)} records in '{link_type}'"
        f" with column '{orig_colname}' for project '{project.code}'"
    )

    # Fetch SQLAlchemy ORM records for the entities
    entity_ids = [row['id'] for row in rows]
    entities = table_class.find(table_class.id.in_(entity_ids))
    entity_dict = {entity.id: entity for entity in entities}

    # Define column code and label
    column_code = column_code or orig_colname
    column_label = column_label or ' '.join(
        word.capitalize() for word in column_code.split('_')
    )


    # Create or get the ColumnSchema
    schema = custom_columns.get_schema(
        project = project.code,
        link_type = link_type,
        code = column_code,
        datatype = datatype,
        name = column_label,
        category = category,
        tagstr = tagstr,
        description = description,
        create_missing = True,
        sqla_record = True,
        commit = False
    )

    if schema_only:
        print("Schema created without data migration.")
        if commit:
            schema.commit()
        return schema, []

    # Migrate data from the deprecated column to the custom column
    custom_columns_list = []
    for i, row in enumerate(rows):
        entity = entity_dict.get(row['id'])
        if not entity:
            continue

        value = row[orig_colname]

        # Set the custom column value
        custom_column = custom_columns.set_value(
            entity = entity,
            schema = schema,
            value = value,
            add_to_session = True,
            commit = False,
            resolved = True
        )
        custom_columns_list.append(custom_column)

    if commit:
        CustomColumn.commit()
        print("Data migration completed and changes committed.")

    return schema, custom_columns_list


def find_projects_with_column(
##    session: Session,
    link_type: str,
    orig_colname: str,
    datatype: str,
    exclude_project_ids: op[list[int]] = None
) -> list[Project]:
    """
    Find projects that have data in the deprecated column.

    Args:
        session (Session): SQLAlchemy session.
        link_type (str): The entity type (e.g., 'Shot').
        orig_colname (str): Name of the deprecated column.
        datatype (str): Data type of the column.
        exclude_project_ids (op[list[int]]): list of project IDs to exclude.

    Returns:
        list[Project]: list of projects with data in the deprecated column.
    """
    exclude_project_ids = exclude_project_ids or []

    # Build the WHERE clause based on datatype
    if datatype == 'str':
        value_clause = f"{orig_colname} IS NOT NULL AND {orig_colname} != ''"
    elif datatype == 'bool':
        value_clause = f"{orig_colname} IS NOT NULL AND {orig_colname} != 0"
    else:
        value_clause = f"{orig_colname} IS NOT NULL"

    # Build the SQL query
    query_str = (
        f"SELECT DISTINCT project_id, projectname FROM {link_type} "
        f"WHERE {value_clause} AND retired = 0"
    )
    if exclude_project_ids:
        query_str += f" AND project_id NOT IN ({', '.join(map(str, exclude_project_ids))})"

    # Execute the query
    result = execute_query(query_str)
    project_ids = [row['project_id'] for row in result]

    # Fetch Project objects
    projects = Project.find(Project.id.in_(project_ids))
    print(f"Found {len(projects)} projects with column '{orig_colname}'")

    return projects


def migrate_column_to_custom(
##    session: Session,
    link_type: str,
    datatype: str,
    orig_colname: str,
    column_code: op[str] = '',
    column_label: op[str] = '',
    category: str = '',
    tagstr: str = '',
    description: str = '',
    specific_projects: op[list[Project]] = None,
    exclude_projects: op[list[str]] = None
):
    """
    Migrate data from a deprecated column to a custom column across projects.

    Args:
        session (Session): SQLAlchemy session.
        link_type (str): The entity type (e.g., 'Shot').
        datatype (str): Data type of the column.
        orig_colname (str): Name of the deprecated column.
        column_code (op[str]): Code for the new custom column.
        column_label (op[str]): Label for the new custom column.
        category (str): Category of the custom column.
        tagstr (str): Tags for the custom column.
        description (str): Description of the custom column.
        specific_projects (op[list[Project]]): list of specific projects to process.
        exclude_projects (op[list[str]]): list of project codes to exclude.
    """
    # Get projects to process
    if specific_projects is None:
        projects = find_projects_with_column(
##            session=session,
            link_type=link_type,
            orig_colname=orig_colname,
            datatype=datatype,
            exclude_project_ids=[],
        )
    else:
        projects = specific_projects

    exclude_projects = exclude_projects or []

    for project in projects:
        if project.code in exclude_projects:
            print(f"Skipping project '{project.code}'")
            continue

        # Check if the schema already exists
        schema_code = custom_columns.get_column_name(link_type, project.code, column_code or orig_colname)
        existing_schema = ColumnSchema.find_by(code=schema_code)#.first()
        if existing_schema:
            print(f"Schema '{schema_code}' already exists. Skipping project '{project.code}'")
            continue

        # Perform the migration
        create_custom_columns(
##            session=session,
            project = project,
            link_type = link_type,
            datatype = datatype,
            orig_colname = orig_colname,
            column_code = column_code,
            column_label = column_label,
            description = description,
            tagstr = tagstr,
            category = category or 'Custom Columns',
            commit = True
        )


if __name__ == '__main__':
    # Example usage of the migration script.
    """
    sm_passes (Unicode)
      SELECT projectname, id, code, sm_passes FROM Shot WHeRE sm_passes IS NOT NULL AND sm_passes!=''
        solan2_animatic3.............3
        test_project.................4
        hakkebakke_purgatory.........9
        solan2_animatic4............16
        None........................23
        solan3_purgatory............25
        kardemommeby................29
        momme.......................31
        solan2_animatic35...........62
        solan2_animatic2............72
        solan2......................79
        hakkebakke..................84
        solan3.....................111
        knerten4...................381
        """

    # list of project codes to exclude
    exclude_projects = [
        'solan3_purgatory', 'solan2_animatic3', 'solan2_animatic4', 'solan2_animatic2',
        'hakkebakke_purgatory', 'solan1_textless2', 'solan2_animatic35', 'test_project',
        'kardemommeby'
    ]


    # Migrate 'sched_date' from 'Shot' to custom columns
    migrate_column_to_custom(
        link_type = 'Shot',
        datatype = 'str',
        orig_colname = 'sm_passes',
        column_code = 'sm_passes',
        column_label = 'Layers',
        category = 'Stop Motion',
        tagstr = 'Stop Motion',
        description = "Database column 'sm_passes' deprecated on 2024-11-31",
        exclude_projects = exclude_projects
    )

    # Add additional migrations as needed
    # e.g.,
    # migrate_column_to_custom(
    #     session=session,
    #     link_type='Shot',
    #     datatype='str',
    #     orig_colname='sm_cheese',
    #     column_code='sm_cheese',
    #     column_label='Cheese',
    #     category='Stop Motion',
    #     tagstr='Stop Motion',
    #     description="Who has the Cheese",
    #     exclude_projects=exclude_projects,
    # )

##    session.close()


