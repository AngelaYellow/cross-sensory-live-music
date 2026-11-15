---
name: "晴天 · 关键帧评审"
description: "本地离线、作品优先的暗色展签式关键帧比较界面"
colors:
  bg: "#16181a"
  surface: "#202325"
  line: "#3a3e40"
  text: "#edece7"
  muted: "#aeb3b2"
  gold: "#dfc18c"
  pass: "#a9d5c4"
  fail: "#efb29b"
  recommendation: "#1c2021"
  dialog: "#191c1e"
  image-black: "#000"
  scrollbar: "#717878"
typography:
  body:
    fontFamily: '"Microsoft YaHei","PingFang SC",system-ui,sans-serif'
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.75
  label:
    fontSize: "13px"
    lineHeight: 1.75
  caption:
    fontSize: "12px"
    lineHeight: 1.75
spacing:
  compact: "8px"
  label-gap: "12px"
  regular: "16px"
  section-inset: "18px"
  column-gap: "24px"
components:
  button:
    backgroundColor: "transparent"
    textColor: "{colors.text}"
    typography: "{typography.body}"
    padding: "8px 14px"
  link:
    textColor: "{colors.gold}"
  recommendation:
    backgroundColor: "{colors.recommendation}"
    padding: "8px 14px"
  status-pass:
    textColor: "{colors.pass}"
  status-fail:
    textColor: "{colors.fail}"
  dialog:
    backgroundColor: "{colors.dialog}"
    textColor: "{colors.text}"
    width: "min(1450px,96vw)"
---

# Design System: 晴天 · 关键帧评审

## Overview

**Creative North Star: "暗中性展签"**

当前界面用深灰底、细分隔和稳定编号组织作品，浅金指出可点击入口与推荐信息。图像是主要视觉材料；界面文字解释章节状态、候选差异及预评审理由，避免用页面装饰替代作品本身。此名称概括已实现结果，不新增一个等待批准的设计方向。

这是基于实际构建的记录：以 [评审页.html](评审页.html) 的内嵌 CSS、HTML 和脚本为准，并核对 [桌面首屏](logs/ui/desktop-top.png)、[桌面章节](logs/ui/desktop-chapter.png)、[手机详情](logs/ui/mobile-dialog.png) 及 [功能记录](logs/ui/verification.json)。用户授权直接实现；不存在已批准的网页概念图，因此不宣称像素对齐某张 comp。方向脚本 key c65c7a6d 只有会话补充陈述，原始输出与 QUALITY BAR card 未保存，不能据此认证设计上限。finish_verdict.md 的 ship 仅覆盖先前列出的六项界面修复。

**Key Characteristics:**

- 暗中性底色、平面展位、真实图像及克制的浅金强调。
- 同一章节内并列比较方向，窄屏按相同顺序纵向阅读。
- 编号、时间、评分与完整状态文字可核对；通过状态有明确文字。
- 资料与播放器可展开，图像可进入原生详情对话框。
- 单文件 HTML 配合相对路径图片、音频；无网络字体或外部脚本依赖。

## Colors

色彩以低饱和中性色托住黑底作品，功能性强调与图像自身的发光色分工明确。前置 YAML 记录实际 CSS 色值；下文只说明其角色。

侧车 .impeccable/design.json 的八级色带由实际色值的 OKLCH 色相／色度推导，只供设计面板预览，并非页面已实现的色阶或新增规范；组件示例摘录现有样式，不构成独立运行的评审页。

### Primary

- **浅金（gold）**：章节和文件链接、推荐标记与分数、按钮悬停边线、键盘焦点及文字选中底色。实际用途不只推荐，不能将其误记为仅推荐专用。

### Neutral

- **炭灰（bg）**：页面底色，同时作为选中文字的深色。
- **表面灰（surface）**：滚动条轨道；页面主体并未为每幅作品包裹一层实体卡片。
- **分隔灰（line）**：章节、资料、按钮、推荐块底部及评分条目的细边界。
- **暖白（text）**：标题、正文与主要动作文字。
- **雾灰（muted）**：辅助说明、编号、时间和次要标签。
- **推荐暗灰（recommendation）**：整章推荐说明的低对比底面。
- **详情暗灰（dialog）**：详情内容及吸顶工具条。
- **作品黑（image-black）**：图像容器与详情图背景。
- **滚动灰青（scrollbar）**：滚动条滑块。

### Status

- **浅灰绿（pass）**与**浅陶粉（fail）**：候选通过／未通过文字及详情总分。详情标题的状态文字使用 muted，并未按结果染色。
- 状态总是配“通过”“未通过”或“预评审…”文字，颜色不是唯一辨认线索。

## Typography

**Body Font:** 当前使用本机 Microsoft YaHei、PingFang SC、system-ui、sans-serif 回退链，无字体下载。

字号层级是实用的中文评图工具层级。普通段落宽松，密集证据使用较小字号；编号、时间和候选分数在相应位置启用等宽数字。当前标题继承系统字体，这是离线构建的事实，尚未建立专用品牌展示字体，不将其提升为未来新页面的品牌字形要求。

### Hierarchy

- 页面主标题：桌面 42px、手机 38px，字重 600，行高 1.35，字距 .02em。
- 页面副标题：桌面 25px、手机 19px，字重 400；手机另起一行。
- 章节标题：桌面 30px、手机 26px；方向标题 19px，均为 600 / 1.35。
- 正文采用前置 body token；首屏简述为桌面 16px、手机 15px。
- 元资料、章节时间与解释常用 label；推荐图标签常用 caption，候选缩略图标签为 11px。
- 详情标题为桌面 18px、手机 15px；评分数值 21px，评分名称 12px / 1.6。

