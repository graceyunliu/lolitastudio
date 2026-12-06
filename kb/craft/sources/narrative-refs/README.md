# Narrative refs (短剧 with dialogue)

Raw files for dialogue and story references. Rules drawn from them live in `../../dialogue-scenes.md`; story shapes in `../../../story/structure.md`.

| Key | Source | What | Files |
|---|---|---|---|
| 20261201_xiaoxia_changanyouyao | @小夏和大明湖 (小红书, posted Dec 1, 2026, IP 湖南), "全网首发！一条视频讲清制作全流程！"; 318.5 s, 720×960. Saved by Grace Dec 1, 23:51 | 长安有妖, an AI 短剧 episode (photoreal Tang 长安, human and animal-headed 妖 officers solve a case). The post plays the film on top and scrolls its 分镜表 underneath: shot number, in and out time, storyboard frame, 画面提示词 (title plus one sentence). 69 shots. Engagement at study time: 16 likes, 25 saves, 1 comment (the author: "提示词 工程分镜 AI籽料分享"). Model not stated. | `_frames.jpg` (16 frames across the film), `_shots.txt` (all 69 shots: number, in, out, title, description, read from the video), `_lines.txt` (every subtitle line with its time, sampled every 1.5 s) |
| 20261206_maggie-stay-invisible-ep | Maggie (TikTok, Sep 13; 372K likes, 90.5K saves, 17K shares), screen recording by Grace Dec 6 | American-style campus drama episode in English, Chinese subtitles; 90 s | `.mp4` (cropped 1280x720 with sound), `_2fps_a/b.png`, `_cuts.txt`, `_lines.txt` |
| 20261206_hansong-xuanshuangling-trailer | Han松 (小红书; 121 likes, 67 saves, 11 comments), screen recording by Grace Dec 6 | 《玄霜令》 teaser trailer, palace intrigue, female voiceover, bilingual subtitles; 85 s | `.mp4`, `_2fps_a/b.png`, `_cuts.txt` (shots read by eye), `_lines.txt` |
| 20261206_qingwuque-lotus-kiss-ep7 | @青梧阙 (Douyin, Sep 12; 3.8万 likes, 1.2万 saves) | 漫剧 ep 7 kiss with lotus inserts, 9.6 s | `.mp4`, `_sheet.png`, `_notes.txt` (cuts, sound, text) |
| 20261206_xiaojiuer-sofa-oneshot | @小酒儿3333 (Douyin, Oct 14; 2.9万 likes) | sofa one-take, 15 s | same |
| 20261206_huisheng-mingshen-oath | @回声 冥神错恋 (Douyin, Oct 28; 12.6万 likes, 3.2万 shares) | blood-oath severing speech, 34 s | same, with the full oath |
| 20261206_xiaojuchang-stab-fall | @小剧场 (Douyin, Oct 25; 9.3万 likes) | she stabs him, he falls into the clouds, 16 s, 4:3 | same |
| 20261206_yunwu-wuqingdao-faxiang-wolf | @云雾漫漫 (Douyin, Oct 9; 7,571 likes) | 《夫君，你的无情道修歪了》 ep 1 teaser, 法相 wolf, 22 s | same |
| 20261206_kaixin-celestial-wedding-hunshu | @开心超人 (Douyin, Oct 20; 1.3万 likes) | 修仙 ep 2 celestial wedding and 婚书, 29 s | same, with the full vow |
| 20261206_shiqu-dangzhou-baitou | @拾趣漫剧 (Douyin, Nov 7; 4.1万 likes, 1.3万 saves) | she takes the curse, he turns white-haired; 17 s, 3D | `.mp4`, `_sheet.png`, `_notes.txt` |
| 20261206_baolie-guilai-realistic | @豹裂漫元AIGC 《归来》 (Douyin, Mar 10; 4,471 saves, 6,174 shares) | 写实古偶: promise, cross-cut death in snow; 64 s | same |
| 20261206_yexiaoyu-xuwuqing-sos | @椰小鱼 (Douyin, Sep 12; 8,287 likes) | modern rebirth, SOS in blood, memory overlays; 32 s, 3D | same |
| 20261206_yunjian-yemenchangyue-ep1 | @云间AI日记 《烨焖长月》 ep 1 (Douyin, Aug 1) | bridal procession meets funeral; camera and effects; 51 s, 3D | same, plus `_camera_6fps.png` |
| 20261206_taobudiaoheng-nyc-reunion-fanedit | @桃不掉衡 (Douyin, Sep 3; 25.2万 likes, 9,498 saves, 3.5万 shares), screen recording by Grace Dec 6 | 现实题材: fan side-story (二创) of 《被裁掉的女孩2》. Ex-lovers meet again on a New York street at night; 13 short lines in 92 s; walk-sign and hand cutaways | `.mp4` (1280 wide, with sound), `_2fps_a/b/c.png`, `_notes.txt` (cuts, sound, lines) |
| 20261206_feifeifei-caidiao2-ep25 | @菲菲飞 (Douyin, Aug 28; 74.8万 likes, 15.9万 saves, 20.2万 shares) | 现实题材: 《被裁掉的女孩2》 ep 25, official. Garden photo shoot cross-cut with her bedroom; 45 shots in 63 s; title card at 51 s; ends on a small mystery | same |
| 20261206_taobudiaoheng-usc-meetcute | @桃不掉衡 (Douyin, Nov 2; 6.9万 likes, 4,484 saves) | 现实题材: 周以衡 杉矶篇, a USC campus meet-cute. English dialogue, Chinese and English subtitles, mixed American cast | same |

How it was read (the post could not be downloaded): Claude in Chrome, the page's own video element, seeked frame by frame onto a canvas overlay, with the subtitle band and the shot table cropped and stacked into sheets, then read by eye. Lines are complete to within 1.5 s; two shot descriptions (018, 048) were cut off by the table edge.

Dec 6 Douyin clips are 3D 国漫 漫剧: studied for story, dialogue and editing only (Grace: our look stays live-action).

The three 《被裁掉的女孩2》 clips (Dec 6, batch 5) are photoreal AI in a live-action look, set in the US: studied for look, editing and dialogue (Grace's picks in `../../dialogue-scenes.md`, "现实题材").
