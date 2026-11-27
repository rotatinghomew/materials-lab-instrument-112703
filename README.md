# 仪器执行权接替与动作回执

两台表征仪、调度席位和仪器动作观察的本地资料以 JSON 保存，全部身份、系统与输入均为合成。资料服务只回放各参与方提供的事实。

需要 Python 3.11。运行 `python3 -m unittest -v` 核对项目资料和本地接入。运行 `python3 replay.py` 启动回放服务，默认监听 `127.0.0.1:8765`。访问 `/streams` 查看资料名称，`/streams/名称` 读取相应资料，`/timeline?through=60` 读取截至演练时刻 60 收到的事件。也可直接读取 `data/` 中的原始文件。

TLS 演练需要 OpenSSL 3。可运行 `sh tls/issue-local.sh /tmp/instrument-lab-certs` 生成一组本地证书。

## 资料约定

仪器工作单中的 operation_list 按仪器需要列来源动作顺序。dispatch 的授权只适用于控制端证书身份、实例代次和工单的组合。since 含端点，until 不含。controllers 提供设备登记名字和可关联到的仪器。tls/public 中是演练 CA 和各控制端的公开测试证书。tls/issue-local.sh 为本地临时启动演练时生成一组新的 CA 和客户端证书，输出里含仅供本次演练的私钥，生成时不会改动当前工程。
timeline 的 owner-boundary 回执是仪器侧的交接边界确认，和某条具体动作的状态是两回事。wire=timeout 仅说明提交端未收到响应，unknown 表示仪器此时也无法确认。running 是仪器已受理且未完成，done 和 cancelled 分别为结束执行和已取消。不同仪器的动作编号允许重复，事实按仪器和动作号关联。
