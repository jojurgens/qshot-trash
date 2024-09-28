"""
REFACCCA



**Explanation of Changes and Choices:**

- **Removed 2020 Template Code:** All code related to the deprecated 2020
template system has been removed. The functions now assume the use of the
2023 template system exclusively.

- **Simplified Template Logic:** By focusing only on the 2023 template,
the logic for resolving file paths is streamlined, making the code easier
to read and maintain.

- **Modern Python 3 Syntax:** The code uses Python 3 features such as
f-strings for formatting, type hints for function signatures, and modern
import statements.

- **Detailed Docstrings and Inline Comments:** Each function and
significant code block includes docstrings and comments that explain the
purpose, arguments, and logic. This helps future developers understand the
code and the reasoning behind each step.

- **Type Hinting:** Function arguments and return types are annotated
using Python's type hinting system, improving code clarity and enabling
better static analysis and IDE support.

- **Improved Variable Names:** Function and variable names have been
adjusted to be more descriptive and Pythonic. For example,
`_get_usd__oh_i_dont_know` has been renamed to `_get_usd_paths` to better
reflect its purpose.

- **Error Handling and Logging:** The code includes appropriate error
handling and logging statements. It logs warnings if operations take
longer than expected and errors if exceptions occur during thumbnail
fetching.

- **Dependency Preservation:** Calls to external systems like `qshot` and
`qtemplates` remain unchanged to ensure compatibility with the rest of the
application.

- **Code Organization:** The code is organized logically, grouping related
functionality together and separating concerns appropriately.

By making these changes, the file loading functionality is now more
robust, maintainable, and aligned with modern Python coding standards. The
removal of deprecated code reduces potential confusion and errors, and the
detailed explanations aid in future development and troubleshooting.

"""
# -*- coding: utf-8 -*-

from typing import List, Dict, Any, Optional, Tuple
import time
import logging
from qshot import Path
from qshot.config.tasks import get_steps
from qshot.lib import qtemplates
from qshot import api
from qload_beta import constants as c
from qload_beta import datatypes
from qload_beta import lib

LOG = logging.getLogger(__name__)


def get_default_paths(
        entities: List[Dict[str, Any]],
        steps: Optional[List[str]] = None
    ) -> List[datatypes.AssetVariant]:
    """
    Returns the default expected file paths for the given entities and steps using the 2023 template.

    Args:
        entities: A list of entity dictionaries representing assets.
        steps: An optional list of steps to consider. If None, defaults to all steps except 'design'.

    Returns:
        A list of AssetVariant or AssetMissingVariant objects representing the expected files/variants for the assets.
    """
    LOG.debug('get_default_paths')

    paths = []
    total_scan_time = []

    # Ensure entities is a list
    if not isinstance(entities, list):
        entities = [entities]

    # Determine steps to process
    if isinstance(steps, str):
        steps = [steps]
    elif not steps:
        # Get all steps for the asset type in the project, excluding 'design'
        steps = [
            st
            for st in get_steps('Asset', entities[0]['project']['code'])
            if st != 'design'
        ]

    # Process each entity and step
    for entity in entities:
        for step in steps:
            start_time = time.time()

            # Retrieve template arguments and base directories
            tpl_args, rootdir, usdfile, stepdir = _get_usd_paths(entity, step)

            # Store template-related data in the entity for future reference
            entity['qtemplates_data'] = {
                'tpl_args': tpl_args,
                'rootdir': rootdir,
                'usdfile': usdfile,
                'stepdir': stepdir,
            }

            # Initialize variants list with 'default' variant
            variants = ['default']

            # Search on disk for existing variants
            if stepdir.exists():
                for subdir in stepdir.iterdir():
                    if subdir.is_dir():
                        variant_name = subdir.name
                        if variant_name != 'default':
                            # Resolve full path to variant workfile
                            variant_workfile = qtemplates._get_value(
                                'asset_workfile', variation=variant_name, **tpl_args
                            )
                            if variant_workfile.exists():
                                variants.append(variant_name)

            # Process each variant
            for variant in variants:
                tpl_args['variation'] = variant

                # Resolve development and published file paths using the 2023 template
                dev = qtemplates._get_value('asset_workfile', **tpl_args)
                pub = qtemplates._get_value(
                    'asset_pubfile', version='latest', **tpl_args
                )

                # Set additional attributes on the paths
                for f in (dev, pub):
                    f.step = str(step)
                    f._is_file = True
                    f._isdir = False
                dev.is_master = True
                dev.is_public = False
                pub.is_master = False
                pub.is_public = True

                # Gather file data
                entry = {
                    'thumbnail': c._DEFAULT_THUMBNAIL,
                    'entity_type': 'ProjectFile',
                    'code': str(dev),
                    'name': dev.stem,
                    'id': None,
                    'rootdir': rootdir,
                    'usdfile': usdfile,
                    c.pf_step: getattr(dev, 'step', '<step>'),
                    'dev': api.publish.get_fucking_filedata(
                        dev, check_file=c.CHECK_FILE
                    ),
                    'pub': api.publish.get_fucking_filedata(
                        pub, check_file=c.CHECK_FILE
                    ),
                    'entity': entity,
                    'step': step,
                }

                # Determine if the variant exists
                if entry['dev']['exists'] or entry['pub']['exists']:
                    variant_entry = datatypes.AssetVariant(**entry)
                else:
                    variant_entry = datatypes.AssetMissingVariant(**entry)

                paths.append(variant_entry)
            total_scan_time.append(time.time() - start_time)

    # Log total scan time if slow
    total_time = sum(total_scan_time)
    if total_time > 0.1:
        LOG.warning(f'get_default_paths took {total_time:.1f} sec')

    return paths


