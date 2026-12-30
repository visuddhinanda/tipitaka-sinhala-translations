# 跨版本核查脚本

从仓库根目录运行，建议使用 Python 3.11 以上版本及 `python -B`，避免在源码旁生成字节码缓存。临时输入和输出放在 `.tmp/`，核查原件与清单见各版本的 `samples/`。

| 脚本 | 用途 |
| --- | --- |
| `check_docs.py` | 离线检查本地文档链接、已下载样本的 SHA-256 和 Git 忽略状态 |
| `inspect_html.py` | 提取指定 HTML 文件的正文和链接，依赖 Beautiful Soup |
| `count_texts.py` | 统计 `.tmp/pali/` 下的 repo.zip 和 data2.zip，生成 texts.csv |
| `text_stats.py` | 汇总上一步的统计结果 |
| `check_scans.py` | 使用本地缓存里仍有效的下载链接逐个核查扫描件，需要 curl 和 pdfinfo |

[长部脚本](../bjt/github/README.md) · [义注空栏检查](../bcc-atuwa/github/check_gaps.py) · [SLTP 链接检查](../sltp/access-to-insight/check_links.py)

## WikiPali 段号

[wikipali_markdown.py](wikipali_markdown.py) 提供译文上传前的段号保护。将最终的 Markdown 传给 `escape_paragraph_numbers(text)`，保存返回的上传字符串和插入位置。核对时将读回的字符串和相同的位置传给 `restore_paragraph_numbers(text, offsets)`。这样可以保留原文中本来就有的转义字符。只对原书段号适用，不要用于有意编写的 Markdown 有序列表。

从根目录运行 `python -B -m unittest scripts.test_wikipali_markdown` 可检查转义和还原。
