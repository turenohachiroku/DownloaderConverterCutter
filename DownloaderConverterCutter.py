import os
import codecs
import queue
import subprocess
import threading
import tkinter
from tkinter import *
from tkinter import ttk
from tkinter import filedialog

window = Tk()
window.title("Downloader/Converter/Cutter")
window_width = 700
window_height = 350
screen_width = window.winfo_screenwidth()
screen_height = window.winfo_screenheight()
z = int((screen_width / 2) - (window_width) / 2)
y = int((screen_height / 2) - (window_height) / 2)
window.geometry("{}x{}+{}+{}".format(window_width, window_height, z, y))

output_queue = queue.Queue()

def collect_output(process):
    decoder = codecs.getincrementaldecoder("utf-8")("replace")
    pending = ""
    try:
        while chunk := process.stdout.read1(4096):
            for char in decoder.decode(chunk):
                if char == "\r":
                    output_queue.put(("progress", pending))
                    pending = ""
                elif char == "\n":
                    output_queue.put(("text", pending + "\n"))
                    pending = ""
                else:
                    pending += char
        pending += decoder.decode(b"", final=True)
        if pending:
            output_queue.put(("text", pending))
    except Exception as error:
        output_queue.put(("text", f"\nOutput read error: {error}\n"))
    finally:
        output_queue.put(("text", f"\n[Process finished with exit code {process.wait()}]\n"))

def run(command):
    try:
        output_queue.put(("text", "\n[Starting command]\n"))
        notebook.select(taboutput)
        process = subprocess.Popen(
            command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )
        threading.Thread(target=collect_output, args=(process,), daemon=True).start()
    except Exception as error:
        output_queue.put(("text", f"Could not start command: {error}\n"))

def convert():
    source, target = entryconv1.get(), entryconv2.get()
    mp3 = conversion_mode.get() == 'mp3'
    options = ' -vn -ar 44100 -ac 2 -ab 128k -f mp3' if mp3 else ' -codec copy'
    suffix = '.mp3' if mp3 else ''
    run(f'ffmpeg -i "{source}"{options} "{target}{suffix}"')

def buttoncut_press():
    source, start, end, target = (entry.get() for entry in (entrycut1, entrycut2, entrycut3, entrycut4))
    run(f'ffmpeg -i "{source}" -ss {start} -to {end} "{target}"')

def buttonconcat_press():
    source, target = entryconcat1.get(), entryconcat2.get()
    run(f'ffmpeg -safe 0 -f concat -i "{source}.txt" -c copy "{target}"')

def download_ytdlp():
    url = entryytdlp.get()
    cookie_arg = {
        'file': '--cookies netscape-cookies.txt ',
        'browser': f'--cookies-from-browser {entrycookies.get()} ',
    }.get(cookie_mode.get(), '')
    subtitle_args = ' --write-sub --sub-lang en --convert-subs srt' if include_subtitles.get() else ''
    run(f'yt-dlp {cookie_arg}--merge-output-format mp4{subtitle_args} {url}')

def buttoncookies_press():
    run(f'node convert-cookies.js "{entrycookies.get()}.txt" > netscape-cookies.txt')

def buttonytdlpupdate_press(): run('yt-dlp --update')
def buttonstreamlinkupdate_press(): run('python -m pip install --upgrade streamlink')

def buttontwtcst_press():
    agent, url, target = entrytwtcst1.get(), entrytwtcst2.get(), entrytwtcst3.get()
    run(f'ffmpeg.exe -protocol_whitelist file,http,https,tcp,tls,crypto -user_agent "{agent}" '
        f'-headers "Origin: https://twitcasting.tv/" -i "{url}" -c copy "{target}.mp4"')

PLAYERS = (
    r'C:\Program Files\VideoLAN\VLC\vlc.exe',
    r'C:\Program Files (x86)\K-Lite Codec Pack\MPC-HC64\mpc-hc64.exe',
    r'C:\Program Files (x86)\K-Lite Codec Pack\MPC-HC\mpc-hc.exe',
)

def streamlink(player=None, download=False):
    url = entrystrlnk2.get()
    if download:
        folder, name = filedialog.askdirectory(), entrystrlnk3.get()
        run(f'streamlink -o "{folder}\\{name}" {url} 1080p')
    else:
        player = filedialog.askopenfilename() if player == 'choose' else player
        run(f'streamlink --player "{player}" {url} 1080p')

