import os
import shutil


def generate_toctree(subfolder, output_file):
    toctree_entries = []
    for root, dirs, files in os.walk(subfolder):
        for file in files:
            if file.endswith(".md"):
                # Skip files in folders containing 'trash' or 'work'
                if 'trash' in root or 'work' in root:
                    continue
                relative_path = os.path.relpath(
                    os.path.join(root, file), start=os.path.dirname(output_file)
                )
                toctree_entries.append(relative_path.replace("\\", "/"))

    with open(output_file, 'w') as f:
        f.write("""Nice New Docs
===========================================================

Newer docs of varying quality

* Some is hand written and known to be correct
* Some is ChatGpt with lots of manual editing
* Some is just ChatGPT spewing out the usual endless stream of words.
  At first glance it looks correct, but no guarantees

.. toctree::
   :maxdepth: 4
   :caption: Random Shit:

""")
        for entry in toctree_entries:
            f.write(f"   {entry}\n")

def copy_and_rename_md_files(source_folder, target_folder):
    parent_folder = os.path.abspath(os.path.join(source_folder, "../../"))
    md_files = []

    for subfolder in ['packages', 'qshot']:
        subfolder_path = os.path.join(parent_folder, subfolder)

        # Walk through all levels in the hierarchy
        for root, dirs, files in os.walk(subfolder_path):
            print(root, dirs)
            for file in files:
                if file.endswith(".md") and 'trash' not in root and 'work' not in root:
                    parent_name = os.path.basename(os.path.dirname(root))
                    grandparent_name = os.path.basename(os.path.dirname(os.path.dirname(root)))

                    # Determine the prefix for the copied file
                    prefix = parent_name
                    if parent_name in ('docs', '_docs'):
                        prefix = grandparent_name

                    # Remove '-doc' or '-doc-' from the filename
                    new_filename = file.replace('-doc-', '-').replace('-doc', '')
                    new_filename = f"{prefix}-{new_filename}"

                    # Copy the file to target_folder with the new name
                    target_path = os.path.join(target_folder, new_filename)
                    shutil.copyfile(os.path.join(root, file), target_path)
                    md_files.append((os.path.join(root, file), target_path))

    return md_files


if __name__ == "__main__":
    target_folder = os.path.dirname(__file__)

    copy_and_rename_md_files(target_folder, target_folder)
    generate_toctree(target_folder, "index.rst")