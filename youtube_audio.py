#!/usr/bin/env python3
"""Save the audio of a YouTube video as an MP3 (or WAV) for Note catcher.

Only use it for your own videos, or ones you have permission to use: YouTube's terms
generally don't allow downloading without permission.

Set up once (Terminal, needs Homebrew from https://brew.sh):
    brew install yt-dlp ffmpeg deno
Run:
    python3 ~/Downloads/youtube_audio.py                     (it asks for the link)
    python3 ~/Downloads/youtube_audio.py "LINK" --wav        (WAV instead of MP3)
    python3 ~/Downloads/youtube_audio.py "LINK" --start 0:30 --end 1:45   (just a section)
The file is saved in Downloads/YouTube Audio. Then open Note catcher and choose that file.
"""
import argparse, re, shutil, subprocess, sys
from pathlib import Path
from urllib.parse import urlparse

HOSTS = ("youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com", "youtu.be")


def clean_link(text):
    text = text.strip().strip('"').strip("'")
    if not re.match(r"^https?://", text):
        text = "https://" + text
    host = (urlparse(text).hostname or "").lower()
    if host not in HOSTS:
        sys.exit("That doesn't look like a YouTube link: " + text)
    return text


def seconds(t):
    if t is None:
        return None
    if not re.fullmatch(r"\d+(:\d{1,2}){0,2}", t):
        sys.exit("Times look like 1:45 or 0:01:45, not: " + t)
    s = 0
    for part in t.split(":"):
        s = s * 60 + int(part)
    return s


def main():
    ap = argparse.ArgumentParser(description="Save the audio of a YouTube video for Note catcher.")
    ap.add_argument("link", nargs="?", help="the YouTube link (asked for if left out)")
    ap.add_argument("--wav", action="store_true", help="save as WAV instead of MP3")
    ap.add_argument("--start", help="start of the part to keep, e.g. 0:30")
    ap.add_argument("--end", help="end of the part to keep, e.g. 1:45")
    ap.add_argument("--out", type=Path, default=Path.home() / "Downloads" / "YouTube Audio", help="folder to save in")
    args = ap.parse_args()

    if not shutil.which("yt-dlp") or not shutil.which("ffmpeg"):
        sys.exit("First install the tools once, in Terminal:\n    brew install yt-dlp ffmpeg deno")
    link = clean_link(args.link or input("Paste the YouTube link: "))
    a, b = seconds(args.start), seconds(args.end)
    if a is not None and b is not None and b <= a:
        sys.exit("The end time must be after the start time.")

    args.out.mkdir(parents=True, exist_ok=True)
    command = ["yt-dlp", "--no-playlist", "-x", "--audio-format", "wav" if args.wav else "mp3",
               "--audio-quality", "0", "-o", str(args.out / "%(title)s.%(ext)s")]
    if a is not None or b is not None:
        command += ["--download-sections", "*{}-{}".format(a or 0, b if b is not None else "inf"), "--force-keyframes-at-cuts"]
    command.append(link)
    print("Saving the audio to", args.out, "...")
    if subprocess.run(command).returncode != 0:
        sys.exit("\nThe download failed. YouTube changes often, so first try:  brew upgrade yt-dlp")
    print("\nDone. Saved in:", args.out, "\nNow open Note catcher and choose the file.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        sys.exit("\nStopped.")
