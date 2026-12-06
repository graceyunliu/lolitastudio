# 一镜到底 flythroughs: cinematographer, round 1

For the main chat to merge with the production designer's pd-research.md. Each shot is split into a **scene skeleton** (only what the camera route needs; the PD's scene sentence replaces it but must keep the items marked "route-critical") and a **camera and action block** (mine, about 160 to 190 characters, so it leaves room for the PD). The full prompts below use my skeleton so any of them can run today; lengths are counted.

## 1. Why F01 and F02 read flat (from the sheets)

**F01**
- Only frames 1 and 2 feel like flight: there is a horizon, low sun, cloud layers at different depths. By frame 3 the camera has pitched down to nearly overhead and the horizon is gone for good.
- From frame 3 to frame 8 the move is a pure scale change straight down the axis, with the axis dead centre in every frame. Overhead, a flat city has no depth layers, so everything grows at the same rate. That is a zoom into a map, which is exactly what K-tests found for 推镜 alone.
- Nothing crosses the lens. The clouds sit at the frame edges and fade; they never pass close.
- One speed from first frame to last, no turn, no bank, and it ends at mid-height on nothing in particular.
- The prompt asked for this: 一路平稳, 缓缓下降, and an end framing of 中轴大道在画面正中竖直延伸, which is an order for a symmetrical top-down.

**F02**
- Camera height never changes (about boat-roof height), the horizon sits mid-frame and the vanishing point is centred in all 8 frames. That is a one-point dolly, not a flight.
- Frames 1 to 4: the bridge comes close, recedes (a second bridge appears further off), then comes close again. Eigen stalled and re-approached instead of passing under. It never goes through the arch.
- Frames 4 to 5: a hard jump from canal to street at first-floor height. The prompt asked for a canal and then a street with no physical way between them, so the model teleported. That is a route problem, not a model failure.
- The lanterns stay on the walls at mid-distance; only one (frame 5, right edge) comes near the lens, so there is almost no parallax.
- It ends with the tower dead centre, as asked. Odd animals in frames 6 to 8, and a white animal in a boat in frame 1 (see flags).

**The common cause:** forward-only flight with nothing to chase and nothing near the lens is a 推镜, and Eigen renders 推镜 as a zoom. The moves that read clearly in K01 to K10 all have a reference: a subject to follow (侧面跟拍, 背后跟拍), a vertical anchor (升镜, 降镜) or an eyeline (上摇). Add "平稳" twice, "缓缓" once and a centred end frame, and the result is one axis, one speed, one symmetric picture.

## 2. Rules for a fast, guided 15 s flight on Eigen

1. **Chase, don't push.** Every flight follows a guide: a bird (背后跟拍, which worked in K02), a river or canal that bends, a line of lit windows. The guide gives the eye a direction and the model a reason to turn.
2. **Speed is near things passing, not the word 高速.** In the fast beat, name one specific object and say how close it passes: 擦着镜头, 几乎擦着镜头, 从头顶一闪而过, 从镜头两边飞快掠过, 迎面扑向镜头. Keep 平稳 and 缓缓 out of everything except the last beat.
3. **A speed curve across the three beats:** slow start, then a burst (俯冲, 冲, 钻), then easing out (减速停稳). Say it once in the camera sentence too: 先慢后快 or 先快后慢, 越接近…越慢. This is untested. If Eigen keeps one speed, generate at its natural pace and ramp in 剪映 (middle beat 1.5 to 2x, ease the last second). camera-moves.md already puts speed ramps in the edit, so the prompt's job is to make sure every section of the route is in the clip.
4. **Turn by following something that turns.** "顺着河道向左侧身转弯" lets the geography carry the curve; "镜头转弯" in open air has nothing to hold on to. 侧身 is our word for a bank.
5. **Change height at least once per shot,** between skimming and high. Keep the horizon in frame (top third) except during the dive itself: no horizon means a map.
6. **One gap to thread per shot,** made big and easy (又大又暗的桥洞, 推开的窗, 窄缝), and placed in beat 1 or 2, not as the last thing. Name it and use 钻过 or 穿过.
7. **The route must be physically continuous.** Each beat starts where the last one ended. No jumping from canal to street; connect places with a turn or a rise.
8. **Land off-centre:** the landmark on a third, a leading line (river, canal) coming in from a corner. Centre only on purpose.
9. **One camera family per shot** (follow, crane or truck). The 先是…接着…最后 beats carry the stages of the route; the camera sentence adds only height, start framing, speed curve and end framing, so the two never describe the path twice.
10. **Held ending: drop the two-second line.** End with 最后减速停稳 and then "停稳后只有X还在轻轻动", about 1 s. That keeps a clean out-point for the edit without spending 2 of 15 s. Also drop "人物和动物都不再动" in shots with no people (see flags).
11. **9:16 favours vertical moves.** Dives and cranes fill a tall frame; a sideways truck needs strong layered parallax to read (see F05 and F05b).

