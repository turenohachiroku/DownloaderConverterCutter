GETTING STARTED
This app runs command-line tools. Install the programs you need and make sure
Windows can find them through PATH, or place them beside the app.
Use the mouse wheel or drag the scrollbar to read this guide.

Required for the main features:
  FFmpeg       https://ffmpeg.org/download.html
  yt-dlp       https://github.com/yt-dlp/yt-dlp
  Streamlink   https://streamlink.github.io/

Optional tools:
  fanbox-dl    https://github.com/hareku/fanbox-dl
  VLC          https://www.videolan.org/vlc/
  MPC-HC       https://codecguide.com/download_k-lite_codec_pack_mega.htm
  Cookie converter script:
               https://raw.githubusercontent.com/dandv/convert-chrome-cookies-to-netscape-format/master/convert-cookies.js

CONVERTER
Enter the input and output filenames, including their extensions. Choose a mode:
  Video to Video copies the existing audio/video streams without re-encoding.
  Video to MP3 extracts audio as 44.1 kHz stereo MP3 at 128 kb/s. Enter the
  output name without an extension; the app adds .mp3.
Click Convert to start.

CUTTER
Enter the input and output filenames, then the clip start and end times. Use
HH:MM:SS format (for example, 00:01:30). Click Cut to run FFmpeg.

CONCATENATE
Create a text file listing the media files to join, one per line:
  file 'first-video.mp4'
  file 'second-video.mp4'
Enter the list filename without .txt, then enter the output filename with its
extension and click Concatenate. Keep the list and media files in the app's
working folder, or use paths in the list file.

YT-DLP
Paste a video, playlist, or supported-site URL. Choose a cookie option:
  No cookies      Download without browser cookies.
  Cookie file     Use netscape-cookies.txt in the app's working folder.
  Browser cookies Enter a browser name in the field below and let yt-dlp read it.
Optionally select Download English subtitles to request English subtitles and
convert them to SRT. Click Download to start. Downloads are merged to MP4 when
possible.

To create netscape-cookies.txt with the Convert button:
  1. Put convert-cookies.js beside this app.
  2. In Chrome, sign in to the site, press F12, then open Application > Storage
     > Cookies and select the site.
  3. Copy the cookie table into a text file in the app's working folder.
  4. Enter that filename without .txt in the Browser name / Input File field.
  5. Click Convert. The app writes netscape-cookies.txt for the Cookie file
     option.

Update yt-dlp runs yt-dlp's built-in updater.

STREAMLINK
Paste a live-stream URL and choose a player. VLC and the two MPC options use
their default installation paths. Different Player opens a file picker for a
player executable. Click Play to open the stream in the selected player.

For a live download, enter an output filename with its extension, then click
Download and choose a folder. The app requests the 1080p stream when available.
YouTube support is for live streams; replays and protected videos may not work.

Update streamlink runs python -m pip install --upgrade streamlink. This updates
the Streamlink package for the Python found by Windows. If you use a separate
Windows installer or portable copy, update that installation separately.

TWITCASTING
Enter a User-Agent, the stream URL, and an output name. The app saves the output
as MP4. To find the User-Agent, search the web for "What is my User-Agent".
To find a playlist URL, open the stream page in Chrome, press F12, open Console,
and run:
  let a=[];for(let _ of JSON.parse(document.querySelector("video")["dataset"]["moviePlaylist"])[2])a.push(_.source?.url);console.log(a.join("\n"))

FANBOX-DL
Enter the creator ID in the Creator ID field and, optionally, your FANBOXSESSID
session cookie in Session ID. Without a valid session ID, fanbox-dl can only
download public posts. The creator ID is the name in an address such as
https://creator-name.fanbox.cc/.
Click Download to fetch all works from that creator.
