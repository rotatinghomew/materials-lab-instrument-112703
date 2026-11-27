# 仪器远程诊断的双向认证与值守

厂商技术人员、仪器资产台和现场值守人使用本地合成资料，诊断值均为合成。资料服务回放三方各自提供的事实。

需要 Python 3.11 和 OpenSSL 3。运行 `python3 -m unittest discover -s tests -v` 核对资料、证书和接入。运行 `python3 replay.py` 启动回放服务，默认监听 `127.0.0.1:8765`。访问 `/streams` 查看资料名称，`/streams/名称` 读取相应资料，`/timeline?through=60` 读取截至演练时刻 60 收到的事件。也可以直接读取 `data/` 内的原始文件。

staff 中身份以组织和源账号的组合标识，person 用于确认两个账号是否为同一人。active 是有效时间范围，左闭右开。assets 各条记录按 effective 生效，expected_peer 是设施登记的仪器证书 DNS 名。support 是报修单。device_segments 的 segment 在设备身份和通道内解释。接收回执指厂商工作台已收到相应片段，开始读取和设备提交片段分别是数据源记录的事实。

tls/public 中提供合成 CA、三台设备和诊断入口的公开测试证书。设备证书用于 TLS 客户端身份，入口证书用于服务器身份。可运行 `sh tls/issue-local.sh /tmp/instrument-lab-certs` 为本机启动另发一套短期证书。该命令只向指定的新目录写入演练材料。
