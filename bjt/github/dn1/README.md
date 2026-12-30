# DN 1 对齐试验

从仓库根目录重放已保存的模型位置选择。输入文件包括 `.tmp/bjt/DN1/study/` 下的 wp.json、choices 和 decisions.tsv。输出目录位于 `.tmp/`。

```sh
python -B bjt/github/dn1/combine.py bjt/github/samples/tipitaka.lk-dbc3a84.zip .tmp/bjt/DN1/study/wp.json .tmp/bjt/DN1/results
```

`pilot.py` 和 `check.py` 为早期标点试验和离线核验，依次接受相同的三个路径参数。最新试验使用 `combine.py`，会调用 `evaluate.py`，不写入 WikiPali。
