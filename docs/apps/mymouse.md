# MyMouse

MyMouse 在 Windows 和 macOS 电脑之间共享键盘、鼠标及文本/图片剪贴板，提供图形配置界面、托盘/菜单栏入口和命令行工具。

本仓库只分发编译后的软件及安装清单，不包含 MyMouse 源代码。仓库模板的 Unlicense 不适用于 MyMouse 应用。

## 支持的平台

| 系统 | 架构 | 发布附件 |
| --- | --- | --- |
| Windows 10/11 | x64 | `mymouse-版本-windows-x64.zip` |
| macOS 12 Monterey 及以上 | Apple Silicon 和 Intel（Universal） | `mymouse-版本-macos-universal.zip` |

## 安装

Windows 使用 Scoop：

```powershell
scoop bucket add myapps https://github.com/punxch/MyApps
scoop install myapps/mymouse
```

在开始菜单打开 **MyMouse**。`mymouse` 命令可用于命令行操作。

Windows 的 Scoop 和便携版在启动共享后台时会请求 UAC 确认。需要在登录后自动控制高权限窗口时，可选用管理员安装。首次启用时，先从托盘退出 MyMouse，再用 64 位 PowerShell 运行以下命令并确认 UAC。

```powershell
$bundle = scoop prefix mymouse
& (Join-Path $bundle 'install-windows.ps1') -Bundle $bundle
```

使用 ZIP 的用户可将 `$bundle` 设为完整解压后的目录。安装程序把应用放入 `%ProgramFiles%\MyMouse\app`，迁移当前用户的身份、配对和布局，并启用登录启动。托盘仍以普通权限运行，为该配置添加受信设备时需要管理员确认。

macOS 使用 Homebrew：

```sh
brew tap punxch/myapps https://github.com/punxch/MyApps
brew install --cask punxch/myapps/mymouse
```

打开“应用程序”中的 **MyMouse**，也可以使用 `mymouse` 命令。

手动安装：从 [Releases](https://github.com/punxch/MyApps/releases) 下载对应 ZIP。Windows 完整解压后运行 `mymouse_settings.exe`，不要只复制 EXE；Mac 将 `MyMouse.app` 移到“应用程序”后打开。

Windows 包未做发行者代码签名；Mac 包使用临时本地签名，尚未取得 Developer ID 签名和 Apple 公证。macOS 如阻止打开，请在确认下载来源后按 [Apple 的应用打开说明](https://support.apple.com/en-us/102445) 操作。安装清单不会关闭系统安全检查。

## 首次使用

1. 在可信局域网内，在两台电脑的设备页点击「开始局域网配对」。配对窗口持续三分钟，只有一个候选设备时会自动配对，有多个时请从列表里选择。配对后会记住设备身份，并在下次启动时优先重连。
2. 手动输入地址或连接旧版设备时，比对两端显示的八位校验码并分别确认。共享默认使用 TCP 24810，局域网发现使用 UDP 5353。
3. 在布局页将对端屏幕放到本机屏幕旁，保存后从相接的边缘移动鼠标跨屏。
4. Mac 需为实际后台程序授予“辅助功能”“输入监控”权限；按应用诊断页引导检查。重新构建或更新后可能需要重新授权。
5. 剪贴板同步在两端设置页分别启用，连接后从下一次复制开始同步；支持纯文本和图片，不支持文件传输。

从 **0.2.1** 起，在任一台已配对的电脑上按 **F6**，可暂停全部键鼠和剪贴板共享，再按一次即可恢复。两端均升级到 0.2.1 或更高版本后，开关状态会在设备间同步。需要将光标固定在当前电脑时，请在托盘或菜单栏选择「光标锁定」。**Ctrl + Alt + Shift + Esc** 仍可紧急释放远程控制。

鼠标侧键可用于浏览器前进和后退。使用 Logitech MX Master 3 时，可在 Logi Options+ 中将拇指轮设为「水平滚动」。要把手势映射的快捷键发送到另一台电脑，请在连接鼠标的电脑上启用「转发鼠标驱动输入」和「共享键盘」，并在 Logi Options+ 中为对应应用设置快捷键。「转发鼠标驱动输入」默认关闭，开启后也会转发其他软件生成的同类输入。

关闭配置窗口会将 MyMouse 隐藏到托盘或菜单栏。要完全退出，请使用托盘或菜单栏的「退出」。

只想跨屏移动鼠标时，可在设置中关闭「共享键盘」。设备设置支持 Windows 与 Mac 间的修饰键映射，布局页可同步已保存的屏幕位置。托盘和菜单栏也提供「重启应用」。

macOS 登录自启是当前用户登录后的启动项。保留 FileVault；每次重启先在 Mac 本机解锁并登录桌面，再使用共享，不提供登录前控制。

## 更新与卸载

**从 0.1.2 或更早版本升级的 Mac 用户**：0.2.0 将设备身份保存在配置目录的 `identity.json`。旧版将身份保存在钥匙串。如果升级后提示已有配对但缺少身份文件，请恢复此配置原有的 `identity.json`（如有备份），或保留旧配置，使用新的配置目录与对端重新配对。对端若提示身份已变化，请先核对设备，再移除旧信任并重新配对。

Windows 普通安装的 Scoop 更新会将本安装目录已有的登录自启项迁移到 `current\mymouse.exe` 并启用后台模式。未启用自启的用户不会被自动启用。其他安装目录和自定义命令保持不变。

升级前先从托盘/菜单栏完全退出应用，升级后重新打开：

```powershell
scoop update
scoop update mymouse
```

```sh
brew update
brew upgrade --cask punxch/myapps/mymouse
```

**Windows 管理员安装**：若当前用户已启用 MyMouse 管理员登录自启，且管理员版本较旧，Scoop 会自动调用包内安装脚本。确认 Windows 的 UAC 提示后，安装程序会更新 `Program Files` 中的应用，保留配对和布局。无需再次手动运行脚本。自启已关闭或注册项不匹配时，Scoop 会跳过管理员更新，以保留原设置。

如果更新时 MyMouse 仍在运行，或你取消了 UAC，Scoop 副本可能已更新，管理员后台仍是旧版。先从托盘退出，再运行 `scoop update --force mymouse` 重试。管理员版本相同或更高时不会再次请求授权。

卸载前先在设置中关闭登录自启，并完全退出应用；然后执行 `scoop uninstall mymouse` 或 `brew uninstall --cask punxch/myapps/mymouse`。配置、配对身份和系统权限保留，不会随着卸载被自动删除。使用自定义配置目录的用户应分别关闭对应配置的自启。

默认配置目录：Windows `%APPDATA%\MyMouse\MyMouse\config`；macOS `~/Library/Application Support/dev.MyMouse.MyMouse`。分享诊断信息时使用应用的脱敏诊断功能，不要公开原始配置或身份文件。

## 验证范围

发布前检查双端自动测试、原生 Release 打包、包内组件与架构和校验和。自动测试中的模拟输入不代表 Windows ↔ Mac 实体键鼠、剪贴板、锁屏、自启及不同 DPI 场景已全部验收；这些仍需真实设备验证。