## 3. Rewrites

Lengths: style line about 31, sound and no-voices line about 50 to 55, my camera and action block 157 to 193, my skeleton 61 to 103. Totals 311 to 358.

### F01 云海降镜 · 宫城全景
- **Camera tag:** 大远景 · 穿云俯冲 · 沿河转弯
- **Route-critical (PD keep):** a hole in the cloud sea (云洞); a river visible through it that bends to the right and enters the city gate; a ridge with trees between the clouds and the city.
- **Foreground speed objects (PD make specific):** cloud wisps in the dive; the treetops on the ridge (beat 3). A ridge-top object the camera nearly clips would help: a pagoda finial, a 攒尖 pavilion roof, a crag.
- **Camera and action block (164):** 先是镜头贴着云海顶上慢慢向前滑行，接着突然向下俯冲，一头扎进云洞，白云从镜头四周飞快掠过，最后冲出云层拉平，顺着河流向右侧身转弯，山脊上的松树梢几乎擦着镜头。大远景，从地平线在画面上方三分之一处开始，先慢后快，最后减速停稳在宫城斜上方，宫城在画面右下方，河流从左下方弯进城门，一个连续镜头，中间没有剪辑。停稳后只有云还在轻轻动。
- **Full prompt (311):**

手绘 2D 动画，柔和水彩质感，温柔线条，青绿山色映暖金晨光。清晨，云海之上露出青绿山尖，云海中间裂开一个深深的云洞，洞底一条河弯弯曲曲流向远处山谷里的宫城。画面里没有人，也没有动物。先是镜头贴着云海顶上慢慢向前滑行，接着突然向下俯冲，一头扎进云洞，白云从镜头四周飞快掠过，最后冲出云层拉平，顺着河流向右侧身转弯，山脊上的松树梢几乎擦着镜头。大远景，从地平线在画面上方三分之一处开始，先慢后快，最后减速停稳在宫城斜上方，宫城在画面右下方，河流从左下方弯进城门，一个连续镜头，中间没有剪辑。停稳后只有云还在轻轻动。声音：高空的风声，俯冲时风声变急，远处一声钟响。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。

- **New words tested:** 俯冲, 一头扎进, 冲出云层, 拉平, 侧身转弯, 几乎擦着镜头, 先慢后快. The oblique end (斜上方, horizon kept) replaces the overhead map.
- **Fallback:** if the dive cuts, start already inside the cloud (从云层里开始，白云从镜头四周向后退去) and keep beats 2 and 3.

### F02 水城穿越 · 第一人称
- **Camera tag:** 低空 · 贴水追燕 · 拉起
- **Route-critical:** a canal that bends left; a large, dark bridge arch close to the start; lanterns along the bank; a tower at the far right of the canal's end; a black swallow skimming ahead. No street: the whole route stays on the water and ends by rising over the eaves.
- **Foreground speed objects:** the underside of the bridge arch (stone, moss, hanging plants); the bank lanterns (one string passing at lens height). PD options: willow fronds, laundry on poles, a shop banner, moored boat awnings. Lanterns as light, no fire words.
- **Camera and action block (176, including the swallow line in the skeleton):** 先是镜头贴着水面追着燕子向前冲，钻过石拱桥的桥洞，桥洞的阴影从头顶一闪而过，接着顺着河道向左侧身转弯，岸边的灯笼一串串擦着镜头向后飞走，最后燕子向上飞起，镜头跟着拉起，越过屋檐。背后跟拍燕子，从贴近水面的低处开始，和燕子一样快，最后在屋檐上方减速停稳，高塔在画面右边三分之一，河道从左下方弯向远处，一个连续镜头，中间没有剪辑。停稳后只有灯笼还在轻轻动。
- **Full prompt (355):**