def play_streamlink():
    choice = streamlink_player.get()
    streamlink('choose' if choice == 'choose' else PLAYERS[int(choice)])

def buttonstrlnk5_press(): streamlink(download=True)

def buttonfanbox1_press():
    run(f'fanbox-dl --sessid {entryfanbox1.get()} --save-dir ./content --creator {entryfanbox2.get()} --all')
def make_tabs(notebook, labels):
    tabs = [Frame(notebook, padx=10, pady=10, bg="#696969") for _ in labels]
    for tab, label in zip(tabs, labels):
        notebook.add(tab, text=label)
    return tabs

def make_frames(parent, count):
    frames = [Frame(parent, bg="#696969") for _ in range(count)]
    for frame in frames:
        frame.pack(anchor=W)
    return frames

notebook = ttk.Notebook(window)
tabconv, tabcut, tabconcat, tabytdlp, tabtwtcst, tabstrlnk, tabfanbox, info, taboutput = make_tabs(
    notebook, ("converter", "cutter", "concatenate", "yt-dlp", "twitcasting", "streamlink", "fanbox-dl", "information", "output"))
notebook.pack(expand=True, fill="both")

frameconv1, frameconv2, frameconv3, frameconv4, frameconv5, frameconv6 = make_frames(tabconv, 6)
framecut1, framecut2, framecut3, framecut4, framecut5 = make_frames(tabcut, 5)
frameconcat1, frameconcat2, frameconcat3, frameconcat4 = make_frames(tabconcat, 4)
frameytdlp1, frameytdlp2, frameytdlp3, frameytdlp5, frameytdlp6, frameytdlp7 = make_frames(tabytdlp, 6)
frametwtcst1, frametwtcst2, frametwtcst3, frametwtcst4 = make_frames(tabtwtcst, 4)
framestrlnk2, framestrlnk3, framestrlnk4, framestrlnk8, framestrlnk7, framestrlnk9 = make_frames(tabstrlnk, 6)
framefanbox1, framefanbox2, framefanbox3 = make_frames(tabfanbox, 3)

BG = "#696969"
FG = "#000000"
LABEL_FONT = ("gothic", 13)
CONTROL_FONT = ("gothic", 12)

def add_label(parent, text):
    Label(parent, text=text, font=LABEL_FONT, bg=BG, fg=FG).pack(side=RIGHT)

def add_entry(parent, label):
    add_label(parent, label)
    entry = Entry(parent, width=20, font=CONTROL_FONT, bg=BG, fg=FG)
    entry.pack(side=LEFT)
    return entry

def add_button(parent, text, command):
    Button(parent, text=text, command=command, font=CONTROL_FONT, width=19,
           bg=BG, fg=FG, activebackground=BG, activeforeground=FG).pack(side=LEFT)

def add_radio(parent, text, variable, value):
    Radiobutton(parent, text=text, variable=variable, value=value,
                font=CONTROL_FONT, bg=BG, fg=FG, selectcolor="#FFFFFF",
                activebackground=BG).pack(side=LEFT)

def add_checkbutton(parent, text, variable):
    Checkbutton(parent, text=text, variable=variable,
                font=CONTROL_FONT, bg=BG, fg=FG, selectcolor="#FFFFFF",
                activebackground=BG).pack(side=LEFT)
entryconv1 = add_entry(frameconv1, "Input File(with extention)")
entryconv2 = add_entry(frameconv2, "Output File(with extention)")
entrycut1 = add_entry(framecut1, "Input File(with extention)")
entrycut2 = add_entry(framecut2, "Start Time(in format hh:mm:ss, or hh:mm:ss:ms)")
entrycut3 = add_entry(framecut3, "End Time(in format hh:mm:ss, or hh:mm:ss:ms)")
entrycut4 = add_entry(framecut4, "Output File(with extention)")
entryconcat1 = add_entry(frameconcat1, "Input File List(txt)")
add_label(frameconcat2, "example line for the list (file 'filename.extension' )")
entryconcat2 = add_entry(frameconcat3, "Output File(with extention)")
entryytdlp = add_entry(frameytdlp1, "Video link")
entrycookies = add_entry(frameytdlp5, "Browser name / Input File(cookies copied to a .txt file)")
entrytwtcst1 = add_entry(frametwtcst1, "User_Agent")
entrytwtcst2 = add_entry(frametwtcst2, "Link")
entrytwtcst3 = add_entry(frametwtcst3, "Output file name")
entrystrlnk2 = add_entry(framestrlnk2, "Video Link")
entrystrlnk3 = add_entry(framestrlnk8, "Download file name(with extention)")
entryfanbox1 = add_entry(framefanbox1, "Session ID")
entryfanbox2 = add_entry(framefanbox2, "Creator ID")
conversion_mode = StringVar(value="video")
add_radio(frameconv3, "Video to Video", conversion_mode, "video")
add_radio(frameconv3, "Video to MP3", conversion_mode, "mp3")
add_button(frameconv4, "Convert", convert)
add_button(framecut5, "Cut", buttoncut_press)
add_button(frameconcat4, "Concatenate", buttonconcat_press)

