# zhiwang-spider

知网（CNKI）文献列表爬虫：按关键词检索，抓取每页文献的 **标题 / 作者 / 来源 / 发表日期**，输出为 CSV。

由 [`WangDai1/project`](https://github.com/WangDai1/project/tree/main/zhiwang) 中的 `zhiwang` 子目录拆分并重构而来。

## 相比原版的改进

- 合并 `spider.py` / `start_spider.py` 中重复的请求与解析逻辑，拆为 `config / client / parser / spider` 四个模块
- Cookie、代理、延时等配置移到 `.env`，不再硬编码在代码里
- 去掉对仓库外 `Utils.*` 的依赖，以及 `execjs`、pyppeteer、`jsdom`（约 380 KB 的 `libs/*.js`）
- 异常处理：具体异常 + 重试 + `logging`，页面为空/被限流时安全退出而不是崩溃
- 命令行参数：关键词、输出文件、最大页数、代理
- 增加解析单元测试

## 使用

```bash
pip install -r requirements.txt
cp .env.example .env      # 填入浏览器中复制的 CNKI_COOKIE（可选代理）

python -m cnki -k 东盟 越南 -o output/cnki.csv --max-pages 5
python -m cnki            # 使用默认的东盟相关关键词列表
pytest                    # 运行测试
```

输出列：`keyword, title, author, source, public_date`（UTF-8 with BOM，Excel 可直接打开）。

## 注意

请遵守知网的使用条款与 robots 约定，控制抓取频率（默认每页随机间隔 8–16 秒），仅用于学习研究。
