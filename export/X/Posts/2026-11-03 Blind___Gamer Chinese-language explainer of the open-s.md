---
author: "瞎玩菌"
handle: "@Blind___Gamer"
date: 2026-11-03
url: https://x.com/Blind___Gamer/status/2117611078050042030
tier: 2
tier_name: "2 Politics and History"
relationships: [man-with-man]
domains: []
id: "2117611078050042030"
type: bookmark
types: [bookmark]
topics:
  - "[[fraud-and-scams]]"
projects: []
tags:
  - x
  - x/bookmark
  - topic/fraud-and-scams
  - tier/2
  - relationship/man-with-man
---

# 瞎玩菌 (@Blind___Gamer) — 2026-11-03

**Gist:** Chinese-language explainer of the open-source c3rb3r-btrfs-recovery project, which recovers Synology NAS files hit by C3RB3R ransomware without the key by using Btrfs copy-on-write leftovers.

> 无需密钥！群晖NAS最新C3RB3R勒索病毒的恢复方案实例
>
> 🛠️ GitHub 上的 c3rb3r-btrfs-recovery 项目（入口放到评论区），整理了一套针对使用Btrfs 文件系统群晖 NAS 的数据恢复方案。仓库提供了 C3RB3R 勒索病毒加密后的文件恢复脚本和技术手册。
>
> 🔍 它的核心思路，不依赖密钥，而是寻找磁盘上可能残留的原始数据。
>
> 突破口归于 Btrfs 的写时复制机制，也就是 CoW。按项目的解释，文件被加密改写后，旧数据块可能尚未被覆盖，只是不再被当前文件引用。工具尝试根据数据块映射反推原始位置，再读取其中的内容。
>
> 仓库也整理了几条补充路线：查找攻击前的旧树根、分段拼接大文件、扫描空闲空间里的图片，以及从 Synology Drive 仓库中寻找可恢复内容。
>
> 📊 这个案例数据确实醒目：1—128 MB 的照片原图恢复率为 97.9%，同区间视频为 99.4%。但同一份说明里，不含缩略图的总体恢复率是 65.4%。
>
> 项目执行手册规定，恢复产物必须逐文件做完整解码校验，没通过就不能算成功；最后还要交付失败清单和统计，文件数必须能与磁盘上的实际结果对应。
>
> 这让“恢复成功”有了可以检查的依据：哪些文件完整、哪些失败、失败原因是什么。
>
> ⚠️ 操作边界也要注意。README 提醒恢复前先做全盘镜像；执行手册要求源盘不得写入，恢复文件必须保存到另一块盘，并先完成环境检查。真遇到同类情况，应该先读懂这些条件，再决定如何处理。
>
> 我的看法是，这个项目值得介绍的地方，在于它把恢复思路、脚本、校验和失败记录都公开了，让后来者有材料可以核查，也有路径可以继续研究。

[Open on X](https://x.com/Blind___Gamer/status/2117611078050042030)

Related: [[fraud-and-scams]]

Up: [[2 Politics and History]] · [[man-with-man]]
