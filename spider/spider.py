import os
import sys
import requests
from bs4 import BeautifulSoup as BS
from urllib.parse import urljoin
from urllib.parse import urlparse

visited = set()
options = {

    "recursive": False,
    "depth": 5,
    "path": "./data/"

}

MAX_IMAGES_PER_LINK = 50
MAX_LINKS = 50
PURPLE = "\033[35m"
GREEN = "\033[32m"
RESET = "\033[0m"


def fatal_error( msg ):
    
    print( f"Error: {msg}" )
    sys.exit( 1 )


def get_html_from_url( url, headers ):

    try:
        response = requests.get( url, headers=headers )
        print( f"Code: {response.status_code}\n")
        if ( response.status_code == 403 ):
            return None
        elif ( response.status_code != 200 ):
            return None
    
    except requests.exceptions.RequestException:
        print( f"Error: invalid URL or inaccesible site [{url}]" )
        return None

    return response.text


def download_image( url, headers, img_url ):

    full_url = urljoin( url, img_url )
    img_name = img_url.split( '/' )[ -1 ]
    img_response = requests.get( full_url, headers=headers )            
    
    path = options[ "path" ] + img_name
    
    try:
        with open( path, "wb" ) as f:
            print( f"{GREEN}Downloading an image from the site {url}c{RESET}" )
            f.write( img_response.content )

    except OSError as e:
        fatal_error( f"invalid option -p, requires a valid path, {e}.\nExample: ./data/" )


def find_image( soup, url, headers ):
    
    print( f"{GREEN}Looking for img tags on the site ...{RESET}" )
    count_images = 0
    img_tags = soup.find_all( 'img' )
    for img in img_tags:
        img_url = img.get( 'src' )
        if not img_url:
            continue
        
        allowed_extension = ( ".jpg", ".jpeg", ".png", "gif", ".bmp" )
        if not img_url.lower().endswith( allowed_extension ):
            continue
        
        if img_url:
            download_image( url, headers, img_url )
            count_images += 1
            if count_images >= MAX_IMAGES_PER_LINK:
                break


def get_next_html( soup, url, headers, count_depth ):

    print( f"Start to getting links from the site {url}" )
    count_links = 0
    
    if options[ "recursive" ] == True:
        links = soup.find_all( 'a' )
        for link in links:
            href = link.get('href')
            if href and urlparse( href ).scheme in ( 'http', 'https' ) and href != url:
                count_links += 1
                if count_links >= MAX_LINKS:
                    break
                parse_html( href, headers, count_depth + 1 )
    

def continue_recursivity( count_depth ):
    
    if options[ "recursive" ] == False:
        return False
    if count_depth >= options[ "depth" ]:
        return False
    
    return True


def parse_html( url, headers, count_depth ):

    global visited
    if url in visited:
        return
    visited.add( url )

    if count_depth != 0:
        print( f"Found a valid link" )

    print( f"{PURPLE}depth is{RESET} {count_depth} {PURPLE}site is{RESET} {url}" )
    
    html = get_html_from_url(  url, headers )
    if html == None:
        return 

    soup = BS( html, "html.parser" )
    find_image( soup, url, headers )

    if continue_recursivity( count_depth ):
        get_next_html( soup, url, headers, count_depth )


def set_headers():
   
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                      '(KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'
    }

    return headers


def set_options( args ):
    
    global options

    for i, arg in enumerate( args ):
        
        if arg == "-r":
            options[ "recursive" ] = True
        elif arg == "-l":
            if i + 1 >= len( args ) or not args[ i + 1 ].isdigit() or int(args[ i + 1 ]) < 1 or int(args[ i + 1 ]) > 10:
                fatal_error( f"invalid option -l, requires a valid depth (1-10)" )
            options[ "depth" ] = int(args[ i + 1 ])
        elif arg == "-p":
            if i + 1 >= len( args ) or len(args[ i + 1 ]) == 0 or args[ i + 1 ][ -1 ] != '/':
                fatal_error( f"invalid option -p, requires a valid path.\nExample: ./data/" )
            options[ "path" ] = args[ i + 1 ]


def create_dir_for_images():
   
    os.makedirs( options[ "path" ], exist_ok=True )


def get_args( argv ):
    
    args = argv[ 1: ]
    if len( args ) < 1:
        fatal_error( f"give an URL" )

    if len( args ) > 6:
        fatal_error( f"too much arguments\nExample: spider.py -r -l -p URL" )

    if args[ -1 ][ 0 ] == '-':
        fatal_error( f"last argument must be an URL" )

    return args


def main():

    try:
        args = get_args( sys.argv )
        set_options( args )
        headers = set_headers()
        create_dir_for_images()
        parse_html( args[ -1 ], headers, 0 )

    except Exception as e:
        fatal_error( f"{e}" )


if __name__=="__main__":
    main()