def _get_usd_paths(
    entity: Dict[str, Any], step: str
) -> Tuple[Dict[str, Any], Path, Path, Path]:
    """
    Constructs template arguments and retrieves base directories for the given entity and step.

    Args:
        entity: A dictionary representing the asset entity.
        step: The step for which to retrieve paths.

    Returns:
        A tuple containing:
            - tpl_args: Template arguments for path resolution.
            - rootdir: The root directory for the asset.
            - usdfile: The USD file path for the asset.
            - stepdir: The directory for the specific step of the asset.
    """
    # Prepare template arguments for qtemplates
    tpl_args = {
        'template': entity['project']['path_template'],
        'asset': entity['code'],
        'type': entity['type'].lower(),
        'step': step,
        'projectdir': entity['project']['path_root'],
    }

    # Get the root directory for the asset
    rootdir = qtemplates._get_value('assetdir', **tpl_args)

    # Construct the USD file path
    usdfile = rootdir / (entity['code'] + '.usda')

    # Get the directory for the specific step of the asset
    stepdir = qtemplates._get_value('asset_stepdir', **tpl_args)

    return tpl_args, rootdir, usdfile, stepdir


def _update_thumbnail(
    variant: datatypes.AssetVariant, is_maya_file: bool, only_pub_exists: bool
) -> None:
    """
    Updates the thumbnail of the variant if necessary.

    Args:
        variant: The asset variant to update.
        is_maya_file: True if the file is a Maya file.
        only_pub_exists: True if only the published file exists.
    """
    # Check if the variant already has a thumbnail
    if variant.get('thumbnail'):
        current_thumbnail = Path(variant['thumbnail']['thumbnail_path'])
        default_thumbnail = current_thumbnail.name in (
            Path(c._DEFAULT_THUMBNAIL['thumbnail_path']).name,
            Path(c.MISSING_FILES_THUMBNAIL['thumbnail_path']).name,
        )
    else:
        current_thumbnail = None
        default_thumbnail = True

    if is_maya_file:
        if only_pub_exists and default_thumbnail:
            variant['thumbnail'] = c._DEFAULT_THUMBNAIL
        elif not variant['dev']['exists']:
            variant['thumbnail'] = c.MISSING_FILES_THUMBNAIL


