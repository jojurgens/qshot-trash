from __future__ import absolute_import, division



if __name__=='__main__':
    import sys
    import qshot.apps.scan_versions.extract_aovs as this
    this._demo()
    sys.exit(0)

import re
import qshot
from qshot.lib.qpath.file_sequence import FileSequence
from .helpers import handle_error2

if qshot._NAVIGATION_HELPER:
    from . import extract_aovs_tests

def extract_aovs(imseqs):
    # type: (list[FileSequence]) -> tuple[dict[str, list[FileSequence]], list[FileSequence], str]
    """ Extract passes (beauty, zdepth, etc.) and determines the colorspace
    from a list of `FileSequence` image sequences objects, as well as the color space,
    by parsing the file names in the image sequences.

    Args:
        imseqs: A list of `FileSequence` objects representing image sequences.

    Returns:
        tuple:
            - aovs: A dict where keys are AOV (Arbitrary Output Variables) names,
                and values are lists of `FileSequence` objects for that pass.
            - main: A list containing the main (beauty/RGBA) render pass, usually
                consisting of a pair of EXR and JPG/PNG sequences.
            - colorspace: The detected colorspace, such as 'ACEScg',
                or an empty string if none is found.

    Raises:
        Exception: If there are mismatches in full resolution and proxy image sequences
          in terms of frame count or frame ranges.
        Exception: If the file types in the main pass do not match expected formats
          (EXR/JPG or EXR/PNG).
    """

    aovs, main = {}, []  # Initialize AOV dictionary and main list for beauty pass
    # Check if any sequence has 'ACEScg' in its name to determine the colorspace
    colorspace = 'ACEScg' if any('ACEScg' in imq.name for imq in imseqs) else ''

    for imq in imseqs:
        # Remove '-ACEScg' from the name if present to normalize naming
        name = imq.name.replace('-ACEScg', '')
        # Use regex to match version numbers and optional AOV names (e.g., '-v001-beauty')
        match = re.search(r'(?:-v)(\d{3})(?:[.-](\w+))?', name)

        # If a version and AOV name are found, categorize them
        if match and match.group(2):
            aov_name = match.group(2)  # Get the AOV name (e.g., beauty, zdepth, etc.)
            if aov_name == 'beauty':  # Special case for the 'beauty' pass
                main.append(imq)
            else:
                # Group other passes by their AOV name
                aovs.setdefault(aov_name, []).append(imq)
        else:
            # If no AOV name is found, assume it's part of the main beauty pass
            main.append(imq)

    # If the main beauty pass is present, validate it
    if main:
        # Check if we have exactly two sequences for the main pass (EXR and JPG/PNG)
        if len(main) != 2:
            handle_error2('Did not find pair of exr and jpg/png')
        else:
            fullres, proxy = main  # Unpack the two sequences

            # Check for frame count mismatch between exr and jpg/png sequences
            fullres_count = len(fullres.frameranges['existing'])
            proxy_count = len(proxy.frameranges['existing'])
            if fullres_count != proxy_count:
                handle_error2(
                    "Fullres/proxy frame count mismatch ({fullres_count}/{proxy_count})"
                    .format(**locals())
                )

            # Check if frame ranges are identical between full resolution and proxy sequences
            fullres_range = fullres.frameranges['existing_ranges_str']
            proxy_range = proxy.frameranges['existing_ranges_str']
            if fullres_range != proxy_range:
                handle_error2(
                    "Fullres/proxy same length, but mismatch in frame ranges. Fullres: {fullres_range}, Proxy: {proxy_range}"
                    .format(**locals())
                )

            # Ensure the file types of the main sequences are either EXR/JPG or EXR/PNG
            filetypes = sorted([x.filetype for x in main])
            if filetypes not in (['exr', 'jpg'], ['exr', 'png']):
                handle_error2('Unexpected file types, oh no: %s' % ', '.join(filetypes))
                # FixMe: Add additional checks here - for example Canon Raw files and JPG combinations for stop motion

    # Return the extracted AOVs, main beauty pass, and colorspace
    return aovs, main, colorspace


