# MyClaw

一个简易的 OpenClaw 实现，由 [lxy](https://github.com/lxy914) 开发。

## 简介

MyClaw 是一个基于大语言模型的智能助手，通过 LangChain 框架实现 Agent 能力。它能够根据用户的指令执行各种任务，包括文件操作、目录浏览、命令执行等。

## 功能特性

- **文件操作**：读取和写入文件
- **目录浏览**：列出目录内容
- **命令执行**：执行 shell 命令
- **技能扩展**：支持通过 SKILL.md 定义自定义技能
- **Agent 能力**：基于 LLM 的智能任务规划与执行

## 项目结构

```
myclaw/
├── main.py          # 主程序入口
├── skills/          # 技能文件夹（可选）
└── README.md        # 项目说明
```

## 快速开始

1. 安装依赖：
```bash
pip install langchain langchain-openai langchain-core
```

2. 配置环境变量：
```bash
export OPENAI_API_BASE="your-api-base"
# 其他必要的环境变量
```

3. 运行程序：
```bash
python main.py
```

## 使用说明

启动后，直接输入指令即可与 Agent 对话：

- 输入问题或指令，Agent 会自动规划并执行
- 输入 `quit` 退出程序
- 输入 `reset` 清空对话上下文

## 技术栈

- Python
- LangChain
- OpenAI API (或其他兼容 API)

## 许可证

MIT License