# PLC I/O 点表检查器

一个零依赖的小工具：读 CSV 格式的 PLC I/O 点表，查出重复地址、重复信号名、缺信号名和格式可疑的地址。写电气图和点表时，地址撞车是最容易漏、又最难在现场排查的错误之一，先在电脑上扫一遍。

> 示例数据全部为虚构。不要把任何公司、客户或项目的真实图纸、点表、手册和资料放进公开仓库。

## 用法

```bash
python3 io_checker.py examples/sample_io.csv
python3 io_checker.py examples/bad_io.csv
```

CSV 需要表头，中文或英文都可以：

```csv
address,signal,station,module,note
X100,StartButton,1,InputModule,
Y100,MotorRun,1,OutputModule,
```

也可以用 `地址,信号名,站号,模块,备注`。

## 检查项

- **error**：地址重复、地址为空（退出码 1）
- **warning**：信号名为空（标注「备用/预留/spare」的点除外）、信号名重复、地址不符合常见格式（`X28A` 这类十六进制点位，或 `I0.1` 这类位地址）

## 测试

```bash
python3 -m unittest discover -s tests
```

## 后续想法

- 导出 Excel / Markdown 检查报告
- 按站号统计每站已用点数和预留比例
- 检查输入/输出地址段是否越界

## License

MIT（发布前可自行改）
