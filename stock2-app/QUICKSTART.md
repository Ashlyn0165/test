# 🚀 Stock2-App 快速启动指南

## 📋 第一步：安装 Node.js

如果还没有安装 Node.js：
1. 访问 https://nodejs.org/
2. 下载并安装 LTS 版本（推荐）
3. 验证安装：
   ```bash
   node --version
   npm --version
   ```

## 🔑 第二步：获取 API Key

1. 访问 https://www.alphavantage.co/support/#api-key
2. 填写表单获取免费 API Key
3. 复制你的 API Key（类似：`ABC123XYZ456`）

## ⚙️ 第三步：配置项目

1. **打开 `.env` 文件**
   - 位置：`d:/Project/stock2-app/.env`
   
2. **替换 API Key**
   ```env
   # 将 demo 替换为你的实际 API Key
   ALPHA_VANTAGE_API_KEY=你的API_Key
   ```

## 📦 第四步：安装依赖

在 VS Code 终端中运行：

```bash
# 进入项目目录
cd d:/Project/stock2-app

# 安装依赖包
npm install
```

等待安装完成（大约1-2分钟）

## 🎯 第五步：启动服务器

```bash
# 启动服务器
npm start
```

你会看到：
```
🚀 Server running at http://localhost:3006
📊 Access the app at http://localhost:3006
📖 API docs at http://localhost:3006/api/docs
❤️  Health check at http://localhost:3006/health
```

## 🌐 第六步：打开浏览器

在浏览器中访问：
```
http://localhost:3006
```

## 🎉 第七步：开始使用！

### 方式 1：使用下拉菜单
1. 从下拉菜单选择股票（如 AAPL - Apple Inc.）
2. 点击 "Analyze" 按钮
3. 等待 13 秒（API 限流要求）
4. 查看图表和指标

### 方式 2：快捷按钮
1. 直接点击快捷按钮（AAPL, MSFT, GOOGL 等）
2. 自动分析

### 方式 3：自定义股票
1. 在 "Or enter custom symbol" 输入框输入股票代码（如 IBM）
2. 点击 "Analyze"

## 📊 查看结果

成功后你会看到：
- **4个信息卡片**：当前价格、SMA20、SMA50、RSI
- **价格图表**：带有 20日和50日移动平均线
- **RSI 图表**：相对强弱指标（超买/超卖区域）

## ⚠️ 常见问题

### 问题1：`npm install` 失败
**解决**：使用国内镜像
```bash
npm install --registry=https://registry.npmmirror.com
```

### 问题2：无法获取数据
**检查**：
- API Key 是否正确配置在 `.env` 文件中
- 是否等待了 13 秒（首次请求）
- 网络连接是否正常

### 问题3：端口 3006 被占用
**解决**：修改 `.env` 文件中的端口
```env
PORT=3007
```

### 问题4：Demo API Key 限制
使用 `demo` key 只能查询少数几个股票（如 IBM），建议申请个人 API Key。

## 🛑 停止服务器

在终端按 `Ctrl + C`

## 📝 测试建议

1. **首次测试**：使用 AAPL（数据最稳定）
2. **等待时间**：首次请求需要等待 13+ 秒
3. **缓存机制**：1小时内再次查询同一股票会立即返回（从缓存）

## 🔍 调试

查看日志文件：
```bash
# 查看所有日志
type logs\combined.log

# 查看错误日志
type logs\error.log
```

## 📚 更多信息

- 完整文档：查看 `README.md`
- API 文档：http://localhost:3006/api/docs
- 健康检查：http://localhost:3006/health

---

**祝使用愉快！📈**
