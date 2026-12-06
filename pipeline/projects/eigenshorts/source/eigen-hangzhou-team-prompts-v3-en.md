# Hangzhou team, third version: rewritten to Eigen's own guidance

Made 2026-11-22. The same 13 clips as the second version, rewritten after reading the recommendation in Eigen's API documentation and with prompt expansion turned off. English, ready for Studio. Earlier versions: `claude/eigen-hangzhou-team-prompts-v2.md` (Chinese, with the MiniMax H3 research) and `claude/eigen-hangzhou-team-prompts-v2-en.md`.

## What Eigen's documentation says
"填写画面描述，建议说清主体、场景、动作先后、镜头、光线与声音。可用中文或英文；不必自行按内部格式组织。" With expansion off, the model uses the description as written, and it must fit within 1,024 tokens.

The documentation's own example is about 50 Chinese characters: a cat walking down a wet alley, the camera following steadily, warm light on the water, soft dripping, no dialogue.

## What the team changed
- **Dropped the "10s, 9:16 vertical" opening.** Length and format are separate settings. With expansion off the model reads every word, so that string could end up treated as picture content.
- **Dropped the lists of negatives** ("no hands, no faces, no text", "no establishing shot", "no cuts"). Naming a thing can invite it into the frame. Each is replaced by a positive description ("the bowl sits alone on the table", "the camera stays close"). "No dialogue" stays, because Eigen's own example uses it.
- **Shorter.** The six realistic object clips are now about 620 to 720 characters, down from 750 to 910 (the editor asked for 400 to 600, so there is still room to trim). The stylized and big-character clips stay longer, because with expansion off the model no longer fills in a painting style for us.
- **Order of actions written out** where a clip has stages: first, then, finally. Clips whose whole point is slowness keep a single change.
- **Painting styles spelled out.** Each stylized clip names its ground, line, color and says it is flat two-dimensional hand-painted work.
- **Jingwei shows the bird again.** With only a pebble, nobody would know it is Jingwei.

The fixed sentence order, taken from the documentation: subject, scene, order of actions, camera, light, sound.

Not yet tested on Eigen: whether negatives really pull things into frame, and whether the unwanted opening shot came from the expansion step. Both are the team's working assumptions.

---

## H02 · Celadon crackle (青瓷开片) · 10 s
Hook: "This cup is singing. Listen."

```
A macro still-life film of a Longquan celadon tea bowl, fresh from the kiln, with a soft pale blue-green glaze. The bowl sits alone on a dark wooden table in a quiet room. First one fine crackle line appears at the rim; then it slowly branches and spreads toward the center; finally the whole glaze is covered in ice-like lines and the cracking stops. The camera stays close to the surface of the bowl in one slow, continuous push-in. A warm side light sweeps across the glassy glaze and shows the depth of each line. Each new crack makes a tiny clear "tink", like a wind chime, over quiet room tone; there is no dialogue.
```

## H03 · Batik out of the vat (蜡染出缸) · 10 s
Hook: "It comes out green. Wait for it."

```
A natural-light documentary film of a length of cotton cloth with white wax-resist patterns being lifted on a bamboo pole from a large wooden vat of dark indigo dye, under the eaves of a wooden house in a Guizhou mountain village. First the cloth rises out of the dye, yellow-green and dripping; then, as the air reaches it, it slowly turns deep blue from the top down; finally the white patterns stand out sharp against the blue. The camera holds steady in front of the cloth with a very slight push-in. Morning light passes through the wet fabric and shows the weave. A rush of water as the cloth leaves the vat, then single drops falling back into the dye, with distant birdsong; there is no dialogue.
```

## H04 · Incense seal (香篆) · 12 s, loops
Hook: "A clock you can smell."

```
A macro still-life film of a small grey-green Song dynasty style incense burner. Inside it, on a bed of smooth white ash, a continuous angular meander pattern is laid in light brown incense powder. One orange-red ember creeps very slowly along the line of powder, leaving a pale grey trail of ash, while a thin thread of blue-grey smoke rises straight up and spreads out only high above. The camera makes one slow, continuous arc around the burner. Soft window light shows the fine grain of the ash and the layers of the smoke against a dark wooden table. A very faint burning crackle runs throughout, with one distant wind chime late in the shot; there is no dialogue.
```

