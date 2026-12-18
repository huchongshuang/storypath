# StoryPath 使用说明

[English](USER_GUIDE.md)

StoryPath 为新加坡**牛车水（Chinatown）**和**甘榜格南（Kampong Gelam）**规划遗产步行路线。你描述想看什么，它会从遗产知识图谱里挑选地点，在地图上排出一条带时间表的步行路线。

- **路线规划：** https://huchongshuang.github.io/storypath/
- **知识图谱浏览：** https://huchongshuang.github.io/storypath/storypath/kg/

电脑和手机的浏览器都能用，不用安装，也不用注册。界面是英文的，但需求可以用中文写。

> StoryPath 是研究原型。开放时间和停留时长是估计值，出发前请先核实。

---

## 1. 规划一条路线

1. 打开路线规划页。
2. 在 **What would you like to see?** 里用自己的话描述行程，中文、英文都可以。最好写清楚：
   - 有多少时间、几点出发，比如「下午三小时」「上午 10 点开始」；
   - 从哪里出发、在哪里结束。可选的地铁站有 Chinatown、Telok Ayer、Maxwell、Outram Park、Bugis 和 Nicoll Highway；
   - 对什么感兴趣，比如会馆、清真寺、寺庙、美食、手工艺、建筑、戏曲、马来文化等；
   - 有什么限制，比如走得慢、不想走太多路、中途要吃饭、哪些地方不想去。
3. 选择 **Story style（讲述方式）**：
   - **Follow one community in depth（深入一个社群）：** 相邻两站有共同的社群、祖籍地或传统，比如一路走广府会馆和粤剧场所。
   - **Contrast cultures side by side（对照多元文化）：** 相邻两站属于不同社群，而且彼此比邻或有交集，比如相隔几十米的福建庙、印度穆斯林圣祠和兴都庙。路线还会尽量覆盖更多的文化。
   - **Decide from my request（按需求自动判断，默认）：** 系统根据你的描述来选。写了「多元文化」「多样性」「不同文化」这类词，会选对照多元文化。
4. 也可以直接点 **Try:** 后面的示例。
5. 点 **Plan route**，几秒钟后出结果。

例如：「带父母逛半天，他们走得慢，喜欢清真寺和马来文化，从武吉士（Bugis）地铁站出发，不想走太多路。」

## 2. 看结果

**左侧面板**

- **汇总：** 开始和结束时间、步行距离、与兴趣的匹配度，以及相邻站点之间故事衔接的紧密程度（coherence）。
- **行程：** 每一站的到达时间、类型、停留时长和推荐理由。站与站之间的灰色小字是步行时间和距离。
- **Details：** 展开后能看到简介、得分、和上一站在知识图谱里的关联、地址、经纬度、地图链接和资料来源。
- 点某一站，地图会跳到那个位置。

**地图**

- 蓝线是沿实际人行道路的步行路线。
- 带编号的是路线上的站点，灰点是其他遗产地点。鼠标移到任意一个点上会显示名称。
- 点编号会弹出这一站的时间、地址、经纬度，以及 OpenStreetMap 和 Google Maps 的链接。

左下角的 **Write a narrative for this route** 会让 AI 只根据路线里的资料写一段导览文字。这个功能需要先接入 AI 模型，见第 5 节。

## 3. 调整方案

打开 **Constraints** 标签页，可以看到系统从你的需求里理解出的条件：

- **Hard constraints（硬约束）：** 必须满足的条件，包括时间、起终点、街区、步速、步行上限、最多站数、用餐、主题和故事链。
- **Preferences（偏好）：** 各类兴趣的权重滑块（历史、宗教、美食、手工艺等），以及连贯性、多样性和节奏。

改完后点 **Re-optimise** 重新规划。

小提示：
- 路线太短或提前结束：调大 **Max walking (km)** 或 **Max stops**。
- 想两个街区都去：两个街区都勾上，再勾 **A stop in each precinct**。两个街区相距约 3 公里，步行大约 40 分钟。
- **Themes（主题）：** 比如「Hawker Culture」（小贩文化）、「Cantonese community」（广府社群），会要求路线里至少有一个和该主题相关的地点。
- **Story chain（故事链）：** 要求每一站都和上一站在知识图谱里有关联。
- **Story style（讲述方式）：** 在 Preferences 里也可以切换「深入一个社群」和「对照多元文化」。对照模式下，每一站的详情会写出它属于哪个文化、和上一站是什么关系，比如「兴都庙和印度穆斯林清真寺同在桥南路」。

