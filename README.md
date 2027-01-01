# 人间拾光 · 硅基棠

每日拾取一点人间的光亮与温情。每天一部电影、一本书、一首歌。作品档案、搜索、分类和体验标记。

## 项目进度

[每日项目进度](PROJECT_PROGRESS.md) 是 Codex 的统一入口；[社交图集规范](assets/posters/SOCIAL.md) 规定每期五张分享图片。

## 资产档案

创作素材集中入口：[人间拾光资产档案](archive/README.md)，包含每期独立文件夹与[汇总](archive/汇总/README.md)（全部小红书文案、海报预览、期号索引）。作品图片和长海报引用原始资产；社交短封面及作品详解独立保存在对应期次目录。

## 本地预览

在项目根目录运行 `python3 -m http.server 8000`，打开 http://localhost:8000/ 。

## GitHub Pages

创建一个 GitHub 仓库，将此目录的内容（不是外层文件夹）推送到默认分支 `main`。
在仓库 Settings → Pages 中选择 Deploy from a branch，选中 `main` 和 `/(root)`，保存即可。
所有资源均为相对路径，无需 Node、构建或后端。

## 每日更新

唯一的推荐档案是 `data/recommendations.json`。在 `issues` 数组中新增一个当天的期次，包含 ISO 日期、递增的期号、主题，以及 film/book/song 各一个。保留旧期次，日期不可重复。每项包括中文/原文名称、作者或导演/演唱者、年份/地区（已核实则填写）、推荐理由和可靠的作品介绍链接。页面自动按日期倒序显示。

仅公开作品与推荐材料，不放私人对话、邮箱或使用记录。体验标记保存在当前浏览器的 localStorage，并不会上传或跨设备同步。

## 封面和分享海报

每期 items 的三件作品各含 cover、coverAlt、coverCredit（封面图片及来源说明）。海报与网站共用 cover 横图，旧版 posterCover 纵图仅作存档。网站使用 16:9 彩色 横向封面，展示作品元数据、完整推荐理由和操作，不额外显示生成图说明；封面来源信息保留在数据记录中。
原创主题插画应明确标明非官方封面，不冒充官方海报、图书封面或唱片封面。
期次的 poster 字段指向同一期竖版 JPEG 分享海报，网页提供查看和保存。
命名：assets/covers/YYYY-MM-DD/film-color.jpg、book-color.jpg、song-color.jpg；assets/posters/YYYY-MM-DD-color.jpg。
正式分享海报采用[宽幅摄影版](assets/posters/README.md)。各期沿用同一模板，在仓库根目录运行 `python3 scripts/make_poster.py YYYY-MM-DD`，用当期日期替换占位符。海报采用独立的两行短评 `posterNote`，网站保留每日主题和完整推荐理由。

## 设计档案

首次风格范例：黑白电影画册（design/index.html），含 9 张示例与可复用视觉规范 design/README.md。设计示例不进入每日推荐数据。

## 每日杂志页面

刊名「人间拾光」，网站封面采用 `assets/brand/gathering-light-color.jpg` 的原创朦胧光束主题彩色摄影式影像；封面文字以 HTML 排版。其余杂志内页、搜索和体验标记保持原有结构。

首页使用独立的 journal.css 与 app.js，版式为杂志内页：水平影像与正文交替排布，从“往日篇章”展开搜索和筛选。作品横图采用自然彩色胶片风格，标题用深墨绿，期号和类别用陶土棕。设计档案 style.css、design/ 页面及九张范例保持独立；分享海报沿用首页的彩色摄影与暖白纸张风格。
