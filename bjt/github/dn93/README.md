# WikiPali 第 93 书离线重放

运行前保留 `.tmp/bjt/DN93/` 的原始快照，包括 pali.json、previous.csv、llm-* 决策文件和 verify 目录。脚本会重建该目录内的对齐表和本地审阅页。原始试验使用 RapidFuzz 4.0.1。

从仓库根目录依次运行以下命令，均不写入网站。

```sh
python -B bjt/github/dn93/anchors.py
python -B bjt/github/dn93/blocks.py
python -B bjt/github/dn93/suggest.py
python -B bjt/github/dn93/assemble.py
python -B bjt/github/dn93/check_volume.py
python -B bjt/github/dn93/review.py
python -B bjt/github/reupload_dn93.py
```

`assemble.py` 重现首次上传的 HTML 快照，`check_volume.py` 核对首次上传回执。最新 Markdown 结果由 [更新脚本](../reupload_dn93.py) 生成，位置与回执保存在 `.tmp/bjt/DN93/markdown-entities-numbered/`。运行 `fetch.py pali` 将联网重新获取巴利原文并覆盖本地 pali.json。