## H05 · Alone on the cold river (独钓寒江雪) · 10 s, ink-wash animation
Source: Liu Zongyuan, "River Snow". Hook: "The loneliest 20 words ever written."

```
A two-dimensional hand-painted Chinese ink-wash animation, flat and not photoreal, not 3D. On a cream rice-paper ground, pale washes of ink form a cold river and distant mountains under heavy snow, and the large empty areas of bare paper are the snow. In the lower third, in dark ink with dry-brush strokes, floats one small boat carrying an old man in a straw cape and a wide bamboo hat, seen from behind, fishing. Flecks of snow drift down, and the fishing line makes one tiny ink ripple on the water that slowly bleeds outward. The camera pushes in very slowly toward the boat in one continuous move. Ink only, black and grey on cream, no color, with visible brush strokes and soft bleeding edges. Very soft falling snow throughout, one small water sound as the ripple appears, a distant gust of wind; there is no dialogue.
```

## H06 · The moon in a bowl (碗里的月亮) · 7 s
Source: Li Bai, "Quiet Night Thought". Hook: "Same moon. Wrong side of the planet."

```
A cinematic night scene, seen from directly above, of a white porcelain bowl full of clear water on the iron fire escape of an old New York apartment building. The water holds the reflection of a complete full moon. A light breeze passes; the reflection trembles and breaks into pieces of silver light, then slowly gathers back into one round moon. The camera is fixed and still. Beyond the rim of the bowl are soft out-of-focus iron bars and the warm yellow lights of the distant city; the moonlight is a cool silver-white. One soft sigh of wind through the bars as the reflection trembles, with low distant traffic; there is no dialogue.
```

## H07 · One cup? (能饮一杯无) · 10 s
Source: Bai Juyi, "An Invitation to Liu Shijiu". Hook: "The original 'it's snowing, come over' text."

```
A cinematic indoor still life by a window on a winter evening. Charcoal glows red inside a small red clay stove; a rough pottery wine jug warms on top of it, and two small empty wine cups stand beside it. A thread of white steam rises from the mouth of the jug. The camera moves slowly, in one continuous shot, from the stove toward the window glass, where the sky outside is grey-blue and the first snowflake drifts down, then more and more. Orange light from the charcoal glows on the jug and the rims of the cups, and a thin mist covers the inside of the glass. A soft charcoal crackle and the faint simmer of wine, then a deeper hush as the snow begins; there is no dialogue.
```

## H08 · A branch of spring (聊赠一枝春) · 10 s
Source: Lu Kai, "To Fan Ye". Hook: "He had nothing to send. So he mailed spring."

```
A cinematic early-morning scene on the snowy front steps of a Brooklyn brownstone. A plain cardboard box sits on the steps with its flaps half open. The wind lifts one flap a little further, and inside lies a single branch of red plum blossom wet with dew, a few flowers open and two or three still in bud; one petal drops onto the snow. The camera pushes in slowly toward the box and rises slightly, in one continuous move, ending close on the branch. Cold morning light falls on the petals and the snow crystals; the only colors are the white of the snow, the tan of the cardboard and the red of the blossom. A soft scrape of cardboard in the wind, quiet street ambience, one distant bird call; there is no dialogue.
```

## H09 · The winged fish flies at night (文鳐鱼夜飞) · 10 s, gongbi painting
Source: Classic of Mountains and Seas, Western Mountains. Hook: "A fish with wings, described over 2,000 years ago." If it fails twice, the team would swap in a gongbi koi.

```
A two-dimensional hand-painted animation in the style of a Chinese gongbi painting on silk, flat and not photoreal, not 3D. On a deep blue silk ground, rows of waves are drawn in fine even outline, and a pale gold full moon hangs above. A wenyao fish glides along the wave crests: the body of a carp with blue-green patterned scales, a white head, a red mouth, and a pair of bird's wings spreading from its sides, every feather drawn in fine line. It slowly beats its wings once and glides from the left of the frame to the right, its wingtips raising a thin line of white spray. The camera tracks slowly sideways with it in one continuous move. Azurite blue and malachite green mineral colors laid flat with soft gradation, touches of gold, no cast shadows. One soft wingbeat and the rise and fall of the sea; there is no dialogue.
```

