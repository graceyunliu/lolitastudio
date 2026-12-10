---
library_setting: period
---

## 《九万字》视觉测试总结

### 最终选择：Style B — Stylized Cinematic Realism

中文可定义为：

**电影化国风幻想写实**  
或  
**山水意境仙侠 CG + 风格化电影写实**

Style B 不是完全的真人电影写实，也不是明显的游戏 CG。它位于两者之间：人物依然可信、有真实重量，但画面允许更诗意、更神话化的光线、天气和空间表现。

### Style B 的核心描述词

**人物**

- Stylized-realistic Chinese characters
- 真实比例、轻度理想化的东方五官
- 自然表情与身体结构
- 柔和但不塑料化的皮肤
- 保留真人演员的情绪可信度
- 避免过度磨皮和游戏宣传片式美型

**服装**

- Practical-inspired ancient costumes
- 具有实物制作感的古代服装
- 清晰、容易识别的层次和轮廓
- 丝、纱、麻、玉、青铜等材质有区别
- 纹样和首饰克制，不堆砌游戏装备细节
- 衣料可以被风、雨和法术自然影响

**场景**

- Monumental shanshui-inspired environments
- 中国山水画式的空间层次和留白
- 数字绘景般的宏大世界尺度
- 近景具有触感，远景逐渐柔化、融入云雾
- 环境不必完全遵循游戏地图式的几何清晰度
- 重点是神话意境，而不是展示每一处模型细节

**光线**

- Controlled volumetric lighting
- 经过构图设计的体积光、轮廓光和雾中光线
- 冷暖对比克制
- Bloom 较弱，不让人物持续发光
- 光线服务于情绪和视觉焦点
- 同时要求皮肤、湿布、玉石、泥水等材质有可信反应

**天气与法术**

- Graphic but physically grounded elemental effects
- 雨、风、蒸汽和雷电具有可读的视觉形状
- 效果可以比真人电影更优雅、更有设计感
- 仍保留重量、方向和环境互动
- 不使用廉价的霓虹光束或手游式粒子轰炸

**整体质感**

- Painterly atmospheric depth
- Selective detail rather than uniform sharpness
- Muted cinematic color palette
- Restrained bloom
- Mythic but believable
- Soft cinematic surface detail
- No glossy mobile-game aesthetic

### 为什么它适合《九万字》

《九万字》的核心并不是纯粹展示神仙、法术或战斗，而是通过宏大的神话世界承载一种更私人、更哀伤的情绪。

Style B 最适合这种关系：

```text
人物情绪的真实
        +
神话世界的诗意
        +
天气与法术的视觉表现
        =
《九万字》的整体气质
```

如果采用 Style A 的完全真人写实，人物可能更接近传统古装剧，但山海经世界、神祇和元素法术容易显得像后期特效附着在真人素材上。复杂动作也更容易暴露生成错误。

如果采用 Style C 的完整游戏写实，动作和材质会更清晰，但画面容易变硬、变亮、变得过度精致，最终接近游戏预告片或角色宣传片。《九万字》需要的含蓄、苍凉和余韵会被削弱。

Style B 保留了两边最适合本片的部分：

- 人物足够真实，可以承载眼神、沉默和遗憾
- 世界足够风格化，可以容纳神话尺度
- 环境可以像数字山水画一样辽阔
- 风、雨、雷、电、蒸汽可以成为情绪的一部分
- 战斗可以适度风格化，减少真人接触动作的生成风险
- 画面与之前九尾狐视频的山水意境更统一
- 不会完全落入写实古装剧或游戏 CG 的既定类型

### 与九尾狐视频的连续性

之前的九尾狐成片可以概括为：

> **山水意境仙侠 CG、数字绘景、半写实神话环境，以及柔和的绘画式动态。**

Style B 可以自然继承这一世界：

- 九尾狐影片以环境和山水为主
- 《九万字》可以在同样的世界中加入更真实、更具表演能力的人物
- 两者共享云海、山峦、松树、雾气、暖金色天光和巨大空间尺度
- 《九万字》的战场可以更阴暗、更湿冷，但仍属于同一个神话宇宙

换句话说，Style B 不是推翻九尾狐影片的风格，而是将其从“神话山水绘景”推进为“可以承载角色表演和战斗的电影化神话现实”。

### 实验中选择 Style B 的具体原因

在三种风格测试中，我们观察到：

- Style A 更容易诱发自然主义动作。Wan 甚至让角色开始行走，尽管提示要求她保持不动。
- Style C 的环境细节更明确，但整体偏硬、偏锐，人物与场景更像游戏资产。
- Style B 的人物轮廓最稳定，服装和雾气的关系最优雅。
- Style B 的雷雨保持了威胁感，却没有完全压过人物。
- Style B 允许模型为纱衣、长发和蒸汽增加表现力，同时不需要追求严格的真人物理。
- Style B 在 Wan 和 Kling 中都得到相对稳定的结果，说明它并不依赖单一模型。
- 它在广角环境镜头和人物镜头之间具有更好的延展性。

### 推荐的正式风格说明

可将下面这段作为《九万字》的统一视觉规范：

> 《九万字》采用电影化国风幻想写实风格。人物以可信的中国演员比例和自然表演为基础，五官与肤质经过轻度风格化处理；服装保留实物制作感和清晰材质层次；环境结合中国山水画意境与电影数字绘景，以云雾、留白和大尺度空间建立神话感。光线采用克制的体积光、轮廓光与冷暖对比，避免过度 Bloom 和手游式高饱和效果。风、雨、雷电、蒸汽和法术具有清晰的视觉设计，同时保持方向、重量和环境互动。整体应当神话化但可信、诗意但不轻飘、精致但不光滑。

英文提示词核心可写为：

> Stylized cinematic Chinese mythological realism, believable Chinese characters with subtly idealized features, natural anatomy and restrained performances, practical-inspired ancient costumes, tactile silk, gauze, jade and bronze, monumental shanshui-inspired digital-matte environments, painterly atmospheric depth, selective detail, muted cinematic colors, controlled volumetric lighting, restrained bloom, graphic but physically grounded elemental effects, mythic yet believable, no glossy mobile-game aesthetic.

### 模型使用策略

- **Wan 3：**广角、战场、环境运动、运镜、风雨和大型法术
- **Kling v4：**近景、面部、人物身份稳定、安静表演和构图锁定

两者服务于同一个 Style B，而不是代表两种不同风格。这样，《九万字》可以在保持统一视觉语言的同时，针对不同镜头选择更合适的生成模型。