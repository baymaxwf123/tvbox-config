# TVBox 订阅源

精简后的点播仓 + 直播源合集。每天定时探测一次可用性，自动生成配置。

## 订阅地址

```
https://gh-proxy.com/raw.githubusercontent.com/baymaxwf123/tvbox-config/main/tvbox_all.json
```

直连（国内不稳，能通就用这个，少一层中转）：

```
https://raw.githubusercontent.com/baymaxwf123/tvbox-config/main/tvbox_all.json
```

## 内容

点播仓 5 个、直播源 4 条，明细见 [sources.json](sources.json)，实时状态见 [STATUS.md](STATUS.md)。

## 怎么维护

只有 `sources.json` 需要手动改。增删源就编辑它，提交后第二天凌晨自动生效，也可以去 Actions 页手动跑一次。

- 加一个点播仓：往 `sites` 里加一条 `{"name": "...", "url": "..."}`
- 加一条直播源：往 `lives` 里加一条 `{"name": "...", "type": 0, "url": "..."}`
- 某条 `url` 填的是 `.m3u` / `.txt` 直播列表时，`type` 固定写 `0`

`tvbox_all.json` 和 `STATUS.md` 都是 `build.py` 生成的，不用手改。

## 说明

- 探测结果是 CI 机器（境外）的视角，标 ❌ 不代表你那边不能用。
- 探测失败不会自动删源，避免误杀国内站点。
- `build.py` 只用 Python 标准库，本地 `python build.py` 也能跑。
