OpenClash 完美配置<br/>
具体配置请参看油管视频：https://www.youtube.com/watch?v=S2l_0g4EOHk&t=2s


## 上游与自定义

本仓库 fork 自 liandu2024/clash；既有定制迁自 ddpsper/clash。原上游为 [liandu2024/clash](https://github.com/liandu2024/clash)。后续定制由 GavinLW/clash 维护，上游与定制分开保存：

- `Clash-Full.ini`：上游原文件，不在这里添加定制。
- `custom/Clash-Full.json`：Google 分组、原有 AI/Apple AI/Crypto/Subs 定制和已核对的上游提交号。
- `Clash-Custom.ini`：供本人的订阅使用，由前两者生成；不要手工编辑。
- `scripts/build_clash_full.py`：只使用 Python 标准库。缺少插入位置或组名重复时停止，避免静默丢失定制。

新订阅模板地址：

```text
https://raw.githubusercontent.com/GavinLW/clash/refs/heads/main/Clash-Custom.ini
```

仍使用 `Clash-Full.ini` 的客户端会获得上游默认配置。需要保留定制的客户端须改用 `Clash-Custom.ini`。这是发布时需同步切换的入口。

更新上游时，先取回并审阅同一个提交的原文件，再重新生成：

```sh
git fetch https://github.com/liandu2024/clash.git main
git rev-parse FETCH_HEAD
git show FETCH_HEAD:Clash-Full.ini > Clash-Full.ini
# 将上面提交号写入 custom/Clash-Full.json 的 upstream_commit，并审阅上游差异。
python3 scripts/build_clash_full.py
python3 -m unittest discover -s tests -v
python3 scripts/build_clash_full.py --check
```

生成器会保留上游新增的其他服务组，不修改上游原文件。自有 `custom/list/` 文件保留原 ddpsper 定制内容，并从 GavinLW/clash 加载；上游 `list/` 保持原样，避免覆盖已有定制；它们没有被宣称已自动合并上游列表内容。转换服务读取生成后的标准 INI，不要求支持原生 INI 继承。

Google、Google APIs、Google 登录/付款及 YouTube 的规则优先于其他业务组，统一由 `🌐 Google` 选择出口，默认 `韩美日-自动`，也可单独选韩国、美国或日本。自动组没有符合条件的节点时使用 REJECT，不自动直连；节点国家按订阅名称筛选，不是地理位置认证。

`🔒 Claude专用` 已停用，Claude 和原相关 Stripe 规则归入 AI1。上游 `list/Claude.list` 保持原样，但不参与本自定义模板。Google 与其他业务共用的域名（如 googleapis.com/gstatic.com）也统一遵循 Google 组。

路由器现有 GitHub 下载主备覆写仍由 OpenClash 本机维护，本生成器不会替换它。更改分流不等于 Google 账号地区、订阅或付款资格已验证。
