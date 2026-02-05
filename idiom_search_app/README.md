# 成语检索 Web 应用

基于 Python Flask 开发的成语检索系统，支持输入两个汉字快速检索包含这两个字的成语。

## 功能特性

- 🔍 精准匹配：输入两个汉字，自动检索包含这两个字的成语
- 🎯 顺序无关：不区分两个字的输入顺序
- 📚 内置词库：内置 300+ 常用成语，无需数据库
- ✅ 输入校验：自动拦截空输入、数字、英文、特殊字符
- 🌐 局域网访问：支持局域网内其他设备访问
- 💡 美观界面：现代化的响应式 Web 界面

## 技术栈

- Python 3.8+
- Flask 3.0.0
- 纯本地数据运行

## 快速开始

### 1. 安装依赖

```bash
# 进入项目目录
cd d:/Project/idiom_search_app

# 创建虚拟环境（推荐）
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 启动应用

```bash
python app.py
```

### 3. 访问应用

启动成功后，您会看到类似以下输出：

```
 * Serving Flask app 'app'
 * Debug mode: on
WARNING: This is a development server. Do not use it in a production deployment.
 * Running on http://0.0.0.0:5000
```

**访问地址：**
- 本机访问：http://localhost:5000 或 http://127.0.0.1:5000
- 局域网访问：http://[您的局域网IP]:5000
  - 查看本机IP地址（Windows）：`ipconfig`
  - 查看本机IP地址（Linux/Mac）：`ifconfig` 或 `ip addr`

示例：如果您的局域网IP是 `192.168.1.100`，则在局域网内其他设备访问地址为：
```
http://192.168.1.100:5000
```

## 使用说明

1. 在输入框中输入两个汉字（如：一心、三心、人山等）
2. 点击"检索"按钮
3. 系统会展示所有同时包含这两个字的成语
4. 如果没有匹配结果，会提示"未找到匹配成语"

## 项目结构

```
idiom_search_app/
├── app.py              # 主程序文件（包含完整功能）
├── requirements.txt    # 依赖文件
└── README.md          # 说明文档
```

## 常见问题排查

### 问题1：端口 5000 被占用

**症状：**
```
OSError: [WinError 10048] Address already in use
```

**解决方案：**

**方法一：关闭占用端口的程序**

```bash
# Windows 查看 5000 端口占用情况
netstat -ano | findstr :5000

# 根据显示的 PID 杀死进程
taskkill /PID <进程ID> /F
```

**方法二：修改端口号**

编辑 `app.py` 文件，修改最后一行：

```python
# 将 port=5000 改为其他端口，如 port=5001
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
```

### 问题2：防火墙拦截

**症状：**
- 本机可以访问 http://localhost:5000
- 局域网其他设备无法访问

**解决方案：**

**Windows 防火墙设置：**

1. 打开"Windows Defender 防火墙"
2. 点击"允许应用通过防火墙"
3. 点击"更改设置" → "允许其他应用"
4. 添加 Python 解释器路径（如：`C:\Python39\python.exe`）
5. 勾选专用网络和公用网络

**或使用命令行（需要管理员权限）：**

```powershell
# 添加防火墙规则
New-NetFirewallRule -DisplayName "Flask App" -Direction Inbound -LocalPort 5000 -Protocol TCP -Action Allow
```

### 问题3：Python 版本过低

**症状：**
```
SyntaxError: f-string expressions cannot contain backslashes
```

**解决方案：**

升级 Python 到 3.8 或更高版本：

```bash
# 下载地址：https://www.python.org/downloads/
```

### 问题4：依赖安装失败

**症状：**
```
ERROR: Could not find a version that satisfies the requirement Flask
```

**解决方案：**

```bash
# 升级 pip
python -m pip install --upgrade pip

# 使用国内镜像源安装
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 问题5：访问时显示"无法访问此网站"

**排查步骤：**

1. 检查应用是否正在运行
2. 确认输入的地址正确
3. 尝试使用 `localhost` 而非 `0.0.0.0`
4. 检查网络连接
5. 查看防火墙设置

## 开发说明

### 修改成语数据

编辑 `app.py` 文件中的 `IDIOM_DATABASE` 列表即可扩展或修改成语词库。

### 调整页面样式

HTML 和 CSS 均内嵌在 `HTML_TEMPLATE` 变量中，可直接修改。

### 生产环境部署

此应用使用 Flask 开发服务器，仅适用于开发环境。生产环境建议使用：
- Gunicorn + Nginx
- uWSGI + Nginx
- 其他 WSGI 服务器

## 性能参数

- 成语数量：300+ 条
- 单文件封装：所有功能在 app.py 中
- 内存占用：约 5-10MB
- 响应时间：< 10ms

## 许可证

本项目仅供学习使用。

## 联系方式

如有问题或建议，欢迎反馈。
