Ready-to-Run Playlist Automation Bundle
=======================================

What this bundle does:
1. Scrapes Pastefy M3U, dlstreams.pk, streameast.cool, and new.thetvapp.plus/tv-live/
2. Combines and deduplicates links into playlist.m3u
3. Uploads/updates a Pastefy paste and prints its /raw URL
4. Includes a GitHub Actions workflow (.github/workflows/update.yml) scheduled daily at 02:00 UTC (with manual Run workflow button)

Quick Start:
1. Unzip this bundle and open a terminal inside the folder.
2. Run: python3 -m pip install requests beautifulsoup4
3. Run: python3 run_all.py
4. Copy the printed https://pastefy.app/<id>/raw URL into ChannelsStore.swift (line 93) in Xcode.