手绘 2D 动画，柔和水彩质感，温柔线条，暮色青蓝映暖黄灯笼光。黄昏的江南水城，河道在前方向左弯过去，近处一座石拱桥的桥洞又大又暗，岸边屋檐下挂着灯笼，河道尽头右边露出一座高塔。一只黑色的燕子贴着水面飞在镜头前方。除了燕子，画面里没有人，也没有别的动物。先是镜头贴着水面追着燕子向前冲，钻过石拱桥的桥洞，桥洞的阴影从头顶一闪而过，接着顺着河道向左侧身转弯，岸边的灯笼一串串擦着镜头向后飞走，最后燕子向上飞起，镜头跟着拉起，越过屋檐。背后跟拍燕子，从贴近水面的低处开始，和燕子一样快，最后在屋檐上方减速停稳，高塔在画面右边三分之一，河道从左下方弯向远处，一个连续镜头，中间没有剪辑。停稳后只有灯笼还在轻轻动。声音：掠过的风声，流水声，燕子的一声鸣叫。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。

- **New words tested:** 第一人称 is dropped (it may invite a body or a walker). Instead 背后跟拍 on a small bird, which turns FPV into the move that worked in K02, plus 钻过, 一闪而过, 侧身转弯, 拉起.
- **Fallback:** if the swallow breaks or multiplies, drop it and chase the light: 镜头追着水面上一路亮着的灯笼倒影向前冲.

### F03 白鹤引路 · 都城黄昏
- **Camera tag:** 背后跟拍 · 白鹤俯冲 · 落檐
- **Route-critical:** the city wall at the start; a narrow gap between tall buildings; one tall building with long upturned eaves for the landing. The crane stays over dark tiles (camera above it, looking down), never against the sky.
- **Foreground speed objects:** the eaves on both sides of the gap; the ridge line under the crane. PD options: 鸱吻 and ridge beasts, wind bells on eave corners, a banner pole.
- **Camera and action block (193):** 先是白鹤越过城墙，贴着深灰的屋脊向前滑翔，接着向左侧身转弯，收翅俯冲，从楼阁之间一条窄缝穿过，最后张开翅膀减速，落在高楼的飞檐上。背后跟拍，镜头始终在白鹤身后稍高处，往下能看到它身下深灰的屋瓦，和它一样快，跟着它转弯、俯冲，飞檐从镜头两边一闪而过，白鹤落下时镜头减速，停稳在它身后上方，白鹤在画面下方三分之一，前方是满城灯光，一个连续镜头，中间没有剪辑。停稳后只有远处的灯光还在轻轻动。
- **Full prompt (358):**

手绘 2D 动画，柔和水彩质感，温柔线条，鸦青暮色映暖黄窗光。黄昏的古代都城，深灰的屋瓦连成一片，街巷里亮着暖黄的灯，城中心一座高楼挑着长长的飞檐。一只白鹤，通身雪白，翅尖乌黑，头顶一点朱红。画面里没有人，也没有别的动物。先是白鹤越过城墙，贴着深灰的屋脊向前滑翔，接着向左侧身转弯，收翅俯冲，从楼阁之间一条窄缝穿过，最后张开翅膀减速，落在高楼的飞檐上。背后跟拍，镜头始终在白鹤身后稍高处，往下能看到它身下深灰的屋瓦，和它一样快，跟着它转弯、俯冲，飞檐从镜头两边一闪而过，白鹤落下时镜头减速，停稳在它身后上方，白鹤在画面下方三分之一，前方是满城灯光，一个连续镜头，中间没有剪辑。停稳后只有远处的灯光还在轻轻动。声音：翅膀扇动声，俯冲时的风声，远处一声钟响。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。

- **New words tested:** 背后跟拍 through a turn and a dive (跟着它转弯、俯冲), 收翅俯冲, 一闪而过. The camera stopping above and behind the crane, so the crane is the foreground of the final city view.
- **Fallback:** if the crane morphs at speed, pull the camera back a little (白鹤身后稍远处) and drop the gap; keep the turn and the landing.

