# 狼人杀：同桌游戏背后的协调

研究日期：2026-12-02。范围仅为介绍页；没有创建房间、修改游戏、读取凭据或调用模型。

## 主张与一手证据

| 主张 | 状态 | 依据 | 为什么值得放在 Pages |
|---|---|---|---|
| 房间保存在 Node 服务端内存 Map 中，WerewolfGame 保存阶段、轮次、玩家与日志 | 确认 | `server/server.js` 的 games、create_game；`server/game/WerewolfGame.js` 构造器 | 解释网页之外的共同时间来源，并交代本地服务的边界 |
| 房主也是玩家之一，不是另一个全知状态端；不能把主机权限描述成完整安全认证 | 确认/边界 | `server/server.js` create_game 将 host 加入 players；start_game、resolve_phase 未作完整 host 身份校验 | 防止把操作入口、服务端权威和安全权限混为一谈 |
| game_state 按 socket 映射到 pid，再逐个调用 getPlayerState | 确认 | `server/server.js` broadcastState；`server/game/utils/stateView.js` | 揭示同步不等于给所有人发送相同信息 |
| 普通公开玩家条目通常无角色；本人获得 me；狼人可见狼队友；死亡玩家除遗言/猎人行动例外可看全角色；结束全公开 | 确认 | `server/game/utils/stateView.js` buildPublicState/buildPlayerState | 用具体例外取代“绝对私密”营销；状态含投票等信息，不能承诺保密安全 |
| 夜晚顺序由本局角色定义和 nightPriority 生成，白天含讨论、投票、平票发言、遗言和猎人中断 | 确认 | `server/game/utils/nightFlow.js`、`server/game/GameFlow.js`、`server/game/roles/*.js`、`server/game/managers/DayManager.js` | 解释真正复杂的是顺序与分支，非控制按钮 |
| voice_cue 发给房间，只有 hostId===myId 的客户端调用浏览器语音，指定 zh-CN 并查找中文 voice | 确认 | `server/server.js` onVoiceCue；`client/src/hooks/useVoiceJudge.js`；`server/game/voiceMessages.js` | 解释为何一桌只需要一个法官声音；声音依设备，不是预录音包 |
| Socket.IO 的 room 是服务端组织 socket 的频道 | 确认（官方背景） | https://socket.io/docs/v4/rooms/ （本次打开核对） | 给消息分流图提供技术上下文，不能推导延迟或安全保证 |
| SpeechSynthesis 从当前设备获取可用声音，将 utterance 放入朗读队列 | 确认（API 背景） | https://developer.mozilla.org/en-US/docs/Web/API/SpeechSynthesis （本次打开核对） | 说明语音合成与语音识别、录音素材的区别 |
| 同桌讨论是产品的重心，软件承担流程记账 | 编辑推论 | 上述阶段与语音架构；不作为用户访谈或创办动机 | 是本文的组织视角，不冒充作者自述 |

## 未知与不采用

未验证真实多人 Wi-Fi、跨网联机、设备兼容、延迟、完整权限安全或浏览器自动播放策略；不承诺这些。未找到并核对足够必要的第一方游戏起源材料，因此不写古老传说、发明者故事或官方授权。已有真实截图来自本地演示，不能视为完整多人游戏测试。

## 中文页面提纲

一张真实开场界面与本地运行入口 → 一桌人的时间如何对齐（静态阶段示意）→ 同一局不是同一份信息（消息分流）→ 让一个浏览器说“天亮了”→ 本地运行与源码。没有角色选择玩具、阵容模拟、截图画廊或 GIF。

## 公开可核对源码

仓库：https://github.com/SonghaiFan/frankie-werewolf 。页面逐节链接相应的 `blob/main` 文件，避免把框架通用能力当作本应用已实现的特性。
