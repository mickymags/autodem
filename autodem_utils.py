from pystac_client import Client
from pathlib import Path
import json
import requests
import xml.etree.ElementTree as ET
import numpy as np

# Extract AOI from JSON file 
def aoi_extractor(json_file):
    """
    This function is intended for use on a json sidecar file accompanying a 
    commercial SAR NTF file. It is expectted that the coordinates are stored 
    as settings -> aoi -> coordinates 

    Returns a tuple containing (xmin, ymin, xmax, ymax)
    """

    my_path = Path(json_file)

    with open(my_path) as json_data: 
        data = json.load(json_data)
        coords = data["settings"]["aoi"]["coordinates"]
        coords_type = type(coords)

        xmin = coords[0][0][0]
        ymin = coords[0][0][1]
        xmax = coords[0][1][0]
        ymax = coords[0][2][1]

        ret_tuple = (xmin, ymin, xmax, ymax)
        #print(f'ret tuple: {ret_tuple}')
    
    #print(f'ret tuple: {ret_tuple}')
    return ret_tuple

def xml_extractor(xml_file):
    """
    This function allows you to extrac the minimum and maximum latitude and longitude 
    and returns them as a tuple. 

    Returns (xmin, ymin, xmax, ymax)
    """ 
    tree = ET.parse(xml_file)
    root = tree.getroot()

    #tag = root.tag
    #print(f'tag: {tag}')
    uri = root.tag.split("}")[0].strip("{")
    ns = {"s": uri}

    geo = root.find(".//s:GeoData", ns)
    #geo = root.find("GeoData")
    print(geo)

    #for child in geo: 
    #    print(child.tag, child.attrib)
    lons = [] 
    lats = []


    for icp in geo.findall("s:ImageCorners/s:ICP", ns):
        lat = float(icp.find("s:Lat", ns).text)
        lon = float(icp.find("s:Lon", ns).text)
        lons.append(lon)
        lats.append(lat)

    lon_min = np.array(lons).min()
    lon_max = np.array(lons).max()
    lat_min = np.array(lats).min()
    lat_max = np.array(lats).max()

    #print(lon_min)
    #print(lon_max)
    #print(lat_min)
    #print(lat_max)

    ret_tuple = (lon_min, lat_min, lon_max, lat_max)

    return ret_tuple

    #print(f'corners type: {type(corners)}')
    #print(f'corners: {corners}')

def arcticdem_download(aoi, output_dir) -> None:
    """
    Downloads 2m ArcticDEM digital elevation model. Avaiable only for Alaska and the arctic circle. 

    Parameters 
    --- 
    aoi : tup 
        - tuple containing (xmin, ymin, xmax, ymax)
    output_dir : str 
        - string containing absolute path to output directory 

    
    Returns None, but downloaded DEM tiles will be available in specified folder
    """

    catalog = Client.open("https://stac.pgc.umn.edu/api/v1/")
    search = catalog.search(
        collections=["arcticdem-mosaics-v4.1-2m"],
        bbox = [aoi[0], aoi[1], aoi[2], aoi[3]],
    )

    hrefs = []
    for item in search.items(): 
        #print(item.id)
        my_href = item.assets["dem"].href
        hrefs.append(my_href)

    len_hrefs = len(hrefs)

    for k in range(len_hrefs):
        print(f'downloading scene {k+1} of {len_hrefs}')
        j = hrefs[k]
        #print(j)
        split = j.split('/')[-1]
        with requests.get(j, stream = True) as r: 
            r.raise_for_status()
            with open(split, "wb") as f: 
                for chunk in r.iter_content(chunk_size=1 << 20): 
                    f.write(chunk)

    #collections = list(catalog.get_collections())
    #for c in collections:
    #    print(c.id)#"\n", c.id)

    #print(f'collections: {collections}')
    #search = catalog.search(
    #    collections = 
    #)



# Merge and Reproj DEMs
def dem_merge_and_reproj(input_dir, nodata_val, vert_datum, output_file):
    """
    This function is designed to take an input directory containing DEM tiles from either 
    ArcticDEM or USGS S1M and merge them together. 

    Parameters 
    ---
    input_dir : str 
        - string containing absolute path to directory containing DEM files 
    nodata_val : int
        - no data value in DEM files 
    vert_datum : str 
        - string containing
    
    """