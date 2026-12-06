# 可选研究后端

公开包不包含小红书服务、浏览器登录或 Cookie，也不自动安装第三方代码。可直接分析用户提供的公开链接、文本或有权使用的截图；无法读取时如实说明。

`scripts/research.py` 仅适配本机 `http://127.0.0.1:18063/api/v1` 的只读接口：
- POST `/feeds/search`：keyword、filters；返回 data.feeds。
- POST `/feeds/detail`：feed_id、xsec_token、load_all_comments=false。
- POST `/user/profile`：user_id、xsec_token。

接口和字段是适配约定，不是小红书官方公开 API；不能对任意 MCP 服务直接使用。服务需由使用者自行核实来源、授权与安装，登录仅在自己的设备完成。原使用环境曾验证综合搜索、详情、作者资料和部分评论；没有验证跨设备一键安装或点赞排序。

确认自己拥有兼容且允许使用的后端后，从私有项目目录执行：
```sh
python3 /path/to/skill/scripts/research.py search '日语 学习计划' --run learning-plan
python3 /path/to/skill/scripts/research.py detail NOTE_ID --run learning-plan
python3 /path/to/skill/scripts/research.py profile NOTE_ID --run learning-plan
```
将 `/path/to/skill` 和 NOTE_ID 换成自己的路径和真实ID。客户端只允许上述三种模式，固定访问回环地址，不读取浏览器凭据。它会在 `work/xhs-research-test/private/research/` 保存含平台访问参数的原始响应，属于私有缓存；`outputs/` 只保存选定字段摘要。两者均不应提交到公开仓库。不要打印、转发或打包原始缓存。