## H10 · Jingwei fills the sea (精卫填海) · 7 s, woodblock illustration
Source: Classic of Mountains and Seas, Northern Mountains. Hook: "She is filling the sea. One pebble at a time."

```
A two-dimensional animation in the style of an old Chinese woodblock book illustration, flat and not photoreal, not 3D. On a yellowed page, the sea is drawn as rows of carved ink line patterns, thick and thin, with a faint wash of pale color. First the small outline of a bird crosses the top of the page: like a crow, with a patterned head, a white beak and red feet, carrying a pebble in its beak. Then the pebble falls from its beak. Finally it enters the sea and raises a small ring of line-drawn ripples that widen ring by ring until the wave pattern covers them. The camera is fixed and still. The paper shows its fibers and age, and the ink lines have the slightly rough edge of woodblock printing. A single "plop" as the pebble hits the water, the sea throughout, one bird call fading away; there is no dialogue.
```

## H11 · The seal: 山 · 7 s
Source: Chinese seal carving (Xiling Seal Society, Hangzhou). Hook: "One stamp. 3,000 years of signatures."

```
A macro still-life film, seen from directly above, of a square stone seal on a sheet of cream rice paper that lies flat on a dark wooden desk. First the seal is pressed firmly onto the center of the paper; then it holds still for a moment; finally it lifts straight up and leaves a square vermilion-red impression containing the single Chinese character "山" in red lines, its three vertical strokes and one base stroke clear, complete and centered, filling a large part of the frame. The red seal paste is slightly wet and glossy and slowly sinks into the paper fibers. The camera is fixed with a very slight push-in. Side light shows the texture of the paper and the thickness of the paste. The rest of the paper is blank. A faint sticky peel as the seal leaves the paper, over quiet room tone; there is no dialogue.
```

## H12 · Water calligraphy: 永 · 10 s
Source: Chinese calligraphy, the Eight Principles of Yong; ground calligraphy written in water in parks. Hook: "Written in water. Gone in ten seconds."

```
A documentary-style early-morning film, seen from directly above, of one large Chinese character "永" freshly written in clear water on the grey stone paving of a city park. It is in regular script, its strokes clear, complete and centered, filling a large part of the frame, dark and shining with water. Sunlight slowly moves across the stone, and the water strokes begin to fade and dry from their thinnest parts, vanishing stroke by stroke until only a faint trace remains. The camera is fixed and still. The grain and joints of the stone are sharp, and soft tree shadows sway at the edge of the frame. The rest of the paving is bare stone. Morning birdsong and the distant footsteps of a runner passing; there is no dialogue.
```

## H13 · Shadow puppet: the nine-tailed fox (皮影九尾狐) · 10 s
Source: Huaxian shadow puppetry, Shaanxi. Hook: "Before cinema, there was this."

```
A traditional Chinese shadow puppet play filmed straight on, flat and two-dimensional. A white cloth screen, lit from behind by warm yellow lamplight, fills the frame. On it is the flat side-on figure of a nine-tailed fox puppet cut from translucent donkey hide, dyed vermilion, dark green and bright yellow, covered in fine pierced patterns, with jointed parts moved by thin bamboo rods. First the fox lifts its head; then its tails open behind it one at a time, from one tail to nine, like a fan unfolding; finally all nine sway gently together. The camera is fixed and frontal. The lamplight flickers slightly, the cloth shows its weave, and the edges of the puppet are softly blurred. One crisp wooden clapper beat each time a tail opens, with a faint rustle of cloth behind the screen; there is no dialogue.
```

## H14 · Paper-cut: Bifang (剪纸毕方) · 10 s
Source: Yuxian paper-cutting, Hebei; Bifang from the Classic of Mountains and Seas. Hook: "Some people hang wreaths. We hang this."

```
A cinematic winter window scene: a frosted window pane, and beyond it, out of focus, a snowy New York street. A folded red paper-cut rests against the glass. First it slowly unfolds; then it flattens against the pane and becomes the image of a Bifang bird, with the body of a crane, a single leg, and wing edges cut into the shape of flames. Finally the snowy light from outside shines through the cut-out spaces. The camera pushes in slowly in one continuous move. The red paper shows a fine grain and clean knife cuts, its pierced edges glow in the backlight, and snowflakes fall slowly beyond the glass. A soft papery rustle as it unfolds, and the hushed sound of a snowy street outside; there is no dialogue.
```
