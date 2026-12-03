import argparse
from pathlib import Path
from autodem_utils import aoi_extractor, arcticdem_download, xml_extractor
from dem import prep_dem
import os
import subprocess

def run_aoi_extract(args): 
    my_aoi = aoi_extractor(args.json_file)
    return my_aoi

# Set up Global Parser 
global_parser = argparse.ArgumentParser(
    prog = 'autodem', 
    description = 'Automated DEM Download and prep for MultiRTC',
    formatter_class= argparse.ArgumentDefaultsHelpFormatter
)

global_parser.add_argument(
    "--input_json", 
    required = False, 
    help = "json file accompanying commercial SAR .nitf file"
)

global_parser.add_argument(
    "--input_xml", 
    required = False, 
    help = "xml file accompanying commercial SAR .nitf file "
)

global_parser.add_argument(
    "--dem_type", 
    required = True, 
    help = "can be arcticdem or s1m"
)

global_parser.add_argument(
    "--work_dir", 
    required = True, 
    help = "working directory"
)

args = global_parser.parse_args() 

json_arg = args.input_json 
xml_arg = args.input_xml 

# Type Json Argument
#tja = type(json_arg)

# Type XML Argument
#txa = type(xml_arg)

if json_arg is not None and xml_arg is not None: 
    raise ValueError("input_json and input_xml are mutually exclusive. Cannot include both")

if json_arg is None and xml_arg is None:
    raise ValueError("must define either input_json or input_xml.")

if json_arg is None: 
    my_aoi = xml_extractor(args.input_xml)

    #print('No json arg')
if xml_arg is None: 
    my_aoi = aoi_extractor(args.input_json)
    #print('No xml arg')

#my_aoi = aoi_extractor(args.input_json)
#print(f'my_aoi: {my_aoi}')

out_dir = Path(args.work_dir)
os.chdir(out_dir)
new_folder = out_dir / "dem_tiles"
new_folder.mkdir(parents=True, exist_ok = True)

if args.dem_type == 's1m':
    print('s1m not yet supported')
if args.dem_type == 'arcticdem':
    print('downloading arcticdem')
    arcticdem_download(my_aoi, new_folder)
    no_data_value = -9999

# Once the download is complete, we will merge the outputs 
merged_filename = str(out_dir / "merged_dem.tif")

input_files = list(out_dir.glob("*.tif"))

# If there are no input files, throw an error 
if not input_files: 
    raise FileNotFoundError(f"No .tif files found in {out_dir}")

if len(input_files) == 1: 
    os.rename(input_files[0], merged_filename)

if len(input_files) > 1: 
    merge_command = [
        "gdal_merge.py",
        "-o",
        merged_filename,
        "-n",
        str(no_data_value), 
        "-a_nodata",
        str(no_data_value),
        *[str(tif) for tif in input_files],
    ]

    print('\n Merging input DEM tiles')
    subprocess.run(merge_command, check = True)
    print(f'Merged DEM written to {merged_filename}')

print(f'Making DEM RTC-friendly')
prepped_filename = str(out_dir / "prepped_dem.tif")

print(f'prepping dem')
prep_dem(
    merged_filename, 
    prepped_filename, 
    'WGS84'
)

print(f'MultiRTC-ready DEM written to {prepped_filename}')
# Set up Subparsers 
#subparsers = global_parser.add_subparsers(
#    title = "command", 
#    dest = "command", 
#    required = True, 
#    help = "autodem sub-commands"
#)

# AOI Extractor Subparser 
#aoi = subparsers.add_parser("aoi_extractor", help = "Extract an AOI from a JSON file")
#aoi.add_argument("--json_file", required = True, help = "Absolute path to input file. Must end in .json")

#aoi.set_defaults(func = run_aoi_extract)
#print(f'my aoi: {my_aoi}')

###### Executor ######## 
#args = global_parser.parse_args()
#my_aoi = args.func(args)

#print(f'my aoi: {my_aoi}')

#collections = arcticdem_download(my_aoi, n)