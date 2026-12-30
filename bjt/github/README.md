# Buddha Jayanti Tripitaka（BJT） · GitHub 校对文本

[返回版本目录](../README.md)

[固定快照](https://github.com/pathnirvana/tipitaka.lk/tree/dbc3a84f3a9b13e72efd1e726cb14eafbe019ac5/public/static/text)已取得。正藏取不带 `atta-` 和 `anya-` 前缀的 JSON，对读 `pages[].pali.entries` 与 `sinh.entries`。保留整份源码 ZIP、许可快照和两个正藏样本。源码包还含 BCC 义注和现代简明译本，各版本单独登记。

[本地样本清单与 SHA-256](samples/README.md)

## 对齐脚本

从仓库根目录运行。源码 ZIP 留在本渠道的 `samples/`，本地对齐数据、模型位置选择、核验记录分别位于 `.tmp/bjt/DN1/` 和 `.tmp/bjt/DN93/`。这些输入不随 Git 分发，重放需要原始快照和位置文件。

- [DN 1 试验](dn1/README.md)比较标点、动态规划与语义切分。
- [第 93 书](dn93/README.md)重放长部第一册 DN 1–13 的对齐结果。
- [Markdown 更新脚本](reupload_dn93.py)读取第 93 书的对齐表。运行 `python -B bjt/github/reupload_dn93.py` 只在本地生成位置表并检查还原结果。`--verify` 只读核验线上记录，`--apply` 会写入指定频道。

### 段号修复

`reupload_dn93.py` 默认在生成 Markdown 时转义行首段号的句点。对于已经按原 Markdown 上传的第 93 书，可运行 `python -B bjt/github/reupload_dn93.py --fix-numbers`。它只接受旧版 Markdown 回执对应的原文或已修复内容，跳过已完成记录，遇到其他修改会停止。旧回执保留在 `.tmp/bjt/DN93/markdown-entities/`，新位置表和读回结果放在同级的 `markdown-entities-numbered/`。
