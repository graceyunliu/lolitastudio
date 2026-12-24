---
library_setting: any
---

# Song bank (Grace's music source folder, measured once)

**Production chat:** See `kb/audio.md` for source and edit lookup. Run `python3 ~/lolitagc/quick/audio.py song` for a compact list, then check the selected entries below. A words map is approximate. Check recording-specific timing before captioning.

**Who uses it, when.** Music video projects and wordless fights and showcases, not dialogue projects. Showrunner and Creative director at **source**: shortlist 2 or 3 songs by feeling, length and world (a lyric MV locks one song here) and copy the chosen song's lines into the project's `source/song-brief.md`. Editor at **edit**: lock the song after the rough cut by lining up the song's loudest stretch with the cut's payoff and its quiet breaks with the cut's held shots, then fit both ways in small amounts (`craft/editing.md`; Cut tab matcher: AGE-462). Never re-measure a song listed here: its numbers are in `songs-data.json` (tempo, beats, loudness every second, sections, lyric timing).

**Adding a song.** Drop it into `~/lolitagc/music source/` and say "new song in music source"; only that file is measured and added here, and a chat then writes its words map (Studio only measures). For the times, open the artist's own YouTube upload and read its transcript (Grace, Dec 24): first check the video is the same length as our file, then write the meaning in our words, never the lyrics. The transcript mishears words, so check it against the sense (match by `sha1` in `songs-data.json`). Studio will do this on its own after AGE-462.

**Background music (BGM, Dec 24).** Files starting with `BGM` are free instrumentals to sit under a scene, labelled by story job: journey, time passing, opening loss, secret, discovery, unease, doubt, loss, memory, crisis, turning point, fight with stakes, climax, aftermath, sacrifice. Find them with `python3 ~/lolitagc/quick/audio.py bgm loss`. They may be used in dialogue films. The labels were written without listening; fix them when an edit proves them wrong. Read each entry's Rights line before posting.

**How it was measured.** Dec 11 2026, librosa 0.11. Tempo can read double or 1.5 times off; where a project brief measured it, the brief wins. Sections are automatic (timbre and harmony changes), loudness is dB per second. Feel and fit lines come from the title, the measurements and the projects that used it: confirm by ear. **Words map (Grace, Dec 23: the words matter as much as the beat):** every single song says who is speaking to whom, the feeling, and what each part means with its time, in our own words. Use it with the lifts to choose the stretch. Times come from a speech tool, within about 2 s: check by ear. Long mixes are not mapped. Rights: post with the platform's official sound; these files are guide tracks.


## AFTER DARK chill phonk mix (NEMI)

- **File:** `music source/A F T E R D A R K _ 深夜ドライブ _ CHILL PHONK MIX _  [phonk_wave_nightdrive] NEMI.mp3` · sha1 `d98c4b6d357167c5` · 60:00
- **Kind:** 1 h chill phonk mix, many tracks. **Fits:** night drives, moody modern, a cool character showcase (from the title and the shape; confirm by ear).
- **Used in:** nordic-mv5.
- **Long mix:** 26 track starts found (quiet gaps): 0:00, 2:35, 4:48, 8:06, 10:46, 13:48, 16:34, 18:38, 21:42, 25:15, 28:47, 31:44, 32:05, 34:46, 35:08 …. Pick a track, then measure only that track.

## Day Bien

- **File:** `music source/Day Bien.mp3` · sha1 `fcb263a7843d2a3e` · 3:34.6 · about 129.2 BPM (measured; check)
- **Kind:** upbeat track, 129 BPM. **Fits:** fast montage, a chase, showcases (from the title and the shape; confirm by ear).
- **Used in:** nordic-mv7.
- **Shape:** 0:00 to 1:13.6 (-9.8 dB); 1:13.6 to 1:41.3 (-6.5 dB); 1:41.3 to 1:58 (-8.3 dB); 1:58 to 2:40.4 (-6.7 dB); 2:40.4 to 2:49.5 (-8 dB); 2:49.5 to 2:55.2 (-6.7 dB); 2:55.2 to 3:12.1 (-8.5 dB); 3:12.1 to 3:27 (-6.7 dB); 3:27 to 3:34.6 (-44.6 dB)
- **Loudest 6 s:** 1:33 to 1:39. **Biggest rise (a drop):** 0:45 (+2 dB over 2 s). **Quiet breaks:** 3:27 to 3:32
- **Starting sections** (peak about 70% in, starting on a section change): 15 s 2:41 to 2:56; 30 s 1:15 to 1:45; 40 s 1:13 to 1:53.
- **Voice:** no clear sung lines detected (instrumental, or vocals buried in the mix).
- **Words map:** no words clear enough to map.

## Keep Your Eyes On Me (Traditional Chinese x Modern Trap, Xianxia Power Theme)

- **File:** `music source/Keep Your Eyes On Me _ Traditional Chinese x Modern Trap _ Xianxia Power Theme..mp3` · sha1 `f8ca88464c2f8785` · 2:03.4 · about 107.7 BPM (measured; check)
- **Kind:** trap with Chinese plucked strings; instrumental hook. **Fits:** 仙侠 power, showcases, fights, a hero entrance (from the title and the shape; confirm by ear).
- **Used in:** nordic-mv1 (brief: section 0:13 to 0:53, build to a near-silent breath 21.6 to 23.1, the drop at 23.19, full energy after; about 92 BPM by the brief).
- **Shape:** 0:00 to 0:35.8 (-16.4 dB); 0:35.8 to 1:13.5 (-9.6 dB); 1:13.5 to 1:22.7 (-11.8 dB); 1:22.7 to 1:42.5 (-9.8 dB); 1:42.5 to 2:03.4 (-12 dB)
- **Loudest 6 s:** 1:25 to 1:31. **Biggest rise (a drop):** 1:43 (+6.5 dB over 2 s). **Quiet breaks:** 0:04 to 0:07, 0:09 to 0:11, 0:13 to 0:14, 0:16 to 0:17, 0:22 to 0:23, 1:41 to 1:43
- **Starting sections** (peak about 70% in, starting on a section change): 15 s 0:36 to 0:51; 30 s 1:22 to 1:52; 40 s 1:14 to 1:54.
- **Voice:** no clear sung lines detected (instrumental, or vocals buried in the mix).
- **Words map:** instrumental, no sung words found.

## Luz Roja (Slowed)

- **File:** `music source/Luz Roja (Slowed).mp3` · sha1 `c01d65c383c9a862` · 2:01.2 · about 112.3 BPM (measured; check)
- **Kind:** slowed Latin / phonk-style track. **Fits:** dark, sultry, a villain or a night chase (from the title and the shape; confirm by ear).
- **Used in:** nordic-mv4.
- **Shape:** 0:00 to 0:15.9 (-16.9 dB); 0:15.9 to 0:48.6 (-12.2 dB); 0:48.6 to 1:07.3 (-17.4 dB); 1:07.3 to 1:57.1 (-13.2 dB); 1:57.1 to 2:01.2 (-28 dB)
- **Loudest 6 s:** 0:19 to 0:25. **Biggest rise (a drop):** 0:16 (+4.5 dB over 2 s). **Quiet breaks:** 0:50 to 0:51, 1:57 to 1:59
- **Starting sections** (peak about 70% in, starting on a section change): 15 s 0:17 to 0:32; 30 s 0:16 to 0:46; 40 s 0:48 to 1:28.
- **Voice:** no clear sung lines detected (instrumental, or vocals buried in the mix).
- **Words map** (meaning in our words, not the lyrics): voice: one of two people in a dangerous attraction (Spanish). Feeling: tense, seductive. **Best story stretch:** 0:30 to 0:52; words are rough, check.
  - 0:00 to 0:16: burning without touching; rivals pulled together
  - 0:30 to 0:54: you play with my gravity and take my peace
  - 0:54 to 1:15: let go of fear, say nothing

## The Cure / one last time

- **File:** `music source/The cure one last time.mp3` · sha1 `e72e3f0e2633fd5f` · 2:07.9 · about 143.6 BPM (measured; check)
- **Kind:** vocal pop, steady drive. **Fits:** a farewell, a last meeting, a montage (from the title and the shape; confirm by ear).
- **Used in:** nordic-mv3 or nordic-mv8 (titles one last time and The Cure).
- **Shape:** 0:00.5 to 0:42.5 (-12.5 dB); 0:42.5 to 1:38.5 (-8.1 dB); 1:38.5 to 2:06 (-8.6 dB); 2:06 to 2:07.9 (-8 dB)
- **Loudest 6 s:** 0:40 to 0:46. **Biggest rise (a drop):** 1:39 (+2.5 dB over 2 s). **Quiet breaks:** none
- **Starting sections** (peak about 70% in, starting on a section change): 15 s 0:01 to 0:16; 30 s 0:01 to 0:31; 40 s 0:01 to 0:41.
- **Voice:** en vocals detected; sung spans start at 0:04 (automatic, approximate).
- **Words map** (meaning in our words, not the lyrics): voice: first a healer to a lover, then an ex who lost them. Feeling: care, then regret. **Best story stretch:** 0:29 to 1:00: the promise to heal turns into admitting failure.
  - 0:00 to 0:29: The Cure, sped up: all my care, let me in
  - 0:29 to 0:42: the healing promise
  - 0:42 to 0:56: switches to One Last Time: admits lying and failing the other
  - 0:56 to 1:09: someone else can give more
  - 1:09 to 1:25: asks for one last night before letting go
  - 1:53 to 2:06: another voice, words unclear

## Winter Flower (Younha feat. RM)