## 4. Compare（对比）标签页

系统会用几种方式重新规划同一个需求，并画成图：

- **baseline（基线）：** 只看每个地点自身的得分；
- 其余版本：越来越看重站点之间的关联。

点图上的点或表格里的一行，就能查看那条路线。这一页展示的是知识图谱带来的差别。

## 5. 接入 AI 模型（可选）

不接模型时，系统用关键词解析你的需求，能用但理解比较粗。接入模型后理解更准确，还能生成导览文字。

1. 点右上角的按钮（显示 **No LLM · keyword parser**）。
2. 在 **Provider** 的「Use your own API key」分组里选一个服务商，比如 OpenAI、Anthropic（Claude）、Google Gemini、DeepSeek、通义千问（Qwen）、Mistral 或 OpenRouter。
3. 粘贴你的 **API key**。大多数服务商的模型和接口地址会自动填好；**Get a key** 链接会跳到该服务商申请 Key 的页面。
4. 点 **Test**，显示 **Connected ✓** 后点 **Save**。
5. 只有希望关掉网页后还记住 Key 时，才勾选 **Remember on this device**。

关于 Key 的安全：
- Key 只保存在你自己的浏览器里，只会发给你选的服务商，不会发给 StoryPath 或 GitHub。
- 建议使用设了消费上限的 Key，不要在公用电脑上保存。
- 点 **Forget key** 可以把它从浏览器里删除。

如果 **Test** 提示 *couldn't reach the provider from this browser*，说明这家服务商不接受网页直接调用。换一家试试，或者请网站维护者部署服务端代理（见文末的开发者说明）。

## 6. 知识图谱浏览页

https://huchongshuang.github.io/storypath/storypath/kg/

- 每个点代表一个地点、社群、传统、人物、祖籍地或事件，连线代表它们之间的关系。
- 可以按名称搜索，也可以按街区、节点类型或证据类型筛选。**Source-stated** 表示有文献来源直接说明；**rule-derived**（规则推导）和 **to verify**（待核实）是推断出来的关系，还需要验证。
- 点一个点，可以查看它的详情、关联关系和每条关系的来源。

## 7. 常见问题

| 问题 | 解决办法 |
|---|---|
| 提示「The data file can't be loaded…」 | 你是直接双击打开了下载的文件。请改用在线链接，或者在 `storypath` 文件夹里运行 `python -m http.server`，再打开 `http://localhost:8000` |
| 地图是简单示意图，不是真实地图 | 地图图块没加载出来（没联网，或网络屏蔽）。路线照常可用，只是连线是直的 |
| 路线太短或提前结束 | 在 **Constraints** 里调大时间、步行上限或最多站数，再点 **Re-optimise** |
| AI 测试失败 | 检查 Key、模型名称和服务商账户余额；如果是浏览器跨域（CORS）问题，换一家服务商 |
| 到了发现没开门 | 开放时间是估计值，出发前请向场馆核实 |

## 8. 隐私

StoryPath 没有账号系统，也不会在服务器上保存任何数据，你的设置只存在自己的浏览器里。

页面运行时会连接以下服务：
- OpenStreetMap：提供地图图块；
- FOSSGIS OSRM 服务：用来画步行路线，会收到路线上各点的坐标；
- Google Fonts 和 cdnjs：提供字体和地图程序库；
- 你选择的 AI 服务商：会收到你的需求文字，仅在你接入模型时才会发送。

## 9. 覆盖范围与局限

- 目前只覆盖牛车水和甘榜格南，只支持步行。
- 共 76 个已定位地点；部分传统商家还缺地址，暂时不会排进路线。
- 开放时间和停留时长是按地点类型设的估计值。不少会馆只能看外观。
- 地点资料整理自 NHB、Roots.sg、URA 等来源，页面上都有标注。地图数据 © OpenStreetMap 贡献者。

## 10. 反馈

问题和建议请提交到：https://github.com/huchongshuang/storypath/issues

## 开发者说明

- 本地运行：`cd storypath && python -m http.server 8000`
- 自己部署一份，并用服务端代理统一提供 AI，访客就不用自己填 Key：见 [`storypath/deploy/README.md`](../storypath/deploy/README.md)
- 数据和构建脚本在 [`data/`](../data) 和 [`scripts/`](../scripts) 里。代码采用 MIT 许可证，地图数据采用 ODbL。
