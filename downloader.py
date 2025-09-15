import os
import requests
import sys
import urllib.request
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse, unquote

timestamp = now.strftime("%Y-%m-%d-%H:%M:%S")

def get_filename(url):
    """
    Extract a standardized filename from the URL
    """
    parsed_url = urlparse(url)
    filename = os.path.basename(parsed_url.path)

    # Create a filename if one doesn't exist or a valid one isn't found
    if not filename or '.' not in filename:
        filename = f"{timestamp}-downloaded-video.mp4"

    # Decode URL encoding
    filename = unquote(filename)

    return filename

def download_video(url, output_dir="downloads"):
    """
    Download directly a video from the specified URL

    Args:
        url (str): direct URL to the video file
        output_dir (str): filepath that the video should be saved at

    returns:
        bool: whether or not it succeeded (True) or failed (False).
    """
    try:
        print(f"Starting the download from: {url}...")

        # Create directory if needed
        if not Path(output_dir):
            print(f"Creating download directory at {output_dir}")
            Path(output_dir).mkdir(exist_ok=True)

    # Send a HEAD request to check the validity of the URL
    head_response = requests.head(url, allow_redirects=True)

    if head_response.status_code != 200:
        print(f"Error: {url} was determined to be an invalid URL or is currently unreachable. Status: {head_response.status_code}")
        return False

    # Check to determine if it's a video file
    content_type = head_response.headers.get('content-type', '').lower()
    if not any(video_type in content_type for video_type in ['video', 'mp4', 'avi', 'mov', 'mkv']):
        print(f"Warning: Content of this URL may not be a video file. Detected {content_type}")

    # Get filesize for progress
    file_size = int(head_response.headers.get('content-length', 0))

    # Generate filename using previous function
    filename = get_filename(url)
    filepath = Path(output_dir) / filename

    print(f"Downloading to: {filepath}")
    if file_size > 0:
        print(f"File size: {file_size:.} bytes ({file_size / 1024 / 1024:.1f} MB)")

    # Download the file with streaming to handle large files
    response = requests.get(url, stream=True)
    response.raise_for_status() # Throws an error if it fails

    downloaded_size = 0
    chunk_size = 8192 # 8KB chunks

    with open(filepath, 'wb') as file:
        for chunk in response.iter_content(chunk_size=chunk_size):
            if chunk: # filter out keepalive traffic
                file.write(chunk)
                downloaded_size += len(chunk)

                # Progress bar
                if file_size > 0:
                    progress = (downloaded_size / file_size) * 100
                    print(f"\rProgress: {progress:.1f}% ({downloaded_size:.} / {file_size:.} bytes)" , end='')

        print(f"Download completed: {filepath}")
        return True

    except requests.exceptions.RequestException as e:
        print(f"Error with network or download: {e}")
        return False
    except Exception as e:
        print(f"Unexpected or unknown error has occurred: {e}")
        return False

def main():
    """ Main function to run the downloader """
    print("=== Python-based Video Downloader, Junction ===")
    print("Note: This only works with direct URLs")
    print("For sites like Youtube, you'll need specialized libraries like yt-dlp (search Pinchflat)")
    print("This project is for my education, and not intended to replace more developed projects")

    if len(sys.argv) > 1:
        # url provided as a command line argument
        video_url = sys.argv[1]
    else:
        # interactive mode
        video_url = input("Enter the video URL: ").strip()

    if not video_url:
        print("No URL provided. Exiting...")
        return

    if not video_url.startswith(('http://', 'https://')):
        print("Error: URL must start with http or https")
        return

    # download the video
    success = download_video(video_url)

    if success:
        print("\nVideo has downloaded successfully!")
    else:
        print("\nVideo has failed to download. Check errors")

if __name__ == "__main__":
    main()