cookie_mode = StringVar(value="none")
for text, value in (("No cookies", "none"), ("Cookie file", "file"), ("Browser cookies", "browser")):
    add_radio(frameytdlp2, text, cookie_mode, value)
include_subtitles = BooleanVar(value=False)
add_checkbutton(frameytdlp2, "Download English subtitles", include_subtitles)
add_button(frameytdlp3, "Download", download_ytdlp)
add_label(frameytdlp6, "Convert Cookies(convert-cookies.js required)")
add_button(frameytdlp6, "Convert", buttoncookies_press)
add_button(frameytdlp7, "Update yt-dlp", buttonytdlpupdate_press)
add_button(frametwtcst4, "Download", buttontwtcst_press)

streamlink_player = StringVar(value="0")
for text, value in (("VLC", "0"), ("MPC-64bit", "1"), ("MPC-32bit", "2"), ("Different Player", "choose")):
    add_radio(framestrlnk3, text, streamlink_player, value)
add_button(framestrlnk4, "Play", play_streamlink)
add_button(framestrlnk9, "Update streamlink", buttonstreamlinkupdate_press)
add_label(framestrlnk7, "Download Video/Stream while it's live")
add_button(framestrlnk7, "Download", buttonstrlnk5_press)
add_label(framefanbox3, "All works of mentioned creator")
add_button(framefanbox3, "Download", buttonfanbox1_press)
textinfo = Text(info,font=("gothic",12),bg="#696969",fg="#000000")
scrollbarinfo = Scrollbar(info, command=textinfo.yview, bg="#696969")
scrollbarinfo.pack(side=RIGHT, fill=Y)
textinfo.pack(side=LEFT, fill=BOTH, expand=True)
textinfo.config(yscrollcommand=scrollbarinfo.set)

def clear_output():
    output_text.config(state=NORMAL)
    output_text.delete("1.0", END)
    output_text.config(state=DISABLED)

output_controls = Frame(taboutput, bg=BG)
output_controls.pack(fill=X)
Button(output_controls, text="Clear", command=clear_output,
       font=CONTROL_FONT, bg=BG, fg=FG).pack(side=RIGHT)
output_body = Frame(taboutput, bg=BG)
output_body.pack(fill=BOTH, expand=True)
output_text = Text(output_body, font=CONTROL_FONT, bg=BG, fg=FG, wrap="none")
output_scrollbar = Scrollbar(output_body, command=output_text.yview, bg=BG)
output_scrollbar.pack(side=RIGHT, fill=Y)
output_text.pack(side=LEFT, fill=BOTH, expand=True)
output_text.config(yscrollcommand=output_scrollbar.set, state=DISABLED)

def drain_output():
    events = []
    while True:
        try:
            events.append(output_queue.get_nowait())
        except queue.Empty:
            break
    if events:
        output_text.config(state=NORMAL)
        for kind, content in events:
            if kind == "progress":
                line_start = output_text.index("end-1c linestart")
                output_text.delete(line_start, "end-1c")
            output_text.insert("end-1c", content)
        output_text.see(END)
        output_text.config(state=DISABLED)
    window.after(100, drain_output)

window.after(100, drain_output)

infotext = r"""DOWNLOADER / CONVERTER / CUTTER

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
"""
textinfo.insert(tkinter.INSERT, infotext)
textinfo.config(state=DISABLED)

window.minsize(window_width, window_height)
window.resizable(True, True)
window.mainloop()
