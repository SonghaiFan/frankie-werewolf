# 页面主张与依据

介绍页、README、`llms.txt` 中的产品说法，都应能在源码中找到依据。新增说法时在此登记。

| 主张 | 依据 |
|---|---|
| 房间保存在服务端内存，重启清空 | `server/server.js`（`games` Map） |
| 第一个入座的人成为房主，房主也是玩家 | `server/server.js`、`scripts/open-room.cjs` |
| 二维码生成后 30 分钟内须有人首次入座 | `server/server.js`（`reservationLifetime`） |
| 电脑和手机须在同一 Wi-Fi；可用 `--host` 指定地址 | `scripts/open-room.cjs` |
| 房主可在等待页 Settings 调整人数预设、狼人数、神职与胜利条件 | `client/src/components/GameSettings.jsx`、`panels/WaitingPanel.jsx` |
| 每位玩家只收到自己的视角；狼人互认；结束后公开身份 | `server/game/utils/stateView.js` |
| 夜晚按角色优先级行动；白天含讨论、投票、平票发言、遗言、猎人开枪 | `server/game/GameFlow.js`、`utils/nightFlow.js`、`managers/DayManager.js` |
| 法官提示由房主手机播放：预录普通话音频，缺失时回退语音合成 | `client/src/hooks/useVoiceJudge.js`、`server/game/voiceMessages.js` |

## 不做的承诺

未验证公网联机、延迟、设备兼容或完整的权限安全（房主操作并非经过服务端认证）。不写游戏起源、授权或官方关系。演示素材来自本机多浏览器试玩，不是实体手机或完整对局录像。
