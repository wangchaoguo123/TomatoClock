# TomatoClock

一款简洁现代的桌面番茄时钟应用，帮助您提升专注力与工作学习效率。

## 功能特性

- **番茄计时**：25 分钟专注 + 5 分钟短休息 + 15 分钟长休息
- **自定义时长**：支持调整专注、短休息、长休息时长
- **任务统计**：今日统计、历史记录、柱状图可视化
- **成就系统**：5 个成就徽章，激励持续专注
- **系统托盘**：最小化到托盘，后台运行不中断
- **跨平台**：支持 Windows、macOS、Linux
- **数据持久化**：JSON 存储，自动恢复损坏数据

## 项目结构

```
TomatoClock/
├── src/
│   ├── main.py                 # 应用入口
│   ├── core/                   # 核心逻辑
│   │   ├── timer.py            # 计时器（状态机）
│   │   └── session.py          # 会话管理（番茄周期）
│   ├── data/                   # 数据层
│   │   ├── models.py           # 数据模型
│   │   └── store.py            # JSON 存储（原子写入、权限管理）
│   ├── ui/                     # 界面层
│   │   ├── main_window.py      # 主窗口
│   │   ├── timer_page.py       # 计时器页面
│   │   ├── stats_page.py       # 统计页面
│   │   ├── settings_page.py    # 设置页面
│   │   ├── tray_icon.py        # 系统托盘
│   │   ├── styles.py           # 全局样式
│   │   └── components/         # 自定义组件
│   │       ├── progress_ring.py    # 圆形进度环
│   │       ├── nav_bar.py         # 导航栏
│   │       └── achievement_badge.py # 成就徽章
│   ├── services/               # 服务层
│   │   ├── notification.py     # 通知服务
│   │   └── achievement.py      # 成就系统
│   └── utils/                  # 工具类
│       ├── app_dirs.py         # 应用数据目录（Path 统一处理）
│       └── resource.py         # 资源路径处理
├── tests/                      # 测试文件（29个单元测试）
├── img/                        # 图标资源
├── requirements.txt            # Python 依赖
├── setup.py                    # PyInstaller 打包脚本
└── TomatoClock.spec            # PyInstaller 规格文件
```

## 使用说明

### 基本操作
1. **启动应用**：运行 `python -m src.main`
2. **开始计时**：点击"开始"按钮开始专注
3. **暂停/继续**：计时过程中可以暂停和继续
4. **重置**：重新开始当前计时
5. **跳过**：跳过当前阶段，进入下一阶段

### 设置选项
- **专注时长**：默认为 25 分钟，可在 1-120 分钟间调整
- **短休息时长**：默认为 5 分钟
- **长休息时长**：默认为 15 分钟
- **长休息间隔**：默认为 4 个番茄周期
- **自动开始休息**：计时结束后自动开始休息
- **自动开始专注**：休息结束后自动开始新的番茄
- **通知音效**：开关计时结束的提示音

### 查看统计
- 切换到"统计"标签页查看今日番茄数和专注时长
- 柱状图显示最近 7 天的每日完成情况
- 历史记录表格查看所有会话详情

## 技术栈

- **界面框架**：PyQt5 5.15+
- **测试框架**：pytest 7.0+、pytest-qt 4.0+
- **打包工具**：PyInstaller

## 安装

```bash
pip install -r requirements.txt
```

## 运行

```bash
python -m src.main
```

## 打包

```bash
python setup.py
```

打包完成后，可执行文件位于 `dist/TomatoClock.exe`。

## 测试

```bash
pytest -v
```

## 成就系统

| 成就 ID | 名称 | 描述 | 解锁条件 |
|---------|------|------|----------|
| first_tomato | 初次尝试 | 完成第一个番茄 | 完成 1 个番茄 |
| five_in_a_day | 高产一天 | 一天内完成 5 个番茄 | 单日完成 5 个 |
| ten_total | 渐入佳境 | 累计完成 10 个番茄 | 累计完成 10 个 |
| marathon | 专注大师 | 累计专注超过 10 小时 | 累计专注 600 分钟 |
| streak_3 | 持之以恒 | 连续 3 天每天都有番茄完成 | 连续 3 天有记录 |

## 数据存储

应用数据存储在系统标准位置：

- **Windows**：`%APPDATA%\TomatoClock\records.json`
- **macOS**：`~/Library/Application Support/TomatoClock/records.json`
- **Linux**：`~/.local/share/TomatoClock/records.json`

数据文件包含：
- `sessions`：会话记录（类型、时长、完成时间、任务名称）
- `settings`：用户设置（时长、自动开始选项、音效开关）
- `achievements`：已解锁的成就

## 许可证

[MIT](LICENSE)
