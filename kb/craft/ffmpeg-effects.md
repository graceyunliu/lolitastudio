---
library_setting: any
---

# What ffmpeg can do for our edits (research, Nov 30, 2026)

Lead engineer, for Grace's request (03:27): inventory ffmpeg, test what matters on our clips, start with ink bleed and the zoom-blur burst from her music video references. Tested with ffmpeg 9.0 (the Mac has 9.1; the Linux VM's 4.4 lacks the newer transitions). 570 filters in 9.0; this page lists the ones that matter for Grace's films. Tested = rendered on jiuweihu4 clips and looked at; untested = exists and should work, recipe only.

## Built-in transitions (xfade): 58

Sheet: `sources/20261130_xfade_grid.png` (her dance into the two walking, each transition at about 40% and 60%).

| Verdict for 古风 and 仙侠 | Transitions |
|---|---|
| Use (soft, connect two images) | fade, fadeslow, fadefast, dissolve (grainy, like sand), hblur (blur dissolve), fadegrays (through grey, ink feel), smoothleft / smoothright / smoothup / smoothdown (soft-edged wipe, like a light sweep), hlwind / hrwind / vuwind / vdwind (wind-streak wipe; fits 仙气, sleeves, wind), circleopen (soft iris), distance (a soft morph), fadeblack, fadewhite |
| Sometimes (energy, a jump) | zoomin (crash into the next shot), radial (clock wipe, a time jump) |
| Avoid (slide-show or digital look) | wipeleft / right / up / down, wipetl / tr / bl / br, slide*, cover*, reveal*, squeezeh / v, pixelize, hlslice / hrslice / vuslice / vdslice, circlecrop, rectcrop, circleclose, vertopen / close, horzopen / close, diagtl / tr / bl / br |

Plus `custom` (write your own transition as an expression of position and progress).

## Tested tonight

**Ink bleed (水墨晕染转场)**, demo `sources/20261130_fx_ink_bleed_demo.mp4` (left a dissolve, right ink bleed). The next shot appears through ink spreading from the centre with smoky dark edges. Recipe: a still noise texture (two blurred random fields, `kb/craft/fx/ink-noise-540x960.png`), animated into a mask with `geq` (a radial gradient from the centre mixed 62/38 with the noise, thresholded by progress), `maskedmerge` of the two shots by that mask, and a second `maskedmerge` with a dark ink colour (#14100e) along the mask's edge band. 1.4 s on 540x960; tune the speed, centre, blob size and ink colour.

**Zoom-blur burst (径向模糊冲刺)**, demo `sources/20261130_fx_zoom_burst_demo.mp4` (left none, right the burst on the wings opening). ffmpeg has no radial blur, so: five copies scaled 1.035 to 1.175 and centre-cropped, averaged with `blend`, then mixed over the clip with `blend` by an envelope that jumps to full at the hit and decays over about 0.28 s. Pair with a punch zoom.

## Other effects worth having (exist in 9.0 and 9.1; untested)

| Group | Filters | What for |
|---|---|---|
| Grade, one look per film | colorbalance, curves, lut3d (a .cube LUT), colortemperature, monochrome, huesaturation, selectivecolor, vibrance, colorchannelmixer | green monochrome, sepia, cool with red accent; a tint change per section |
| Light and glow | gblur plus blend screen or add (a glow; no bloom filter), lagfun (light trails), geq bands (our light wipe) | glow on lanterns and fire, trails behind the phoenix |
| Blur | dblur (directional, for speed), gblur, smartblur, yaepblur | motion-blur hits, dreamy edges |
| Time | minterpolate (smooth slow motion), tmix and tblend (frame blending, ghosts), framestep, reverse, loop, tpad (freeze) | slow motion, step print, freezes |
| Distortion | displace (ripple or heat haze from a noise map), lenscorrection, perspective, rotate, v360 | heat haze over his fire, water ripples |
| Texture | noise (grain), deband, edgedetect, sobel, elbg (posterise) | film grain, an ink-line look |
| Compositing | overlay, blend (30 modes), maskedmerge, alphamerge, xstack | light leaks, ink masks, split screens |
| Text | drawtext, subtitles, ass (styled, animated lyrics) | lyric lines (or HyperFrames for richer type) |
| Analysis | scdet, blackdetect, freezedetect, signalstats, ebur128, silencedetect | cut finding, export checks |

## Why these weren't in the deck

The deck was built from 小红书 camera posts (prompt-side moves) and the effects built for jiuweihu4 in the montage tool. Nobody had listed what ffmpeg itself offers, and the eight transitions Studio's Cut tab already had never became cards. From now on a new edit move is added to the deck as a card with its recipe, then marked tested once it has been rendered on our footage.
