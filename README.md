# LazyDocker Control

一个轻量、现代、开箱即用的本地 Docker 可视化管理与监控面板（基于 **Rust + Axum** 构建）。  
低内存占用（约 ~15–33 MB），支持打包为无黑框的 Windows 独立 `.exe` 程序（约 `2.97 MB`），双击即可使用。

---

## ✨ 核心特性

- **零依赖极速启动**：后端使用 Rust + Axum 重写，前端静态资源与图标通过 `rust-embed` 内置打包，单个 `.exe` 即可独立运行。
- **现代仪表盘 UI**：采用清爽的白/浅紫灰毛玻璃卡片风格，支持**深色 / 浅色模式**一键切换，以及**网格 / 列表**双视图。
- **实时资源监控**：顶部 Bento KPI 卡片实时展示运行中 / 已停止容器数、总 CPU 与内存占用趋势图；实时监控页支持 Top 5 占用排行与全量资源明细。
- **高效容器管理**：
  - 一键启动、停止（二次确认防误触）、重启、置顶与状态筛选
  - 端口胶囊点击直达对应 `localhost` 服务页面，无端口容器统一归类显示（`内部服务 · 无端口` / `内部服务 · DB`）
  - 支持按分类折叠分组、拖拽排序，配置自动保存在 `.exe` 所在目录（`category_order.json` / `container_config.json` / `view_mode_order.json`）
- **运维工具箱**：内置容器更新检查、批量启动已停止容器、问题诊断、数据挂载安全检查与侧滑实时日志查看抽屉。
- **桌面端友好**：Release 版本隐藏控制台黑框，内嵌多尺寸猫咪应用图标、单实例检测与自动打开浏览器。

---

## 🚀 使用方法

### 方式一：直接运行独立 `.exe`（推荐）
1. 确保 **Docker Desktop** 正在运行。
2. 双击运行打包好的 `target\release\lazydocker-control.exe`（无黑框后台启动；也可复制到桌面独立运行）。
3. 浏览器会自动打开：`http://localhost:58888`。  
   *(若服务已在运行，再次双击会直接唤起浏览器，不会重复启动)*

### 方式二：从源码编译运行
需要本地已安装 Rust 工具链（`cargo`）：

```bash
# 克隆仓库
git clone https://github.com/yoruyyds/LazyDocker.git
cd LazyDocker

# 开发模式运行
cargo run -- --port 58888

# 编译 Release 独立可执行文件
cargo build --release
```

编译产物位于 `target/release/lazydocker-control.exe`。  
常用启动参数：`--port <端口号>`（默认 `58888`）、`--no-browser`（启动时不自动打开浏览器）。

---

## ⌨️ 快捷键

- `Ctrl + K` / `/`：聚焦顶部快速搜索框
- `Esc`：关闭详情抽屉或确认弹窗
- `Shift + 点击停止`：跳过二次确认直接停止容器

---

## 📁 本地配置说明

程序运行时会在 **`.exe` 所在目录**读写以下本地配置文件（已在 `.gitignore` 中排除，避免泄露个人路径）：

- `container_config.json`：自定义显示名称、分类、置顶与排序权重
- `category_order.json`：分类分组显示顺序
- `view_mode_order.json`：左侧导航栏菜单顺序

---

## ⚠️ 注意事项

- 需要 **Docker Desktop** 或 **Docker Engine** 正在运行，且 `docker` CLI 可用。
- Windows 用户首次双击后可在任务管理器中通过 `lazydocker-control.exe` 结束后台服务。

---

## 📝 许可证

MIT License