def _demo():
        files = []
        for filename in [
            u'q020.0_s002.0-main-v004-ACEScg-crypto_asset.%05d.exr',
            u'q020.0_s002.0-main-v004-ACEScg.%05d.exr',
            u'q020.0_s002.0-main-v004-ACEScg.%05d.jpg',
            u'q020.0_s002.0-main-v004-ACEScg-crypto_material.%05d.exr',
            u'q020.0_s002.0-main-v004-ACEScg-crypto_object.%05d.exr',
            u'q020.0_s002.0-main-v004-ACEScg-emission.%05d.exr',
            u'q020.0_s002.0-main-v004-ACEScg-Z.%05d.exr'
            ]:
            files.extend([('N:/spermageddon/feature/' + filename % i) for i in range(20)])

        import qshot.lib.qpath.file_sequence as fseq
        imseqs = fseq.extract_sequences(files, get_stats=False) # type: list[fseq.FileSequence]
        aovs, main, colorspace = extract_aovs(imseqs)

        exr, jpg = main
        assert str(exr) == '<FileSequence N:/spermageddon/feature/q020.0_s002.0-main-v004-ACEScg.%05d.exr 0-19>'
        assert str(jpg) == '<FileSequence N:/spermageddon/feature/q020.0_s002.0-main-v004-ACEScg.%05d.jpg 0-19>'
        assert (
            (exr.name, exr.start, exr.end, exr.filetype, len(exr.files))
            == ('q020.0_s002.0-main-v004-ACEScg', 0, 19, 'exr', 20)
        )
        assert (
            (jpg.name, jpg.start, jpg.end, jpg.filetype, len(jpg.files))
            == ('q020.0_s002.0-main-v004-ACEScg', 0, 19, 'jpg', 20)
        )
        assert list(sorted(aovs.keys())) == [
            'Z',
            'crypto_asset',
            'crypto_material',
            'crypto_object',
            'emission',
        ]

        aov = aovs['Z'][0]
        assert (
            (aov.name, aov.start, aov.end, aov.filetype, len(aov.files))
            == ('q020.0_s002.0-main-v004-ACEScg-Z', 0, 19, 'exr', 20)
        )
        assert str(aov) == '<FileSequence N:/spermageddon/feature/q020.0_s002.0-main-v004-ACEScg-Z.%05d.exr 0-19>'
        assert colorspace == 'ACEScg'


        # FileSequence object looks more or less like this:
        framenums = range(1, 20)
        {
            'dates': None,
            'end': 19,
            'files': [
	            'N:/spermageddon/feature/q020.0_s002.0-main-v004-ACEScg-Z.%05d.exr' % i
	            for i in framenums
            ],
            'filetype': 'exr',
            'frameranges': {
                'existing': framenums,
                'existing_ranges': [framenums],
                'existing_ranges_str': '0-19',
                'missing': [],
                'missing_ranges': [],
                'missing_ranges_str': '',
                'overshoot': [],
                'overshoot_ranges': [],
                'overshoot_ranges_str': ''
            },
            'length': 20,
            'name': 'q020.0_s002.0-main-v004-ACEScg-Z',
            'padding': 5,
            'parentdir': ('N:/spermageddon/feature'),
            'path': ('N:/spermageddon/feature/q020.0_s002.0-main-v004-ACEScg-Z.%05d.exr'),
            'path_base': 'q020.0_s002.0-main-v004-ACEScg-Z.%05d.exr',
            'path_full': 'N:/spermageddon/feature/q020.0_s002.0-main-v004-ACEScg-Z.%05d.exr',
            'path_root': ('N:/spermageddon/feature'),
            'size': None,
            'start': 0,
            'stats': {
                'ext': '.exr', 'filename': 'q020.0_s002.0-main-v004-ACEScg-Z', 'stats': []}
        }