### F04 雪夜入窗 · 从城到人
- **Camera tag:** 屋脊滑行 · 入巷 · 穿窗
- **Route-critical:** start at rooftop height, not high sky (a shorter path gives the window pass more of the 15 s); a narrow lane lined with lit windows that leads to the end; a small building at the lane's end with a window pushed **open** (a gap to pass through, not a lattice); her back to the window. Light from a paper-shaded lamp, no 烛 or 火.
- **Foreground speed objects:** snowflakes coming at the lens; icicle-hung eaves on both sides of the lane; the window frame itself. PD options: snowy laundry poles, a shop sign board, a lantern (as light).
- **Camera and action block (165):** 先是镜头贴着覆雪的屋脊向前滑行，雪花迎面扑向镜头，接着向下一沉，钻进窄巷压低飞行，挂着冰凌的屋檐从镜头两边擦过，最后对准巷尾那扇推开的窗，减速穿过窗扇进到屋里。从屋脊高度开始，先快后慢，沿着巷子里一路亮着的窗光飞向巷尾，停稳在她身后的中景，她低头写字，灯在画面右侧，一个连续镜头，中间没有剪辑。停稳后只有窗外的雪和灯光还在轻轻动。
- **Full prompt (353):**

手绘 2D 动画，柔和水彩质感，温柔线条，雪夜青蓝映暖黄窗光。雪夜的都城覆着薄雪，一条窄巷里的窗户亮着暖黄的光，巷尾小楼上有一扇推开的木窗。屋里一位年轻女子，乌黑长发挽成一个低低的发髻，只插一支素银簪，穿月白色立领长袄，背对窗户坐在案前，案上一盏纸罩灯。巷子里没有人。先是镜头贴着覆雪的屋脊向前滑行，雪花迎面扑向镜头，接着向下一沉，钻进窄巷压低飞行，挂着冰凌的屋檐从镜头两边擦过，最后对准巷尾那扇推开的窗，减速穿过窗扇进到屋里。从屋脊高度开始，先快后慢，沿着巷子里一路亮着的窗光飞向巷尾，停稳在她身后的中景，她低头写字，灯在画面右侧，一个连续镜头，中间没有剪辑。停稳后只有窗外的雪和灯光还在轻轻动。声音：风雪声，进屋后变成毛笔落在纸上的沙沙声。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。

- **New words tested:** 向下一沉, 钻进窄巷, 压低飞行, 迎面扑向镜头, 先快后慢, 穿过窗扇.
- **Fallback:** stop outside: 最后减速停在推开的窗前，隔着窗框看到她的背影. This still lands the reveal and avoids the interior. If the pass must happen, chain two clips with a shared frame at the window (camera-paths-no-3d.md, option 6).

### F05 青绿长卷 · 横移
- **Camera tag:** 侧面横移 · 三层视差 · 穿雾
- **Route-critical:** three depth layers named apart (near branches, middle village and waterfall, far peaks), so the speeds can differ; a waterfall mist the camera passes through; the river at the end.
- **Foreground speed objects:** pine branches and bamboo leaves in the near layer; the waterfall mist. PD options: a wooden bridge rail, a flowering branch, a cliff edge.
- **Camera and action block (157):** 先是镜头在半山腰从左向右慢慢横移，接着加快，穿过瀑布的水雾，画面一白，最后冲出水雾，一边横移一边降到江面上方。侧面横移，近处的松枝和竹叶飞快地从镜头前划过，中间的山村慢慢移过，远山几乎不动，最后减速停稳在大江上空，江面占画面下半部，帆船在画面右边三分之一，一个连续镜头，中间没有剪辑。停稳后只有江水和帆还在轻轻动。
- **Full prompt (314):**

手绘 2D 动画，柔和水彩质感，温柔线条，青绿山水映淡金天光。清晨，青绿山水长卷一样的世界：近处是松枝和竹叶，中间是山腰的山村、木桥和一道瀑布，远处是青绿山峰，山脚下一条大江，江上有帆船。画面里没有人，也没有动物。先是镜头在半山腰从左向右慢慢横移，接着加快，穿过瀑布的水雾，画面一白，最后冲出水雾，一边横移一边降到江面上方。侧面横移，近处的松枝和竹叶飞快地从镜头前划过，中间的山村慢慢移过，远山几乎不动，最后减速停稳在大江上空，江面占画面下半部，帆船在画面右边三分之一，一个连续镜头，中间没有剪辑。停稳后只有江水和帆还在轻轻动。声音：瀑布声，风吹竹林声，江上的水声。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。