## Layout

主容器居中，最大宽度 1600px。桌面左右内边距 40px；宽度不大于 1000px 时为 24px；不大于 720px 时为 18px。最终桌面顶部内边距为 30px、手机为 24px；首屏已压缩资料与音频区，使 1440 × 1000 截图底部可识别三个方向的实际图像。这里记录该视口的结果，不承诺每个屏幕尺寸都在首屏容纳作品。

每章方向区为三列等宽网格，常规列距 24px，在 1000px 以下变为 16px；720px 以下转单列，方向间距 32px。每个方向内部的候选缩略图仍为两列，行／列距为 14px / 12px。主图与缩略图均用 16:9 展示框和 contain 保留整图，不用裁切填满。

意象说明与音频播放器桌面为两列，手机为单列。章节导航和顶部音频链接自然换行。表格容器允许局部横向滚动；主页面在已测桌面 1440px、手机 390px 中均无横向溢出。

详情窗宽度使用前置 dialog token，最大高度 94vh，可内部滚动；工具条吸顶。桌面图像最高 66vh，手机取消该限制。评分桌面为六列，手机为三列。标题中的图号／分数与状态分别成块，状态完整换行，不拆成孤字。

## Elevation & Depth

界面未使用 box-shadow。层次由图像黑底、低对比暗面、细边线和留白建立。详情使用原生模态层和深黑半透明背景（#000d）；该遮罩是模态功能，不是卡片阴影。无过渡动画、入场动画或自动平滑滚动。

滚动条与文本选中配色已在源码实现；当前截图未主动触发选中状态，不能将这项写成截图实测。侧车只记录这些扩展行为，不将阴影或动画虚构为现有 token。

## Shapes

整体是平直矩形与细线：按钮、推荐块、图像框和详情窗没有装饰性圆角；正文展位也没有圆角卡片壳。常规边界为 1px。推荐说明使用中性底部分隔，不恢复已移除的金色侧条。图片保留自身的透明薄膜、粒子及光丝形态，UI 不另造这些材质。

## Components

### Buttons

透明底、正文色、细中性边框，常规内边距使用前置 button token。推荐入口缩为 4px 10px；详情关闭按钮为 6px 13px。悬停边框转浅金。按钮、链接和 summary 的 focus-visible 均为 3px 浅金轮廓、外偏 4px；未定义独立 active 或 disabled 外观。动作使用“查看 + 图号”“上一张”“下一张”“关闭”等文字，无自造 Unicode 图标系统。

### Navigation and Links

顶部章节导航为可换行的文字锚点；桌面 14px、手机 12px，无常驻选中态或吸顶导航。普通文件链接保留下划线，偏移 4px。两条“68 BPM 音频”“136 BPM 音频”链接始终出现在顶部音频区，播放器收在其下的 details 中。

### Disclosure and Audio

整曲意象、章节时间、方向解释、章内依据使用原生 details / summary，资料不必占据初始视口。播放器为浏览器原生 audio controls，宽度 100%、高度 38px，preload 为 metadata，不自动播放；开始播放其中一条会暂停另一条。它们是同一原速曲目的不同滴声密度版本。

### Image Exhibits and Recommendations

每个方向先展示推荐大图、推荐编号／分数与理由，再列出全部候选缩略图。图像本身是 button，可用键盘触发；aria-label 含图号与预评审信息。52 个主页面图像元素是 40 张独立候选加 12 个推荐重复展示，不代表生成了 52 张作品。未通过候选继续显示分数与理由。

整章推荐块为轻微提亮的平面说明，包含浅金标签、图号按钮、分数及文字。它不改变原始图片，也不覆盖未通过状态。

### Detail Dialog

原生 dialog 通过 showModal 打开，展示图号、总分、预评审状态、大图、位置计数、A–F 六项评分、理由、改进建议与完整提示词。提示词 details 默认展开。支持上一张／下一张和左右箭头循环切换，关闭按钮及 Esc 关闭；关闭后脚本将焦点返回触发按钮。“打开原图”在新标签打开相对路径原图。

[功能记录](logs/ui/verification.json) 证实两个测试视口的切图、Esc 关闭和音频播放正常，图片无加载失败、无脚本错误与远程请求；焦点返回来自源码核对，未单列为功能日志中的实测项目。

## Do's and Don'ts

### Do:

- **Do** 保留图片的完整比例、编号和状态，并让同章方向可直接比较。
- **Do** 用原生展开与详情承载长资料，保留顶部两条清楚命名的音频入口。
- **Do** 为键盘可操作的按钮、链接和 summary 保留清晰焦点轮廓。
- **Do** 将通过／未通过、评分及推荐明确称为预评审，保持用户最终选择的边界。
- **Do** 保持图片、音频与文档的相对文件路径，随 HTML 一同保留所需目录。

### Don't:

- **Don't** 为狭窄屏幕硬塞三列方向，或裁掉作品以填满图框。
- **Don't** 用纯颜色替代状态文字，或隐藏未通过候选与已记录缺陷。
- **Don't** 恢复已清除的装饰性页首小标签、推荐金色侧条和 Unicode 操作图标。
- **Don't** 将图像生成缺陷、静态可粒子化判断或六项界面修复的 ship 扩写为用户批准、Unity 实现或整页无缺陷认证。

