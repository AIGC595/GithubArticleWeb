# 26万Star杀疯了！这只"龙虾AI"把ChatGPT塞进了你的微信、钉钉和iMessage

---

你有没有这种经历，早上睁眼先翻十几个App回消息，微信工作群炸了、Telegram频道更新了、Slack同事@你了、Discord游戏队友催上线了——人类进化出十指就是为了同时敲八个聊天窗口的吗？🦐

更离谱的是，每个平台还都想塞给你一个"智能助手"，结果微信的机器人像人工智障，Slack的Claude收费贵到肉疼，苹果的Siri……算了，小编还是不欺负老实人了。

直到最近GitHub热榜上蹿出一只"龙虾"，直接把AI助手玩成了"全平台通用外挂"——

![openclaw/openclaw](https://raw.githubusercontent.com/Want595/MarkdownImage/main/openclaw_openclaw_screenshot.png)

这就是 **OpenClaw**，一个自称"The lobster way"的个人AI助理，Star数已经飙到 **26.7万**，用TypeScript写的，作者Peter Steinberger是个资深iOS开发者（对，就是那个做PSPDFKit的大佬）。简单说，它让你的WhatsApp、Telegram、Slack、Discord、Google Chat、Signal、iMessage、微软Teams、飞书、LINE、Matrix、Twitch、Zalo……（深呼吸）……甚至IRC，全部变成同一个AI的入口。

**二十多个聊天平台，一个大脑控制。** 这哪是龙虾，这是数字八爪鱼啊！🐙

---

## 🦞 这只龙虾到底能干啥？

想象这个场景：你在WhatsApp上问"帮我查下明天北京的天气"，OpenClaw秒回；切到Slack让"总结下刚才的会议录音"，它照办；跑去Telegram说"给我画只赛博朋克龙虾"，Canvas直接弹出实时画布——**你不用下载任何新App，就在你天天用的聊天软件里，AI随叫随到。**

它的架构很骚气：一个叫Gateway的本地控制中心跑在后台（默认端口18789），所有聊天平台的接入都归它管，然后统一调度给AI处理。你可以把它装在自己的Mac、Linux小主机甚至NAS上，数据不出户，隐私不裸奔。

安装也简单到离谱，一行命令：

```bash
npm install -g openclaw@latest
openclaw onboard --install-daemon
```

然后跟着向导点点点，配置好你想接的平台，完事。它还自带`openclaw doctor`诊断工具，哪里配错了自动帮你找茬，比男朋友贴心多了。

---

## 🎙️ 语音唤醒+实时画布，这很Apple

作为前Apple工程师的作品，OpenClaw对苹果生态的适配堪称变态级。

Mac上有菜单栏App，支持语音唤醒词（比如喊一声"Hey Molty"），还有Push-to-Talk按住说话；iOS和Android有配套节点App，能把手机摄像头、屏幕录制、地理位置全变成AI的工具。最秀的是那个**Live Canvas**——AI可以直接在你的设备上渲染交互式界面，不是发张图给你看，是真的能点、能拖、能操作的动态画布。

安卓党也别酸，你们的版本支持连续语音对话，还能读取通知、短信、日历、照片，简直是把AI助理做成了系统级外挂。

![openclaw/openclaw](https://raw.githubusercontent.com/Want595/MarkdownImage/main/openclaw_openclaw_screenshot.png)

而且这一切都可以远程访问——通过Tailscale或者SSH隧道，你在公司也能连家里的Gateway，让家里的AI帮你干活。Linux小主机用户狂喜，树莓派终于可以再就业了。

---

## 🔒 安全这块，它是认真的

毕竟是接入了你所有社交账号的东西，OpenClaw在安全上搞了个"配对码"机制：陌生人第一次私信你的AI，只会收到一个验证码，你得手动批准才能放行。默认情况下私聊是锁死的，群聊可以设置@机器人才响应，防止被拉进几百人的群当场社死。

更狠的是沙箱模式——非主会话（也就是群组消息）可以跑在Docker隔离环境里，就算有人想搞提示词注入攻击，也只能在容器里原地打转，动不了你宿主机的真·系统。

---

## 💰 免费开源，但吃API

OpenClaw本身是MIT协议开源的，代码随便薅，但AI能力需要接大模型API。它支持OpenAI、Anthropic等一堆厂商，还能配置模型故障自动切换——比如Claude挂了自动切GPT-4，保证你的龙虾永不掉线。

 sponsors列表里躺着OpenAI和Vercel，说明这项目确实有点东西，连金主爸爸们都来站台了。

---

## 谁该试试这只龙虾？

- **多平台社畜**：微信钉钉飞书Slack来回切的打工人，终于能在一个地方统一管理AI了
- **隐私偏执狂**：不想把聊天记录喂给云厂商的，自己搭Gateway自己玩
- **极客玩家**：喜欢折腾HomeLab、NAS、树莓派的，这玩意儿能让你的设备集群活起来
- **苹果全家桶用户**：Voice Wake和Talk Mode的体验，原生感拉满

当然，如果你连Node.js都没装过，那……还是先找个程序员朋友帮你吧，这龙虾虽然香，但得会煮。

---

说实话，看到OpenClaw的时候小编是震惊的，这不是一个简单的ChatBot桥接工具，而是一套完整的"个人AI操作系统"。当大厂们还在争抢超级App入口时，开源社区已经做出了反其道而行之的答案：**不绑架用户去新平台，而是把AI渗透到用户已经在的地方。**

26万Star的背后，是无数人对"AI应该为我所用，而不是让我迁就它"的共鸣。

![热榜截图](https://raw.githubusercontent.com/Want595/MarkdownImage/main/trending__monthly_1618.png)

目前OpenClaw稳居GitHub热榜前列，社区Discord也相当活跃。如果你想把这只龙虾领回家，项目地址在这里 👇

`https://github.com/openclaw/openclaw`

文档超详细，从入门到跑路（不是）应有尽有：`https://docs.openclaw.ai`

最后友情提示：安装之前记得检查Node版本≥22，不然龙虾会夹人哦～ 🦞💥