- **New words tested:** layered parallax spelled out (近处飞快, 中间慢慢, 远山几乎不动), 画面一白 (the mist white-out is also a safe place to cut if this has to be chained), 一边横移一边降.

## 4. Optional: F05b, a hanging scroll instead of a handscroll

A sideways handscroll is the weakest fit for a 9:16 frame: the frame shows little horizontal extent, the move is lateral in a tall picture, and a truck with no subject is the one K-test move we have not proven. The vertical equivalent is the 立轴 (hanging scroll): the same 青绿 world read top to bottom, on 降镜, which worked in K08. I'd run both and keep the better one.

- **Camera tag:** 降镜 · 沿瀑布俯冲 · 立轴
- **Route-critical:** an old pine leaning out from the peak; a long waterfall from the peak down; a village on the mountainside beside it; the river at the foot.
- **Foreground speed objects:** pine needles at the start; spray and cliff pines along the waterfall.
- **Full prompt (316):**

手绘 2D 动画，柔和水彩质感，温柔线条，青绿山水映淡金天光。清晨，一幅竖着展开的青绿山水立轴：峰顶云中有一棵探出崖边的老松，一道长长的瀑布从峰顶落下，山腰有山村和木桥，山脚是一条大江，江上有帆船。画面里没有人，也没有动物。先是镜头从峰顶老松的枝叶间慢慢探出，接着贴着瀑布向下俯冲，水花和崖边的松枝从镜头旁飞快掠过，最后经过山腰的山村，降到江面上方，慢慢减速。降镜，从峰顶的近景开始，先慢后快，越接近江面越慢，最后停稳在江面上方的远景，江面占画面下半部，帆船在画面右边三分之一，一个连续镜头，中间没有剪辑。停稳后只有瀑布和江水还在轻轻动。声音：瀑布声，松风，江上的水声。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。

- **New words tested:** 降镜 stretched to 15 s with a speed curve (先慢后快, 越接近江面越慢), 从…枝叶间探出 as a frame-within-frame opening.

## 5. For the merge

- **Budget:** style line about 31 + sound and no-voices about 50 to 55 + my block 157 to 193 leaves about 175 to 210 for the PD's scene sentence under the 450 cap. In F03 and F04 the character lines (crane about 23, woman about 45) also sit in the scene sentence and count against the PD's share. If the merge runs over, cut the sound line to one sound before cutting route words.
- **Keep the route-critical items** from each shot above in the PD's scene sentence, in the order the camera meets them. Variety should go in the zones the camera passes, not in the gap or the landing target, which need to stay simple.
- **QC for the next sheets:** besides "no cut, whole path, settles", check that something passes close to the lens in the fast beat, that height changes at least once, that the horizon comes back after the dive, and that the landing is off-centre.

## 6. Flags outside my lane

- **"人物和动物都不再动" probably invites animals.** In a shot with no people or animals, the held-ending line names both, and F02 grew animals in the street (and one in a boat). I've removed it and added an explicit "画面里没有人，也没有动物" (the lenggong 01 wording).
- **Fire words in the current prompts:** F03 has 灯火 twice, F04 has 烛光 and 烛台. Both break the no-fire rule; replaced with 灯光 and a paper-shaded lamp.
- **Counting words in the current prompts:** 两排, 两侧 (F02), 两座 (F03), 二楼 (F04). Removed.
- **The F02 jump was a script problem:** canal then street with no way between them. Any route that changes place needs a connecting turn or rise in the text.
- **F01's semi-3D drift:** the long overhead stretch over rows of roofs is where it looks most like a render. The oblique end angle and the kept horizon should help, but the style anchor is the stylist's and PD's call.
- **Lengths:** shots.yaml has time 0 to 14 for each shot while the docs say 15 s. Worth checking which one Studio sends.
- **Camera tags** above are clean Chinese for the `camera` field, so no English goes into the prompt through "Camera: <field>."