- **File:** `music source/Younha Winter Flower Feat.RM of BTS Lyrics 윤하 Winter Flower 가사 Color Coded Lyrics Han Rom Eng.mp3` · sha1 `588907142512c2f0` · 4:21.9 · about 95.7 BPM (measured; check)
- **Kind:** Korean ballad with a rap verse. **Fits:** winter, snow, sacrifice, a slow build to a big chorus (from the title and the shape; confirm by ear).
- **Used in:** aurora-lake first song (kept as _backup-winter-flower; the project now uses You're My Shelter).
- **Shape:** 0:00 to 0:10.7 (-23.2 dB); 0:10.7 to 0:48.2 (-9.5 dB); 0:48.2 to 1:11 (-6.6 dB); 1:11 to 1:12.5 (-9 dB); 1:12.5 to 1:33.1 (-9.3 dB); 1:33.1 to 1:53 (-5.6 dB); 1:53 to 2:08.2 (-8.5 dB); 2:08.2 to 3:35.7 (-6.9 dB); 3:35.7 to 3:41.2 (-37.8 dB); 3:41.2 to 4:21.9 (-11.9 dB)
- **Loudest 6 s:** 3:04 to 3:10. **Biggest rise (a drop):** 3:41 (+26.5 dB over 2 s). **Quiet breaks:** 0:04 to 0:05, 1:12 to 1:13, 2:39 to 2:40, 3:37 to 3:44
- **Starting sections** (peak about 70% in, starting on a section change): 15 s 1:33 to 1:48; 30 s 1:11 to 1:41; 40 s 1:10 to 1:50.
- **Voice:** ko vocals detected; sung spans start at 1:17.5, 1:20.3, 1:22.8, 1:25.3, 1:27.7, 1:30.1, 1:32.5, 1:35, 1:37.3, 1:39.2, 1:40.3, 1:43, 1:45.6, 1:47.8 … (automatic, approximate).
- **Words map** (meaning in our words, not the lyrics): voice: someone to a person living through their winter. Feeling: sorrow that turns into shelter. **Best story stretch:** 2:39 to 3:11, or 0:40 to 1:08.
  - 0:00 to 0:10: asks them to hold on (English)
  - 0:10 to 0:30: cold wind, footprints; searching for why we were born to meet (Korean)
  - 0:30 to 0:44: frozen tears and thrown-away dreams; is this the season's end? (Korean)
  - 0:44 to 1:10: chorus: hold on, I'll take the pain and stay beside you (mostly English)
  - 1:12 to 1:32: rap: why this winter; a red flower born from winter's blood (Korean)
  - 1:32 to 1:53: rap: life is a paradox; I'll bloom because of you (mostly Korean)
  - 1:53 to 2:07: a sun behind the clouds; where does waiting end? (Korean)
  - 2:07 to 2:30: chorus again (English)
  - 2:39 to 2:47: becomes a winter flower and a dancing star (Korean)
  - 2:47 to 3:12: last promise to stay by your side (English)

## 知我

- **File:** `music source/知我.mp3` · sha1 `f25dafc3f8f71294` · 4:52 · about 83.4 BPM (measured; check)
- **Kind:** 国风 ballad, Chinese vocals. **Fits:** 古风 romance, 虐恋, a slow story MV, first sight (from the title and the shape; confirm by ear).
- **Used in:** nordic-mv2.
- **Shape:** 0:00 to 0:10.8 (-31.5 dB); 0:10.8 to 0:34.3 (-9.6 dB); 0:34.3 to 0:55.7 (-15.1 dB); 0:55.7 to 2:03.4 (-8.4 dB); 2:03.4 to 2:05 (-8 dB); 2:05 to 3:27.2 (-8.1 dB); 3:27.2 to 3:47.5 (-14.1 dB); 3:47.5 to 4:12.9 (-7.5 dB); 4:12.9 to 4:49 (-7.9 dB); 4:49 to 4:52 (-27.3 dB)
- **Loudest 6 s:** 4:43 to 4:49. **Biggest rise (a drop):** 0:11 (+7.5 dB over 2 s). **Quiet breaks:** 0:03 to 0:12, 0:44 to 0:46, 0:48 to 0:49, 0:51 to 0:52, 3:32 to 3:33, 3:41 to 3:42, 3:44 to 3:45
- **Starting sections** (peak about 70% in, starting on a section change): 15 s 4:14 to 4:29; 30 s 3:48 to 4:18; 40 s 3:48 to 4:28.
- **Voice:** zh vocals detected; sung spans start at 0:39.3, 0:44.3, 0:50.3 (automatic, approximate).
- **Words map** (meaning in our words, not the lyrics): voice: someone to the one friend who truly understands them (Chinese). Feeling: wide, wistful, loyal. **Best story stretch:** 1:14 to 1:42; words are rough, check.
  - 0:30 to 1:00: rivers, stars and mountains; few people answer
  - 1:00 to 1:14: asks old friends who really knows me
  - 1:14 to 1:40: meetings come and go; what we feel is real
  - 2:05 to 2:40: wine, partings, promises for another year
  - 2:40 to 3:50: the bond holds under a vast sky

## Chinese Drama Music with Vocals: Wuxia and Xianxia OST mix (Sound Of Jade), 2 h

- **File:** `music source/🌙 Chinese Drama Music with Vocals — Wuxia & Xianxia OST Mix  Pursuit of Jade Ambience · 2H - Sound Of Jade.mp3` · sha1 `4298862c78686a8d` · 117:10.5
- **Kind:** 2 h 仙侠 / 武侠 OST mix with vocals. **Fits:** 仙侠 / 武侠 atmosphere, background score, mood pieces (from the title and the shape; confirm by ear).
- **Used in:** none yet.
- **Long mix:** 33 track starts found (quiet gaps): 0:00, 3:11, 3:33, 11:31, 19:42, 23:16, 26:49, 30:10, 33:28, 41:38, 45:14, 48:49, 52:08, 55:24, 58:45 …. Pick a track, then measure only that track.

## 中國玄幻風純音樂: 走進仙俠的世界 (BGM mix), 1 h

- **File:** `music source/【BGM】中國玄幻風純音樂 走進仙俠的世界.mp3` · sha1 `d7846ca62fa8254d` · 62:58 (music ends at 59:55; the last 3 min are silence)
- **Kind:** 1 h instrumental 玄幻 / 仙侠 BGM mix, no vocals by the title. **Fits:** 仙侠 world openings, background score, mood pieces, wordless showcases (from the title and the shape; confirm by ear).
- **Used in:** none yet.
- **Long mix:** 30 track starts found (quiet gaps, clean: every track ends in a short silence): 0:00, 1:45, 5:07, 6:26, 7:57, 9:37, 11:09, 13:14, 15:06, 17:11, 19:28, 21:10, 23:32, 25:06, 27:52, 30:01, 31:45, 35:07, 36:26, 37:57, 39:38, 41:10, 43:15, 45:06, 47:11, 49:28, 51:11, 53:32, 55:06, 57:53. Tracks run about 1.5 to 3.5 min. Pick a track, then measure only that track.

## 好听的古风DJ TOP10 (古风 DJ remix mix), 36 min

- **File:** `music source/好听的古风DJ，TOP10 “不怕古风没人追 就怕古风带DJ”.mp3` · sha1 `ecde07403e055594` · 35:45.4
- **Kind:** 10 古风 songs as DJ remixes, crossfaded, with vocals. **Fits:** beat-driven 古风 edits, fast showcases, power ups, a cast lineup, a fight cut on the pulse (from the title and the shape; confirm by ear).
- **Used in:** none yet.
- **Long mix:** 9 track starts found, with a first-guess tempo each: 0:00 (about 129.2 BPM); 2:15 (about 129.2 BPM); 7:27 (about 117.5 BPM); 10:03 (about 129.2 BPM); 13:18 (about 129.2 BPM); 21:12 (about 143.6 BPM); 26:05 (about 117.5 BPM); 29:55 (about 143.6 BPM); 33:16 (about 123.0 BPM). The title says 10, so one change is hidden inside a crossfade (likely in the 5:05 to 13:18 stretch, or 2:15 to 7:27, which run long). Pick a track, then measure only that track. Sung tracks: copy only the sung-span times, never the words.


## One Last Time × 珊瑚海 (Hạ Kiện / Jian remix, TikTok version)

- **File:** `music source/Vietsub One Last Time ×珊瑚海 Remix Tiktok Ver Hạ Kiện Jian Remix Ariana Grande Tiktok song.mp3` · sha1 `40578e2be258c865` · 3:26.8 · about 143.6 BPM (measured; may read double, check by ear)
- **Kind:** TikTok DJ remix of Ariana Grande's One Last Time blended with 珊瑚海, English vocals. **Fits:** a farewell or last stand, 虐恋, a tender beat that breaks into a drop (from the title and the shape; confirm by ear).
- **Used in:** proposed for the joined Winter fantasy video (Dec 18).
- **Shape:** 0:00 to 0:11.7 (-18.5 dB); 0:11.7 to 0:39.7 (-15.6 dB); 0:39.7 to 0:52.4 (-10.3 dB); 0:52.4 to 1:59 (-9.7 dB); 1:59 to 2:04.1 (-13.6 dB); 2:04.1 to 2:18.2 (-15.6 dB, the breakdown); 2:18.2 to 3:11.3 (-8.7 dB, the drop); 3:11.3 to 3:18.9 (-10.7 dB); 3:18.9 to 3:26.8 (-23.8 dB)
- **Loudest 6 s:** 2:28 to 2:34. **Biggest rise (a drop):** 2:19 (+10 dB over 2 s). **Quiet breaks:** 0:04 to 0:05.
- **Starting sections:** 15 s 2:18 to 2:33; 30 s 2:43 to 3:13; 40 s 0:39 to 1:19. For about 55 s with a quiet start: 2:16.5 to 3:11 (breakdown, then the drop at 2:18.2, ends on the section change).
- **Voice:** en vocals (not measured by line).
- **Words map** (meaning in our words, not the lyrics): voice: someone who failed a lover, asking for a last goodbye. Feeling: regret, longing. **Best story stretch:** 0:39 to 0:59.
  - 0:00 to 0:26: confession: I failed you and should have fought harder
  - 0:26 to 0:39: another gives you everything I couldn't
  - 0:39 to 1:06: chorus: one last time together, then I'll let you go
  - 1:06 to 1:32: asks for a last night in each other's arms (Chinese song mixed in, words unclear)
  - 1:32 to 1:59: chorus again
  - 2:02 to 2:18: the confession returns, quiet
  - 2:18 to 3:10: the chorus over the drop

## QUEEN ENERGY: Dark Feminine playlist, 31 min

- **File:** `music source/QUEEN ENERGY 👑 Dark Feminine Playlist Everybody Is Obsessed With You.mp3` · sha1 `870d0adab052c1e4` · 30:34.5
- **Kind:** dark feminine pop playlist, several tracks. **Fits:** a villainess or queen showcase, a confident heroine, modern dark romance (from the title and the shape; confirm by ear).
- **Used in:** none yet. Grace, Dec 18: the 18:38 track (about 152 BPM) fits her 女侠 videos.
- **Long mix:** 10 track starts found (quiet gaps), first-guess tempo each: 0:00 (about 95.7); 6:29.6 (95.7); 9:14.4 (95.7); 9:57.8 (95.7); 10:57.9 (95.7); 12:24.8 (117.5); 15:07.1 (129.2); 18:38.1 (152.0); 21:29.8 (129.2); 27:35.5 (129.2). The first stretch (0:00 to 6:29) is long, so a change is likely hidden in a crossfade there. Pick a track, then measure only that track.

## 抖音热门古风歌曲 DJ 串烧 (12 songs), 45 min

- **File:** `music source/抖音热门古风歌曲DJ串烧《精卫》《青衣》《探故知》《游京》《西楼别序》《落了白》《知我》《鸳鸯戏》《清明上河图》《关山酒》《游山恋》《若梦》.mp3` · sha1 `0a592b740ea066b5` · 44:59.7
- **Kind:** continuous 古风 DJ medley, 12 songs by the title (精卫, 青衣, 探故知, 游京, 西楼别序, 落了白, 知我, 鸳鸯戏, 清明上河图, 关山酒, 游山恋, 若梦), Chinese vocals, about 129 BPM throughout. **Fits:** beat-driven 古风 edits, fast showcases, a fight on the pulse (from the title and the shape; confirm by ear).
- **Used in:** the Nordic hunt fight MV (Dec 18): 28:03 to 28:33, drop at 9.6 s, three loud waves at 10, 18.5 and 24.5 s. **Problem found Dec 20 (Grace heard two tracks midway):** 28:03 is one of the song-change dips listed below; from about 28:11 two songs in clashing keys (F and F sharp at nearly equal strength) play over each other to the end of the window. Before using a window from this medley, check it sits inside one song (chroma: no two keys a semitone apart both strong). Clean 30 s windows checked Dec 20 (one key, F minor, 129 BPM throughout, drop lined up with the hunt cut's 9.6 s): 13:30.7 to 14:00.7 (drop +10 dB) and 11:40.5 to 12:10.5 (drop +7 dB). 31:22 is also one song (F) but its drop is at 7.5 s.
- **Long mix:** no silent gaps (beat-matched); 12 songs at about 3:45 each. Loudness dips that may mark changes: 4:47, 6:47, 9:25, 11:24, 13:15, 15:03, 18:36, 24:23, 26:10, 28:03, 31:18, 35:51, 38:11, 40:48, 42:21. Pick a song by ear, then measure only that song. 知我 is also in the bank as its own file.

## Overboard (Justin Bieber feat. Jessica Jarrell)

- **File:** `music source/Justin Bieber Overboard Lyrics ft.Jessica Jarrell.mp3` · sha1 `40657a66a2926a97` · 4:10.5 · about 117.5 BPM (measured; may read double, check by ear)
- **Kind:** English pop ballad, a boy and girl duet. **Fits:** a two-voice love story, one saving the other, tender couple moments; his and her lines can map to his and her shots (from the title and the shape; confirm by ear).
- **Used in:** none yet (added Dec 20).
- **Shape:** 0:00 to 0:05.2 (-26.6 dB); 0:05.2 to 0:11 (-24.7 dB); 0:11 to 0:21.7 (-17.9 dB); 0:21.7 to 0:58.8 (-13.9 dB); 0:58.8 to 1:29.3 (-12.1 dB); 1:29.3 to 1:39.1 (-17.0 dB); 1:39.1 to 3:08.5 (-12.1 dB); 3:08.5 to 3:19 (-16.8 dB); 3:19 to 4:03.4 (-10.5 dB); 4:03.4 to 4:10.5 (-23.7 dB)
- **Loudest 6 s:** 3:39 to 3:45. **Biggest rise:** 0:11 (+11 dB over 2 s). **Quiet breaks:** 0:03 to 0:11 (the soft intro).
- **Starting sections:** 15 s 3:38 to 3:53; 30 s 3:34 to 4:04; 40 s 3:21 to 4:01.
- **Voice:** en vocals, male and female (not measured by line).
- **Words map** (meaning in our words, not the lyrics): voice: two lovers mid-fight, a duet. Feeling: pleading, sinking. **Best story stretch:** 1:00 to 1:36.
  - 0:20 to 0:43: their love is a rough sea; the other won't talk
  - 0:43 to 0:57: too much to give up on
  - 0:57 to 1:38: chorus: I'm in the water, pull me out, you're my rescuer
  - 1:39 to 2:00: she: I thought I was doing my part
  - 2:00 to 2:46: chorus
  - 2:47 to 3:07: you take and don't give, but I still love you
  - 3:20 to 4:10: last cry for rescue

## Snowman (Sia)

- **File:** `music source/Sia Snowman Official Video.mp3` · sha1 `2f6709ccfc2029e9` · 2:52.3 · about 69.8 BPM (reads low; likely double, check by ear). The file opens with about 6 s of near silence (video intro): start the song after it.
- **Kind:** English winter love song, slow and warm. **Fits:** a winter couple, snow and melting, wanting to stay together through the cold: the Nordic film (the prince and Snow) on YouTube Shorts; seasonal posts before Christmas (from the title and the shape; confirm by ear).
- **Used in:** none yet (added Dec 20).
- **Shape:** 0:00 to 0:06.7 (-62.5 dB); 0:06.7 to 0:12.6 (-26.7 dB); 0:12.6 to 1:28 (-12.2 dB); 1:28 to 1:53.3 (-12.2 dB); 1:53.3 to 2:43.5 (-11.7 dB); 2:43.5 to 2:52.3 (-48.8 dB)
- **Loudest 6 s:** 0:51 to 0:57. **Biggest rise:** 0:07 (+19 dB over 2 s). **Quiet breaks:** 0:05 to 0:09, 0:10 to 0:12, 1:26 to 1:27, 2:43 to 2:48.
- **Starting sections:** 15 s 0:52 to 1:07; 30 s 1:56 to 2:26; 40 s 1:57 to 2:37.
- **Voice:** en vocals (not measured by line).
- **Words map** (meaning in our words, not the lyrics): voice: someone to a snowman lover who could melt. Feeling: sweet on top, fear of loss underneath. **Best story stretch:** 0:38 to 1:08.
  - 0:10 to 0:37: don't cry, because tears would melt you
  - 0:37 to 0:54: I'm never leaving; you are home in every season
  - 0:54 to 1:18: run to the cold together and hide from the sun
  - 1:28 to 1:55: don't fear the sun; without you, who will hold me?
  - 1:56 to 2:37: the vow and the escape again

## Ordinary (Alex Warren)

- **File:** `music source/Alex Warren Ordinary Official Video.mp3` · sha1 `cc5b44bd37a33b25` · 3:07 · about 112 BPM (measured; check)
- **Kind:** English pop love song, a slow verse that breaks into a big chorus. **Fits:** a love that feels bigger than ordinary life, one saving the other, a power moment for a couple (from the title and the shape; confirm by ear).
- **Used in:** 知我 footage re-cut (mv2-ordinary-v1, Dec 22): window 0:18.1 to 0:44.7, the near-silent breath at 0:33 sits under the turn and the chorus lands at 0:34.8 on her raised arm.
- **Shape:** 0:00 to 0:35 (-18.3 dB); 0:35 to 1:09 (-10.5 dB); 1:09 to 1:30 (-14.6 dB); 1:30 to 2:26 (-9.4 dB); 2:26 to 2:43 (-15.3 dB); 2:43 to 2:55 (-9 dB); 2:55 to 3:07 (-31.8 dB)
- **Loudest 6 s:** 2:49 to 2:55. **Biggest rise:** 0:02 (+10 dB over 2 s). **Quiet breaks:** 0:00 to 0:08, 3:01 to 3:07. A 1 s near-silent breath at 0:33, just before the first chorus (too short for the quiet-break list; used as the held beat in the 知我 re-cut).
- **Starting sections** (loudest stretch of that length): 15 s 2:45 to 3:00; 30 s 1:52 to 2:22; 40 s 1:45 to 2:25.
- **Voice:** English vocals; first sung line about 0:08, lines through the verse at 0:11, 0:14, 0:17, 0:20, 0:24, 0:26, 0:32, then the chorus from 0:35 (automatic, approximate; the speech tool loses the lines once the full band comes in, so listen past 0:40).
- **Measured:** Studio music bank method (measure_entry v2, Dec 22), so the numbers match every other song here.
- **Words map** (meaning in our words, not the lyrics): voice: a man in awe of his lover. Feeling: worship, devotion to the grave. **Best story stretch:** 0:27 to 1:00.
  - 0:00 to 0:26: faith is thin around them, time is short, but love makes plain days art
  - 0:27 to 0:46: her presence lifts life above the everyday
  - 0:46 to 1:04: love as something holy; even angels envy it
  - 1:08 to 1:28: she gives and takes his breath; he prays to her
  - 1:33 to 2:16: chorus: devotion until death
  - 2:16 to 2:30: before her, the world had no colour
  - 2:30 to 3:07: chorus, full

## Glimpse of Us (Joji)

- **File:** `music source/Joji Glimpse of Us.mp3` · sha1 `2159cafa504dbda0` · 3:53.5 · tempo reads 161.5 (likely double; check by ear)
- **Kind:** English piano ballad, sad and soft, grows into a fuller second half. **Fits:** longing, loving someone you can't have, a farewell, memories (from the title and the shape; confirm by ear).
- **Used in:** 知我 footage test (mv2-glimpse-v1, Dec 22): window 1:16.9 to 1:43.5, the break at 1:28 to 1:32 under the turn, lift at 1:33.6.
- **Shape:** 0:00 to 0:17 (-31.4 dB); 0:17 to 0:43 (-22.7 dB); 0:43 to 0:59 (-22.6 dB); 0:59 to 1:26 (-16.6 dB); 1:26 to 1:38 (-21.7 dB); 1:38 to 2:04 (-17.4 dB); 2:04 to 2:16 (-20.8 dB); 2:16 to 3:34 (-12.8 dB); 3:34 to 3:54 (-43.5 dB)
- **Loudest 6 s:** 2:54 to 3:00. **Biggest rise:** 0:02 (+13 dB over 2 s). **Quiet breaks:** 0:03 to 0:18, 0:40 to 0:43, 0:51 to 0:59, 1:31 to 1:34, 3:34 to 3:54
- **Starting sections** (loudest stretch of that length): 15 s 2:54 to 3:09; 30 s 2:43 to 3:13; 40 s 2:44 to 3:24.
- **Voice:** English vocals over piano; first sung line about 0:18 to 0:23 (automatic, approximate; the speech tool misses most later lines in this mix, so listen).
- **Measured:** Studio music bank method (measure_entry v2, Dec 22), so the numbers match every other song here.
- **Words map** (meaning in our words, not the lyrics): voice: someone in a new relationship, still in love with the old one. Feeling: quiet guilt, longing. **Best story stretch:** 0:50 to 1:23.
  - 0:18 to 0:34: the new person is kind and lifts every weight
  - 0:34 to 0:50: if she's perfect, why isn't it right?
  - 0:50 to 0:58: you are still on my mind
  - 0:58 to 1:23: looks into her eyes and sees the old love; pretends to have moved on
  - 1:33 to 1:48: does he make you happy the way I did?
  - 1:48 to 2:06: hopes you'll look at him and see me
  - 2:06 to 2:40: chorus again
  - 2:58 to 3:34: chorus, fullest

## Infinity (Jaymes Young)

- **File:** `music source/Jaymes Young Infinity Visualizer.mp3` · sha1 `c93ceec11d45a8de` · 3:57.8 · about 123 BPM (measured; check)
- **Kind:** English pop love song, steady and even, few dynamic changes. **Fits:** devotion, forever love, a calm couple montage (from the title and the shape; confirm by ear).
- **Used in:** 知我 footage tests (mv2-infinity-v1 and v2, Dec 22), and the Infinity remix B with the sea battle (Grace's pick, Dec 22): from 3:08.6, the hit at 3:09.1 on her water column. The beat measures 122.0 BPM across 3:00 to 3:20 (0.492 s); cutting at 123 drifts 0.2 s late over 22 s.
- **Shape:** 0:00 to 1:18 (-13.1 dB); 1:18 to 1:30 (-16 dB); 1:30 to 3:09 (-12.8 dB); 3:09 to 3:40 (-11.9 dB); 3:40 to 3:58 (-34.9 dB)
- **Loudest 6 s:** 1:33 to 1:39. **Biggest rise:** 3:09 (+6.5 dB over 2 s). **Quiet breaks:** 3:41 to 3:58
- **Starting sections** (loudest stretch of that length): 15 s 0:32 to 0:47; 30 s 3:09 to 3:39; 40 s 1:33 to 2:13.
- **Voice:** English vocals by the title and the shape; the speech tool found no clear lines in this mix (vocals sit inside the band), so listen.
- **Measured:** Studio music bank method (measure_entry v2, Dec 22), so the numbers match every other song here.
- **Words map** (meaning in our words, not the lyrics): voice: a man swearing endless love. Feeling: obsessive, fated. **Best story stretch:** 1:18 to 1:52 for the story; 3:08 for the drop.
  - 0:15 to 0:32: this love will never die and no one can touch it
  - 0:32 to 0:45: mad for her, will make it last forever
  - 0:46 to 1:01: chorus: love without end
  - 1:18 to 1:33: his soul aches for hers and always has
  - 1:33 to 1:48: she makes him believe in fate; he'd be her sacrifice
  - 1:49 to 2:04: chorus
  - 2:24 to 2:50: a place where time is frozen; chosen for each other; one crown for two
  - 2:52 to 3:57: chorus, biggest

## It's You (Sezairi)

- **File:** `music source/Sezairi It s You Official Music Video.mp3` · sha1 `d8971941b5bc9afe` · 4:13.6 · about 136 BPM (measured; check)
- **Kind:** English pop ballad, soft and warm, steady through the middle; tempo reads 136 BPM, likely double (about 68; check by ear). **Fits:** a quiet confession, choosing one person, a tender couple montage (from the title and the shape; confirm by ear).
- **Used in:** none yet (added Dec 22).
- **Shape:** 0:00 to 0:12 (-47.4 dB); 0:12 to 0:33 (-23.8 dB); 0:33 to 0:50 (-20.9 dB); 0:50 to 3:16 (-18.1 dB); 3:16 to 3:28 (-26.8 dB); 3:28 to 4:02 (-17.8 dB); 4:02 to 4:14 (-55.1 dB)
- **Loudest 6 s:** 3:29 to 3:35. **Biggest rise:** 0:03 (+55 dB over 2 s). **Quiet breaks:** 0:00 to 0:13, 3:18 to 3:21, 4:03 to 4:14
- **Starting sections** (loudest stretch of that length): 15 s 2:36 to 2:51; 30 s 3:29 to 3:59; 40 s 2:14 to 2:54.
- **Biggest lift for a cut:** 3:18 to 3:21 is a near-silent break, then the song comes back +17 dB at 3:21 into its loudest stretch (3:29 to 3:35): a held beat, then the release. A 26 s window from about 3:04 puts the break at 14 s and the lift at 17 s. Other lifts: 0:13 (+13 dB, the band enters), 0:24 (+10 dB), 3:30 (+10 dB).
- **Voice:** English vocals; the speech tool found only a few lines (about 0:55, 1:43, 1:52), so most of the singing sits inside the mix: listen.
- **Measured:** Studio music bank method (measure_entry v2, Dec 22), plus lifts, breaths and voice lines.
- **Words map** (meaning in our words, not the lyrics): voice: a man to the woman who said yes. Feeling: warm, settled, grateful. **Best story stretch:** 0:54 to 1:29.
  - 0:13 to 0:23: under the moonlight, amazed by her
  - 0:23 to 0:36: sorry for past hurt; she is his now
  - 0:36 to 0:53: she made him who he is; he'll treasure her
  - 0:54 to 1:30: chorus: she is his life and his beginning
  - 1:34 to 1:53: can't believe she said yes
  - 1:53 to 2:17: chooses her every day
  - 2:18 to 2:57: chorus
  - 3:01 to 3:19: will never give up on her
  - 3:21 to 4:05: chorus, last

## Love Is Gone, acoustic (SLANDER ft. Dylan Matthew)

- **File:** `music source/SLANDER Love Is Gone ft.Dylan Matthew Acoustic.mp3` · sha1 `ff7bc17ebc58d512` · 2:58.3 · about 143.6 BPM (measured; check)
- **Kind:** English acoustic ballad, guitar and voice, sad; tempo reads 143.6 BPM (check by ear). **Fits:** loss, a farewell, regret, someone left behind (from the title and the shape; confirm by ear).
- **Used in:** none yet (added Dec 22).
- **Shape:** 0:00 to 0:15 (-34.3 dB); 0:15 to 0:55 (-18.2 dB); 0:55 to 1:12 (-25.7 dB); 1:12 to 1:30 (-19.3 dB); 1:30 to 1:51 (-15.1 dB); 1:51 to 2:18 (-12.4 dB); 2:18 to 2:30 (-20 dB); 2:30 to 2:47 (-23.8 dB); 2:47 to 2:59 (-58.8 dB)
- **Loudest 6 s:** 2:08 to 2:14. **Biggest rise:** 0:15 (+15.5 dB over 2 s). **Quiet breaks:** 0:00 to 0:14, 2:50 to 2:59
- **Starting sections** (loudest stretch of that length): 15 s 1:59 to 2:14; 30 s 1:47 to 2:17; 40 s 1:36 to 2:16.
- **Biggest lift for a cut:** the song drops to a soft stretch 0:55 to 1:12, then comes back +19 dB at 1:10 and builds to its loudest at 2:08 to 2:14. Other lifts: 0:15 (+17 dB, the voice enters), 2:21 and 2:36 (+13 dB). Short breaths at 0:57, 1:04, 1:07 and 2:33 to 2:34.
- **Voice:** English vocals from about 0:15, lines at about 0:22, 0:28, 0:39, 0:44, 0:48, 0:56, 0:59, 1:02, 1:07, 1:13, 1:16, 1:21, 1:30 (automatic, approximate; listen past 1:30).
- **Measured:** Studio music bank method (measure_entry v2, Dec 22), plus lifts, breaths and voice lines.
- **Words map** (meaning in our words, not the lyrics): voice: someone begging a lover not to leave. Feeling: desperate, breaking. **Best story stretch:** 0:55 to 1:25.
  - 0:00 to 0:34: stay tonight, remind me what we were
  - 0:34 to 0:55: needs them near; is turned away; begs
  - 0:55 to 1:09: sorry, don't go, though he knows it's over
  - 1:09 to 1:25: can't breathe; don't say the love is gone
  - 1:50 to 2:14: the plea again
  - 2:14 to 2:58: refuses to hear that it's over

## It's You (Ali Gatie)

- **File:** `music source/Ali Gatie It s You Official Music Video.mp3` · sha1 `2ff17f8ad157d68b` · 3:40.1 · about 95.7 BPM (measured; check)
- **Kind:** English R&B love song, steady and even, no long silences; about 96 BPM (check by ear). **Fits:** devotion, a slow couple montage, an even-paced story with no single big turn (from the title and the shape; confirm by ear).
- **Used in:** none yet (added Dec 22).
- **Shape:** 0:00 to 0:18 (-20.4 dB); 0:18 to 1:18 (-15.4 dB); 1:18 to 1:42 (-11.1 dB); 1:42 to 1:59 (-9.4 dB); 1:59 to 2:18 (-13.8 dB); 2:18 to 2:38 (-10.2 dB); 2:38 to 2:57 (-15.3 dB); 2:57 to 3:40 (-12.2 dB)
- **Loudest 6 s:** 3:06 to 3:12. **Biggest rise:** 0:34 (+7 dB over 2 s).
- **Starting sections** (loudest stretch of that length): 15 s 2:59 to 3:14; 30 s 2:58 to 3:28; 40 s 1:18 to 1:58.
- **Biggest lift for a cut:** a short breath at 2:39, then +10 dB at 2:41 into the last stretch (loudest 3:06 to 3:12). Other lifts: 0:35 (+7 dB), 1:41 (+7 dB), 2:54 (+6 dB). Few big lifts, so it suits even pacing more than a cut built on one turn.
- **Voice:** English vocals from about 0:18, lines at about 0:23, 0:26, 0:28, 0:32, 0:38, 0:41, 0:49, 0:51, 0:54, 0:56, 0:59, 1:00, 1:05 (automatic, approximate; listen past 1:10).
- **Measured:** Studio music bank method (measure_entry v2, Dec 22), plus lifts, breaths and voice lines.
- **Words map** (meaning in our words, not the lyrics): voice: someone hurt before, to a new love. Feeling: fragile hope. **Best story stretch:** 0:30 to 1:03.
  - 0:00 to 0:30: if I ever love again it will be you
  - 0:30 to 0:38: many people, none like you
  - 0:38 to 1:03: begs not to be broken again
  - 1:03 to 1:18: still hurting and scared, but willing to try for you
  - 1:18 to 1:57: the hope and the plea again
  - 1:58 to 2:17: bad at choosing; don't let the past repeat
  - 2:17 to 2:37: plain wanting
  - 2:37 to 3:25: the hope and the plea, last time

## Dusk Till Dawn (ZAYN ft. Sia)

- **File:** `music source/ZAYN Dusk Till Dawn ft.Sia.mp3` · sha1 `37b9c52bf1d23bb8` · 3:14.5 · about 89.1 BPM (measured; check)
- **Kind:** English pop power ballad, a duet: quiet verse, then a huge chorus; the beat fits 90.0 BPM. **Fits:** staying with someone through the worst night, a rescue, a last stand for two, a held beat then a big release (from the title and the shape; confirm by ear).
- **Used in:** none yet (added Dec 22).
- **Shape:** 0:00 to 0:12 (-24.5 dB); 0:12 to 0:48 (-22.4 dB); 0:48 to 1:18 (-15.9 dB); 1:18 to 1:30 (-22.5 dB); 1:30 to 2:34 (-17.9 dB); 2:34 to 3:03 (-14.2 dB); 3:03 to 3:15 (-24.3 dB)
- **Loudest 6 s:** 2:48 to 2:54. **Biggest rise:** 0:47 (+14 dB over 2 s). **Quiet breaks:** 3:11 to 3:15
- **Starting sections** (loudest stretch of that length): 15 s 2:47 to 3:02; 30 s 2:34 to 3:04; 40 s 2:23 to 3:03.
- **Biggest lift for a cut:** the verse sits at -22 dB to 0:47, with short breaths at 0:42 and 0:45, then the chorus lands +18 dB at 0:47 and stays up to 1:18: the strongest quiet-then-drop in the bank. A 26 s window from about 0:36 puts the breath at 9 s and the drop at 11 s. Second chorus lift +14 dB at 1:26 after the dip 1:18 to 1:30 (breaths at 1:19, 1:22, 1:24). Last chorus 2:34 to 3:03 is the loudest stretch.
- **Voice:** English vocals; sung lines not timed (the speech tool is unreliable on full mixes): listen.
- **Measured:** Studio music bank method (measure_entry v2, Dec 22), plus lifts, breaths and a beat fit.
- **Words map** (meaning in our words, not the lyrics): voice: two lovers to each other, a duet. Feeling: intimate, then fierce protection. **Best story stretch:** 0:36 to 1:06.
  - 0:02 to 0:24: no pretending; can you feel this too?
  - 0:24 to 0:45: wants closeness for one night
  - 0:46 to 1:10: chorus: you'll never be alone; I'll hold you when it goes wrong
  - 1:16 to 1:42: running wild together through danger
  - 1:42 to 2:02: the wish for closeness again
  - 2:03 to 2:35: chorus
  - 2:35 to 3:10: last chorus, loudest

## Get You The Moon (Kina ft. Snow)

- **File:** `music source/Kina Get You The Moon feat.Snow Official Video.mp3` · sha1 `b5f963266617b3ff` · 3:09.4 · about 117.5 BPM (measured; check)
- **Kind:** English lo-fi ballad, very soft and intimate, sad and tender; tempo reads about 118 BPM but the beat is loose (check by ear; cut by phrase, not by beat). **Fits:** devotion to someone who saved you, a quiet aftermath, healing, a slow tender montage (from the title and the shape; confirm by ear).
- **Used in:** none yet (added Dec 22).
- **Shape:** 0:00 to 0:16 (-46.1 dB); 0:16 to 0:53 (-32.4 dB); 0:53 to 1:25 (-28.1 dB); 1:25 to 1:55 (-19.2 dB); 1:55 to 2:17 (-31 dB); 2:17 to 2:29 (-36.4 dB); 2:29 to 2:45 (-20.6 dB); 2:45 to 2:58 (-18.3 dB); 2:58 to 3:10 (-83.2 dB)
- **Loudest 6 s:** 1:26 to 1:32. **Biggest rise:** 0:03 (+56 dB over 2 s). **Quiet breaks:** 0:00 to 0:05, 0:25 to 0:28, 0:42 to 0:45, 2:25 to 2:29, 3:00 to 3:10
- **Starting sections** (loudest stretch of that length): 15 s 1:41 to 1:56; 30 s 1:25 to 1:55; 40 s 1:16 to 1:56.
- **Biggest lift for a cut:** the song moves in big steps: near-silent intro to 0:16, a first lift at 0:29 (+26 dB), the full section 1:25 to 1:55 arriving +32 dB at 1:26 (loudest 1:26 to 1:32), a long hush 1:55 to 2:29 with a near-silent break at 2:25 to 2:29, then back +33 dB at 2:30. Many short breaths between phrases. The whole track is quiet (most of it under -28 dB), so it suits a still, close piece and needs little under it.
- **Voice:** English vocals; sung lines not timed (the speech tool is unreliable on full mixes): listen.
- **Measured:** Studio music bank method (measure_entry v2, Dec 22), plus lifts, breaths and a beat fit.
- **Words map** (meaning in our words, not the lyrics): voice: someone saved by another person. Feeling: grateful, fragile, would die for them. **Best story stretch:** 0:53 to 1:23.
  - 0:15 to 0:53: you gave comfort, love and laughter when I was losing
  - 0:53 to 1:08: you are why I'm still holding on
  - 1:08 to 1:23: would bring you the moon, and give my life for yours
  - 1:24 to 1:56: the same vow again
  - 1:56 to 2:27: only 'you are', fading
  - 2:28 to 3:05: the vow, last time

## Thank God (Kane Brown and Katelyn Brown)

- **File:** `music source/Kane Brown Katelyn Brown Thank God Official Music Video.mp3` · sha1 `3acd3b94bcca0436` · 2:55.9 · about 99.4 BPM (measured; check)
- **Kind:** English country love duet, warm and steady, his and her voices; the beat fits 100.0 BPM very evenly. **Fits:** gratitude for a partner, a happy couple montage, the sweet scenes, his and her lines mapped to his and her shots (from the title and the shape; confirm by ear).
- **Used in:** none yet (added Dec 22).
- **Shape:** 0:00 to 0:12 (-23.9 dB); 0:12 to 0:39 (-16.3 dB); 0:39 to 0:58 (-13.3 dB); 0:58 to 1:27 (-14.3 dB); 1:27 to 1:53 (-12 dB); 1:53 to 2:05 (-16.9 dB); 2:05 to 2:44 (-11.9 dB); 2:44 to 2:56 (-38.6 dB)
- **Loudest 6 s:** 2:20 to 2:26. **Biggest rise:** 0:02 (+9.5 dB over 2 s). **Quiet breaks:** 2:52 to 2:56
- **Starting sections** (loudest stretch of that length): 15 s 2:10 to 2:25; 30 s 2:14 to 2:44; 40 s 2:05 to 2:45.
- **Biggest lift for a cut:** even all the way (-12 to -16 dB), no big drop. Small lifts at 0:35 (+8 dB), 1:23 (+11 dB, after a breath at 1:21) and 2:06 (+11 dB, after a breath at 2:04) into the loudest stretch 2:05 to 2:44. Suits an evenly paced sweet cut on the beat more than a cut built on one turn.
- **Voice:** English vocals; sung lines not timed (the speech tool is unreliable on full mixes): listen.
- **Measured:** Studio music bank method (measure_entry v2, Dec 22), plus lifts, breaths and a beat fit.
- **Words map** (meaning in our words, not the lyrics): voice: a married couple to each other, a duet. Feeling: joyful, faithful. **Best story stretch:** 0:38 to 1:06.
  - 0:08 to 0:24: he was lost and she brought him back and forgave him
  - 0:24 to 0:38: amazed he was saved by her
  - 0:38 to 1:06: chorus: grateful to wake beside you, loved when undeserved
  - 1:08 to 1:26: she: he changed my heart and my name
  - 1:26 to 1:53: chorus
  - 1:55 to 2:50: chorus, last. Strong Christian wording throughout

## Top trending songs on YouTube Shorts, November 2026 (compilation, 8.5 min)

- **File:** `music source/Top Trending Songs On Youtube Shorts NOVEMBER 2026.mp3` · sha1 `146502329e543606` · 8:33
- **Kind:** a run of trending Shorts sounds, crossfaded with no gaps. **Fits:** finding which sounds are trending on YouTube Shorts right now; pick one, then use the official sound in the YouTube app (YouTube Shorts only).
- **Used in:** none yet (added Dec 20). Song titles are not in the file: name them by ear.
- **Not one song per stretch (checked Dec 22, Grace heard transitions):** the compilation is about 36 snippets of 8 to 21 s each, a new song (new key and tempo) roughly every 14 s. No single song runs 25 s anywhere. Snippet starts (s): 0, 14, 28, 42, 56, 70, 84, 92, 112, 127, 141, 160, 174, 189, 208, 218, 230, 244, 256, 266, 280, 300, 314, 324, 336, 344, 364, 374, 384, 398, 413, 427, 448, 462, 482, 496. Longest: 92 to 112, 141 to 160, 189 to 208, 280 to 300, 344 to 364, 427 to 448, 462 to 482 (about 20 s each). Never pick a window by the biggest loudness jump here: the biggest jumps are the cuts between songs. Use a snippet to choose a sound, then add the full official sound in the YouTube app.
- **Long mix (first guess, superseded by the line above):** 17 likely changes found by timbre and harmony (no quiet gaps, so these are guesses), first-guess tempo each: 0:00 (about 129.2); 0:14.2 (about 143.6); 0:55.5 (about 123.0); 1:10.3 (about 123.0); 1:52 (about 99.4); 2:54.2 (about 86.1); 3:21.9 (about 143.6); 3:36.2 (about 184.6); 3:50.2 (about 143.6); 4:04.5 (about 117.5); 4:39.3 (about 112.3); 5:00.3 (about 123.0); 5:23.8 (about 103.4); 5:50.9 (about 123.0); 6:17.3 (about 129.2); 7:06.6 (about 123.0); 8:16.3 (about 95.7). Pick a track, then measure only that track.

## Stronger Than Yesterday (ZELDA DAY)

- **File:** `music source/Stronger Than Yesterday｜ZELDA DAY｜Lyrics.mp3` · sha1 `2cfb79440f227805` · 3:37.2 · about 143.6 BPM (measured; check)
- **Kind:** English pop, quiet verse into a big, steady chorus; same artist as You're My Shelter. The words are about one person getting back up after being hurt. **Fits:** a heroine rising, a power awakening, a comeback, training; not a couple song (from the words as heard by the speech tool; confirm by ear).
- **Used in:** none yet (added Dec 23).
- **Shape:** 0:00 to 0:15 (-28 dB); 0:15 to 1:20 (-17.6 dB); 1:20 to 1:37 (-16.6 dB); 1:37 to 2:02 (-16.6 dB); 2:02 to 2:18 (-20.9 dB); 2:18 to 2:42 (-14.7 dB); 2:42 to 2:59 (-21.8 dB); 2:59 to 3:14 (-14.5 dB); 3:14 to 3:38 (-25.2 dB)
- **Loudest 6 s:** 1:31 to 1:37. **Biggest rise:** 0:15 (+17.5 dB over 2 s). **Quiet breaks:** 0:11 to 0:15, 3:33 to 3:38
- **Starting sections** (loudest stretch of that length): 15 s 1:46 to 2:01; 30 s 0:50 to 1:20; 40 s 0:57 to 1:37.
- **Voice:** English vocals; first line about 0:15. One line near 1:48 mentions being better off dead: avoid that stretch.
- **Biggest lift for a cut:** the low end drops out 0:53 to 0:55, then the full chorus lands at 0:56 (+40 dB of bass) and holds to 1:20. Later: breath 1:38 to 1:42, chorus 1:43; long quiet 2:02 to 2:17, chorus 2:18; quiet 2:43 to 2:58, last chorus 2:59 to 3:13.
- **Suggested 30 s:** 0:45 to 1:15 (breath at 8 s, chorus at 11 s).
- **Measured:** Studio music bank method (Dec 23), plus bass level per second and speech tool.
- **Words map** (meaning in our words, not the lyrics): voice: one person, to herself. Feeling: wounded, then rising. **Best story stretch:** 0:42 to 1:13: from broken to standing.
  - 0:15 to 0:29: wakes under an old weight; memories chase her
  - 0:29 to 0:42: worn out, but looks at herself and decides she isn't finished
  - 0:42 to 0:55: she fell and got lost; the scars show she lived
  - 0:56 to 1:23: chorus: she bends, falls, gets up, stronger than before
  - 1:35 to 1:54: doubt and cruel voices in her head (dark line near 1:48, avoid)
  - 1:54 to 2:14: this life is hers; courage is only the next step
  - 2:14 to 2:41: chorus again
  - 2:45 to 2:58: shaking is not giving up; she stands in the storm
  - 2:58 to 3:35: she stayed when she wanted to escape; makes peace with the mirror

## The Cure remix (English, longer version)

- **File:** `music source/the cure remix.mp3` · sha1 `5f13fe46608af003` · 3:38.8 · about 143.6 BPM (measured; check)
- **Kind:** slow, tender love song over a remix beat (tempo reads 143.6, felt pulse likely about 72). The words are English and are about caring for someone who is hurt and staying to heal them. **Fits:** healing, tending wounds, staying when you could leave, quiet devotion (from the words as heard by the speech tool and the measurements; confirm by ear).
- **Used in:** Nordic Part 7 test cuts P7-cure-v5 (0:26 to 0:56) and P7-cure-fast-v6 (0:32.5 to 0:54) (Dec 23, not posted): she could run, she heals him.
- **Shape:** 0:00 to 1:21 (-19.9 dB); 1:21 to 2:32 (-18.7 dB); 2:32 to 2:44 (-21.3 dB); 2:44 to 3:27 (-17.9 dB); 3:27 to 3:39 (-48 dB)
- **Loudest 6 s:** 0:56 to 1:02. **Biggest rise:** 0:02 (+13 dB over 2 s). **Quiet breaks:** 0:00 to 0:05, 3:29 to 3:39
- **Starting sections** (loudest stretch of that length): 15 s 2:03 to 2:18; 30 s 1:57 to 2:27; 40 s 1:50 to 2:30.
- **Voice:** English vocals almost throughout; sung spans about 0:15 to 0:53, 1:22 to 2:03, 2:12 to 2:17, 2:53 to 3:10 (speech tool, approximate).
- **Biggest lift for a cut:** the low end drops out for about a second at 0:39, right where the chorus begins, then comes back at 0:40; the full beat arrives at 0:53 to 0:55. The same shape repeats at 1:48 (breath) and about 2:04 (beat). Softest stretch with singing: 1:22 to 1:35, almost no bass. Second quiet break 2:29 to 2:41, lift at 2:42.
- **Suggested 30 s:** 0:26 to 0:56 (build, breath at 13 s, healing chorus, beat at 27 s).
- **Related:** the start of "The Cure / one last time" is the same song, sped up, before it changes to another one. Identity from the words: The Cure, by Lady Gaga (not confirmed by file tags; the remixer is not named).
- **Measured:** Studio music bank method (Dec 23), plus bass level per half second and speech tool. A copyright claim is likely.
- **Words map** (meaning in our words, not the lyrics): voice: someone caring for a hurt lover, speaking to them. Feeling: tender, steady. **Best story stretch:** the healing chorus 0:38 to 0:53, or 1:48 to 2:03.
  - 0:00 to 0:26: an offer: little money, but all of my care
  - 0:26 to 0:38: asks to be let in, and promises to be fully theirs
  - 0:38 to 0:53: whatever is wrong, my love will mend it; refuses to accept 'I'm fine'; vows to stay
  - 0:53 to 1:21: the vow to stay repeats over the beat
  - 1:22 to 1:35: small caring acts: rubbing feet, singing, hushing tears
  - 1:35 to 1:48: asks again to be let in
  - 1:48 to 2:03: the healing promise again
  - 2:12 to 2:17: the vow to stay, alone
  - 2:20 to 2:49: healing words loop over the beat
  - 2:53 to 3:10: the healing promise, last time

## One More Step (ZELDA DAY)

- **File:** `music source/One More Step｜ZELDA DAY｜Lyrics.mp3` · sha1 `8cafcd76e89e3e69` · 3:34.2 · about 152 BPM (measured; check)
- **Kind:** gentle English pop that builds in three waves; same artist as You're My Shelter. **Fits:** comfort, staying beside someone at their weakest, recovery after a battle (from the words and the measurements; confirm by ear).
- **Used in:** none yet (added Dec 23).
- **Shape:** 0:00 to 0:59 (-22.4 dB); 0:59 to 1:20 (-15.7 dB); 1:20 to 1:32 (-19.1 dB); 1:32 to 1:54 (-15.3 dB); 1:54 to 2:06 (-20.7 dB); 2:06 to 2:28 (-14.6 dB); 2:28 to 2:46 (-20.9 dB); 2:46 to 3:04 (-22.8 dB); 3:04 to 3:35 (-18.1 dB)
- **Loudest 6 s:** 3:20 to 3:26. **Biggest rise:** 0:02 (+15.5 dB over 2 s). **Quiet breaks:** 0:00 to 0:10, 0:12 to 0:16, 2:47 to 2:50, 3:31 to 3:35
- **Starting sections** (loudest stretch of that length): 15 s 3:15 to 3:30; 30 s 3:00 to 3:30; 40 s 1:48 to 2:28.
- **Voice:** English vocals; first line about 0:15.
- **Biggest lift for a cut:** chorus 0:58, second chorus 1:28 after a dip at 1:25; long quiet from 1:55, chorus 2:08; quiet 2:29 to 2:41; soft stretch 2:46 to 3:02, then the biggest chorus 3:07 to 3:29, with a one second breath at 3:15.
- **Suggested 30 s:** 2:49 to 3:19 (soft start, 'I'm here' about 0:06 in, lift at 18 s).
- **Words map** (meaning in our words, not the lyrics): voice: a gentle voice to someone exhausted; near the end it becomes someone at their side. Feeling: comforting, quiet strength. **Best story stretch:** 2:46 to 3:18: the one place the voice says 'I'm here with you'.
  - 0:15 to 0:28: tired of being strong, hope passing by
  - 0:28 to 0:42: hides the cracks with a smile; just standing takes courage
  - 0:42 to 0:56: no plan needed; breathing is enough
  - 0:56 to 1:25: chorus: one step is enough; trembling is still brave
  - 1:26 to 1:53: blames herself for hurting; growth is slow and unseen
  - 1:53 to 2:06: no need to run or fight; you're doing better than you think
  - 2:07 to 2:34: chorus again
  - 2:35 to 2:48: staying alive today was strength, not weakness
  - 2:49 to 3:03: through the doubt together; storms fade
  - 3:03 to 3:32: no need to be fearless or forget; you are still here

## BGM A Night on the Ice (Umplix)

- **File:** `music source/BGM A Night on the Ice (Umplix).wav` · sha1 `5ad8551d081c2928` · 1:07.8 · about 86.1 BPM (measured; check)
- **Kind:** background music. Light, busy winter music with a strong bass pulse; major key. **Story job:** journey, time passing. **Fits:** travel over ice, a playful or hopeful stretch, days going by. **Not for:** grief or tenderness; dialogue, it is busy.
- **Shape:** 0:00 to 0:12 (-29.5 dB); 0:12 to 0:56 (-22.2 dB); 0:56 to 1:08 (-28.9 dB)
- **Loudest 6 s:** 0:31 to 0:37. **Biggest rise:** 0:11 (+4.5 dB over 2 s).
- **Starting sections** (loudest stretch of that length): 15 s 0:30 to 0:45; 30 s 0:16 to 0:46; 40 s 0:16 to 0:56.
- **Voice:** listed as an instrumental; not checked by ear.
- **Note:** the maker tags it ice, night, arctic and calls it ideal for snowy games.
- **Rights:** CC0 (free to use, no credit needed), read on the original page Dec 24. Source: https://opengameart.org/content/a-night-on-the-ice
- **Used in:** none yet (added Dec 24).

## BGM A Rain of Tears in the Soul (ShggothSlave)

- **File:** `music source/BGM A Rain of Tears in the Soul (ShggothSlave).mp3` · sha1 `6aa29eb62f6004b8` · 3:28.2 · about 172.3 BPM (measured; check)
- **Kind:** background music. Sad piano, minor, steady all the way. **Story job:** loss, memory. **Fits:** a goodbye, a memory, someone crying quietly. **Not for:** long dialogue: the piano is busy (about 4 notes a second).
- **Shape:** 0:00 to 0:47 (-29.6 dB); 0:47 to 3:29 (-30.5 dB)
- **Loudest 6 s:** 0:48 to 0:54. **Biggest rise:** 0:47 (+17 dB over 2 s). **Quiet breaks:** 3:26 to 3:29
- **Starting sections** (loudest stretch of that length): 15 s 2:05 to 2:20; 30 s 0:47 to 1:17; 40 s 0:47 to 1:27.
- **Voice:** listed as an instrumental; not checked by ear.
- **Note:** a short gap at 0:47, a natural place to start or cut.
- **Rights:** marked CC0 in the GitHub copy; the original page was not read, so open it before the first post. Source: https://opengameart.org/content/a-rain-of-tears-in-the-soul
- **Used in:** none yet (added Dec 24).

## BGM Frost in the Northern Winter (Kaiser)

- **File:** `music source/BGM Frost in the Northern Winter (Kaiser).flac` · sha1 `5e3cf6058dbe1e66` · 5:12 · about 80.7 BPM (measured; check)
- **Kind:** background music. Slow and minor, almost silent at first, with two big swells. **Story job:** opening loss, turning point, crisis. **Fits:** an opening that grows from nothing; a turn on the swell at 2:51 (loudest 3:06 to 3:12); a cold, tragic world. **Not for:** light scenes; the whole track under dialogue, its loudness jumps.
- **Shape:** 0:00 to 0:21 (-38.8 dB); 0:21 to 1:04 (-26.7 dB); 1:04 to 1:59 (-18.7 dB); 1:59 to 2:29 (-35.2 dB); 2:29 to 2:51 (-30.5 dB); 2:51 to 3:16 (-17.9 dB); 3:16 to 4:47 (-22.2 dB); 4:47 to 4:59 (-29.7 dB); 4:59 to 5:12 (-73.2 dB)
- **Loudest 6 s:** 3:06 to 3:12. **Biggest rise:** 2:51 (+10.5 dB over 2 s). **Quiet breaks:** 0:01 to 0:23, 0:25 to 0:29, 1:59 to 2:29, 2:38 to 2:41, 2:44 to 2:47, 4:53 to 5:12
- **Starting sections** (loudest stretch of that length): 15 s 2:56 to 3:11; 30 s 1:28 to 1:58; 40 s 1:18 to 1:58.
- **Voice:** listed as an instrumental; not checked by ear.
- **Note:** the band also makes metal: check the loud parts by ear.
- **Rights:** CC0. The uploader, The Oracle, says on the site that Kaiser is his own band and all of it is public domain. His music is also on Spotify, so an automatic claim is possible; in a comment he also mentions one exception that was cut off in what we could read, so open the page before the first post. Source: https://opengameart.org/content/frost-in-the-northern-winter
- **Used in:** none yet (added Dec 24).

## BGM Gladiators Lament (Sorth)

- **File:** `music source/BGM Gladiators Lament (Sorth).mp3` · sha1 `8d217e328cdb2519` · 0:51.2 · about 46.1 BPM (measured; check)
- **Kind:** background music. Whistle, piano and breathing; short, 51 s. **Story job:** aftermath, sacrifice. **Fits:** a warrior after a loss, a body in the snow, the last image. **Not for:** a scene where someone breathes on screen: breathing is in the track.
- **Shape:** 0:00 to 0:12 (-35.8 dB); 0:12 to 0:52 (-21.2 dB)
- **Loudest 6 s:** 0:45 to 0:51. **Biggest rise:** 0:05 (+26.5 dB over 2 s). **Quiet breaks:** 0:00 to 0:06
- **Starting sections** (loudest stretch of that length): 15 s 0:37 to 0:52; 30 s 0:20 to 0:50; 40 s 0:12 to 0:52.
- **Voice:** listed as an instrumental; not checked by ear.
- **Note:** nearly silent until 0:05; tags include sad, whistle, breathing, roman, western.
- **Rights:** the maker writes: please use freely, credit not required (original page, Dec 24). Source: https://opengameart.org/content/gladiators-lament-epic-tragic-music
- **Used in:** none yet (added Dec 24).

## BGM Heartfelt Battle (request)

- **File:** `music source/BGM Heartfelt Battle (request).ogg` · sha1 `ecc00e476b8302b8` · 2:36.8 · about 76 BPM (measured; check)
- **Kind:** background music. Strings, piano and horn over drums; minor, even energy, made to loop. **Story job:** fight with stakes, crisis. **Fits:** a fight between people who care about each other, a rescue, a chase with feeling. **Not for:** quiet scenes; a fight that needs one big drop.
- **Shape:** 0:00 to 0:50 (-25.1 dB); 0:50 to 1:18 (-23.3 dB); 1:18 to 1:56 (-24.5 dB); 1:56 to 2:08 (-26.8 dB); 2:08 to 2:37 (-25 dB)
- **Loudest 6 s:** 1:11 to 1:17. **Biggest rise:** 2:07 (+3 dB over 2 s).
- **Starting sections** (loudest stretch of that length): 15 s 1:02 to 1:17; 30 s 0:50 to 1:20; 40 s 0:50 to 1:30.
- **Voice:** listed as an instrumental; not checked by ear.
- **Note:** instruments from the maker's title; loudest 1:11 to 1:17.
- **Rights:** marked CC0 in the GitHub copy; the original page was not read, so open it before the first post. Source: https://opengameart.org/content/heartfelt-battle-loopable-fantasy-stringspianohorn
- **Used in:** none yet (added Dec 24).

## BGM Lamentation of the Frozen Wastes (Tsorthan Grove)

- **File:** `music source/BGM Lamentation of the Frozen Wastes (Tsorthan Grove).mp3` · sha1 `40a23fc77989c695` · 2:48.2 · about 92.3 BPM (measured; check)
- **Kind:** background music. Slow, soft and even; almost no drums. **Story job:** aftermath, loss. **Fits:** after a battle, a frozen land, sitting beside someone hurt, under quiet dialogue. **Not for:** a turn or a climax: it never rises.
- **Shape:** 0:00 to 0:37 (-27.7 dB); 0:37 to 1:32 (-28.8 dB); 1:32 to 1:46 (-31.3 dB); 1:46 to 2:07 (-27.9 dB); 2:07 to 2:19 (-26 dB); 2:19 to 2:37 (-32.4 dB); 2:37 to 2:49 (-75.4 dB)
- **Loudest 6 s:** 2:11 to 2:17. **Biggest rise:** 0:07 (+7.5 dB over 2 s). **Quiet breaks:** 2:34 to 2:49
- **Starting sections** (loudest stretch of that length): 15 s 0:06 to 0:21; 30 s 0:07 to 0:37; 40 s 0:07 to 0:47.
- **Voice:** listed as an instrumental; not checked by ear.
- **Note:** music ends about 2:37.
- **Rights:** marked CC0 in the GitHub copy; the original page was not read, so open it before the first post. Source: https://opengameart.org/content/lamentation-of-the-frozen-wastes
- **Used in:** none yet (added Dec 24).

## BGM Moonlit Lullaby for the Lost (Tsorthan Grove)

- **File:** `music source/BGM Moonlit Lullaby for the Lost (Tsorthan Grove).flac` · sha1 `8524bd607c618dd8` · 1:59.3 · about 117.5 BPM (measured; check)
- **Kind:** background music. Slow, soft and eerie; the maker describes a foggy graveyard with ghosts. **Story job:** unease, doubt. **Fits:** a ghost, a cursed place, a kind face we shouldn't trust. **Not for:** love or comfort, although the title sounds tender.
- **Shape:** 0:00 to 0:16 (-33.8 dB); 0:16 to 0:33 (-28 dB); 0:33 to 0:52 (-28.1 dB); 0:52 to 1:11 (-30 dB); 1:11 to 1:48 (-27.5 dB); 1:48 to 2:00 (-76 dB)
- **Loudest 6 s:** 0:45 to 0:51. **Biggest rise:** 0:44 (+5.5 dB over 2 s). **Quiet breaks:** 1:46 to 2:00
- **Starting sections** (loudest stretch of that length): 15 s 1:13 to 1:28; 30 s 1:14 to 1:44; 40 s 1:05 to 1:45.
- **Voice:** listed as an instrumental; not checked by ear.
- **Note:** the maker tags it Halloween, haunting, ghost; music ends about 1:47.
- **Rights:** CC0 (free to use, no credit needed), read on the original page Dec 24. Source: https://opengameart.org/content/moonlit-lullaby-for-the-lost
- **Used in:** none yet (added Dec 24).

## BGM Oriental Somber (Tozan)

- **File:** `music source/BGM Oriental Somber (Tozan).ogg` · sha1 `05062ad3c9475abc` · 4:39.2 · about 95.7 BPM (measured; check)
- **Kind:** background music. Piano with shakuhachi, a Japanese bamboo flute; minor and very quiet. **Story job:** memory, loss. **Fits:** 古风 sadness, an empty room, a letter from someone gone. **Not for:** a clearly Chinese palace scene without checking by ear: the flute may read as Japanese.
- **Shape:** 0:00 to 0:46 (-41.7 dB); 0:46 to 1:45 (-35.4 dB); 1:45 to 1:57 (-37.7 dB); 1:57 to 3:06 (-35.2 dB); 3:06 to 3:47 (-36.2 dB); 3:47 to 3:59 (-44.8 dB); 3:59 to 4:40 (-99.2 dB)
- **Loudest 6 s:** 2:11 to 2:17. **Biggest rise:** 0:02 (+42.5 dB over 2 s). **Quiet breaks:** 0:00 to 0:04, 0:42 to 0:45, 3:54 to 4:40
- **Starting sections** (loudest stretch of that length): 15 s 2:11 to 2:26; 30 s 1:58 to 2:28; 40 s 2:00 to 2:40.
- **Voice:** listed as an instrumental; not checked by ear.
- **Note:** instruments read from the maker's note file; music ends about 3:57, then silence; the file is very quiet, turn it up.
- **Rights:** marked CC0 in the GitHub copy; the original page was not read, so open it before the first post. Source: https://opengameart.org/content/oriental-somber
- **Used in:** none yet (added Dec 24).

## BGM The Relic Under the Ice (Umplix)

- **File:** `music source/BGM The Relic Under the Ice (Umplix).wav` · sha1 `28897b7e8077cb20` · 2:54.5 · about 117.5 BPM (measured; check)
- **Kind:** background music. Celesta, harpsichord, cello and choir; starts nearly empty and grows until about 2:40. **Story job:** secret, discovery. **Fits:** finding something hidden, a secret the viewer shares, magic seen for the first time. **Not for:** fights; plain daily scenes.
- **Shape:** 0:00 to 0:36 (-34.5 dB); 0:36 to 1:12 (-26.4 dB); 1:12 to 1:24 (-29.2 dB); 1:24 to 2:00 (-25.3 dB); 2:00 to 2:43 (-22.6 dB); 2:43 to 2:55 (-38.8 dB)
- **Loudest 6 s:** 2:25 to 2:31. **Biggest rise:** 0:36 (+8 dB over 2 s). **Quiet breaks:** 0:00 to 0:03, 0:08 to 0:15, 0:20 to 0:36, 2:44 to 2:55
- **Starting sections** (loudest stretch of that length): 15 s 2:17 to 2:32; 30 s 2:02 to 2:32; 40 s 2:01 to 2:41.
- **Voice:** listed as an instrumental; not checked by ear.
- **Note:** instruments read from the maker's own note file; loudest 2:25 to 2:31.
- **Rights:** CC0 (free to use, no credit needed), read on the original page Dec 24. Source: https://opengameart.org/content/the-relic-under-the-ice
- **Used in:** none yet (added Dec 24).

## BGM The Sad Battle (Eldritch Grim)

- **File:** `music source/BGM The Sad Battle (Eldritch Grim).mp3` · sha1 `ab9a3ada0b2c60be` · 1:35.1 · about 64.6 BPM (measured; check)
- **Kind:** background music. Loud, dark and minor from the third second to the end. **Story job:** climax, fight with stakes. **Fits:** the worst minute of a battle, a last stand. **Not for:** under dialogue; building tension: it has no quiet part.
- **Shape:** 0:00 to 1:23 (-17.8 dB); 1:23 to 1:35 (-20.9 dB)
- **Loudest 6 s:** 0:21 to 0:27. **Biggest rise:** 0:02 (+6 dB over 2 s).
- **Starting sections** (loudest stretch of that length): 15 s 0:20 to 0:35; 30 s 0:06 to 0:36; 40 s 0:07 to 0:47.
- **Voice:** listed as an instrumental; not checked by ear.
- **Note:** the loudest of the ten by far; turn it down first.
- **Rights:** marked CC0 in the GitHub copy; the original page was not read, so open it before the first post. Source: https://opengameart.org/content/the-sad-battle
- **Used in:** none yet (added Dec 24).

## Why Me A Heartbreaking Song for Anyone Tired of Being Strong MiyaVi Amore

- **File:** `music source/Why Me A Heartbreaking Song for Anyone Tired of Being Strong MiyaVi Amore.mp3` · sha1 `4144c186cfbfc551` · 3:28.9 · about 136 BPM (measured; check)
- **Kind:** sad English pop ballad (MiyaVi Amore). **Fits:** a strong character alone at last, hiding pain from someone, the night before giving up; a lead who heals others and pays for it (from the words and the measurements; confirm by ear).
- **Used in:** none yet.
- **Shape:** 0:00 to 0:16 (-32.3 dB); 0:16 to 0:30 (-28 dB); 0:30 to 0:42 (-24.5 dB); 0:42 to 1:21 (-20.6 dB); 1:21 to 1:33 (-24.7 dB); 1:33 to 2:13 (-21.4 dB); 2:13 to 2:33 (-29.8 dB); 2:33 to 3:17 (-19.1 dB); 3:17 to 3:29 (-37.1 dB)
- **Loudest 6 s:** 3:01 to 3:07. **Biggest rise:** 0:02 (+20.5 dB over 2 s). **Quiet breaks:** 0:00 to 0:03, 0:13 to 0:16, 2:17 to 2:21, 2:24 to 2:27, 3:22 to 3:29
- **Starting sections** (loudest stretch of that length): 15 s 3:01 to 3:16; 30 s 2:47 to 3:17; 40 s 2:37 to 3:17.
- **Voice:** English vocals from about 0:15 to 3:17.
- **Biggest lift for a cut:** the music almost disappears at 2:17 to 2:21 and again at 2:24 to 2:27, then the full chorus holds from 2:33 to 3:17.
- **Suggested 30 s:** 2:08 to 2:38 (hidden tears, two near silences, the chorus at 25 s).
- **Rights:** The artist's page forbids use without permission and says claims will be filed. Get permission or keep it as a reference only.
- **Words map** (meaning in our words, not the lyrics; times from the YouTube transcript, a few seconds loose): voice: someone worn out, speaking to themself and the sky; nobody answers. Feeling: exhausted, hiding it, close to breaking. **Best story stretch:** 1:53 to 2:33: not weak, only tired; then the hidden tears and the near silence before the chorus.
  - 0:15 to 0:26: gives everything and is still the first to fall; each step is uphill
  - 0:26 to 0:37: keeps trying to keep promises; others move on while they're stuck in their own head
  - 0:37 to 0:51: it slips away whatever they do; tired of saying they're fine
  - 0:51 to 0:57: asks how much more before they break
  - 0:57 to 1:24: chorus: why me; fighting without seeing what they do wrong
  - 1:26 to 1:45: says they're good and pretends, screaming at the sky inside
  - 1:45 to 1:53: hope opens a little, then leaves just before they reach it
  - 1:53 to 2:08: the turn: perhaps not weak, only tired; not lost, only worn into a new shape
  - 2:08 to 2:17: some nights still asks, with tears nobody is allowed to see
  - 2:17 to 2:33: almost no music: giving everything, so why does it keep coming back; fighting in silence
  - 2:33 to 2:48: full chorus: won't quit, but admits it is sometimes too much, in a whisper
  - 2:50 to 3:07: wonders if they were made to lose, or to be someone else's lesson
  - 3:07 to 3:17: so tired of being strong; if this is who I am, why does it hurt