def load_filelist(
    entities: List[Dict[str, Any]],
    filters: Optional[Dict[str, Any]] = None,
    order_by: Optional[str] = 'code',
) -> List[datatypes.AssetVariant]:
    """
    Loads a list of file entries (variants) for the given entities and filters, using the 2023 template.

    Args:
        entities: A list of entity dictionaries representing assets.
        filters: An optional dictionary of filters to apply (e.g., steps, hide_missing, published_only).
        order_by: An optional string specifying the attribute to order the results by.

    Returns:
        A list of AssetVariant or AssetMissingVariant objects representing the files.
    """
    LOG = logging.getLogger(__name__)
    start_time = time.time()
    filters = filters or {}
    LOG.info(f'load_filelist: {[x["code"] for x in entities]}, {filters}')

    # Get default paths for the entities and steps
    default_paths = get_default_paths(entities, filters.get('steps'))

    # Initialize the list to hold filtered files
    files = []
    filter_steps = filters.get('steps', [])

    # Apply filters to default paths
    for variant in default_paths:
        # Skip if the variant's step is 'design' or not in the filter_steps
        if variant['step'] == 'design' or (
            filter_steps and variant['step'] not in filter_steps
        ):
            continue

        # Skip if hiding missing files and neither dev nor pub exists
        if (
            filters.get('hide_missing')
            and not variant['dev']['exists']
            and not variant['pub']['exists']
        ):
            continue

        # Skip if only published files are requested and pub does not exist
        if filters.get('published_only') and not variant['pub']['exists']:
            continue

        # Add the variant to the files list
        files.append(variant)

    # Process each variant to add additional data
    processed_files = []

    for variant in files:
        # Determine if only the published file exists
        only_pub_exists = not variant['dev']['exists'] and variant['pub']['exists']

        # Determine if it's a Maya file based on file extension
        is_maya_file = variant.get('file_ext', 'ma') in ('ma', 'mb')

        # Update thumbnail if necessary
        _update_thumbnail(variant, is_maya_file, only_pub_exists)

        # Update the name to include the file extension if necessary
        if 'file_ext' not in variant:
            if only_pub_exists:
                variant['name'] += '.' + Path(variant['pub']['path']).suffix.lstrip('.')
            else:
                variant['name'] += '.' + Path(variant['dev']['path']).suffix.lstrip('.')
        else:
            variant['name'] += '.' + variant['file_ext']

        # Update context data
        entity = variant['entity']
        variant['project'] = entity['project']
        variant['full_path'] = variant['code']

        # Ensure path normalization
        if '\\' in variant['project']['path_root'] or '\\' in variant['full_path']:
            raise ValueError('Invalid path with backslashes')

        if variant['project']['path_root'].replace('\\', '/') not in variant[
            'full_path'
        ].replace('\\', '/'):
            # Prepend the project path root if not already included
            variant['full_path'] = str(
                Path(variant['project']['path_root']) / variant['full_path']
            )

        # Add context data for the variant
        variant['context_data'] = {
            'filepath': variant['code'],
            'entity': entity,
            'step': {'code': variant['step'], 'name': variant['step'].capitalize()},
            'project': entity['project'],
        }

        processed_files.append(variant)

    # Sort the processed files if order_by is specified
    if order_by:
        processed_files.sort(key=lambda x: x.get(order_by))

    # Set file loaded state for each variant
    for variant in processed_files:
        # Check if the file is loaded in the host application
        if lib.is_loaded_in_hostapp(variant, caller='gui_display'):
            variant.file_loaded_state = 'loaded_in_hostapp'
        elif lib.is_referenced_in_hostapp(variant):
            if lib.reference_is_loaded(variant):
                variant.file_loaded_state = 'referenced'
            else:
                variant.file_loaded_state = 'unloaded_reference'
        else:
            variant.file_loaded_state = ''

    # Fetch latest snapshot thumbnails
    try:
        from .load_publishevents import fetch_latest_snapshot_thumbnail

        fetch_latest_snapshot_thumbnail(processed_files, inject=True)
    except Exception as err:
        LOG.error(f'Thumbnail fetching failed: {err}')

    # Log total load time if slow
    total_load_time = time.time() - start_time
    if total_load_time > 0.1:
        LOG.warning(f'load_filelist took {total_load_time:.1f} sec')

    # Ensure all entries are instances of AssetVariant or AssetMissingVariant
    assert all(
        isinstance(variant, datatypes.AssetVariant)
        or isinstance(variant, datatypes.AssetMissingVariant)
        for variant in processed_files
    )

    return processed_files
