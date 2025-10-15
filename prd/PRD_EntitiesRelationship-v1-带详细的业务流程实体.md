# 智能自动化脚本生成平台 - 核心实体关系设计

## 1. 实体关系图概览

下图展示了平台的核心数据模型及其关系。这个设计充分考虑了产品的核心功能需求，包括用户管理、脚本生成、对话交互、人机协作、自动化测试、脚本执行和定时任务等。

```mermaid
erDiagram
    USER ||--o{ SCRIPT : creates
    USER ||--o{ CONVERSATION : has
    USER ||--o{ EXECUTION_HISTORY : triggers
    USER ||--o{ SCHEDULED_TASK : schedules
    
    SCRIPT ||--o{ SCRIPT_VERSION : has
    SCRIPT ||--o{ EXECUTION_HISTORY : executed_by
    SCRIPT ||--o{ SCHEDULED_TASK : scheduled_in
    SCRIPT ||--o{ SCRIPT_STEP : contains
    SCRIPT ||--o{ TEST_RESULT : tested_by
    
    CONVERSATION ||--o{ MESSAGE : contains
    CONVERSATION ||--|| SCRIPT : generates
    
    MESSAGE ||--o{ USER_INTERVENTION : triggers
    
    SCRIPT_VERSION ||--o{ CODE_FILE : includes
    
    EXECUTION_HISTORY ||--o{ EXECUTION_LOG : generates
    EXECUTION_HISTORY ||--o{ EXECUTION_STEP_RESULT : records
    
    SCHEDULED_TASK ||--o{ EXECUTION_HISTORY : creates
    
    TEST_RESULT ||--o{ TEST_STEP_RESULT : contains
    
    USER {
        string user_id PK
        string email
        string name
        string avatar_url
        datetime created_at
        datetime last_login
        string subscription_plan
    }
    
    SCRIPT {
        string script_id PK
        string user_id FK
        string name
        string description
        string category
        string status
        string current_version_id FK
        datetime created_at
        datetime updated_at
        int total_runs
        float success_rate
    }
    
    SCRIPT_VERSION {
        string version_id PK
        string script_id FK
        string version_number
        string code_language
        json metadata
        datetime created_at
        string created_by
    }
    
    CODE_FILE {
        string file_id PK
        string version_id FK
        string file_name
        string file_path
        text content
        string file_type
    }
    
    SCRIPT_STEP {
        string step_id PK
        string script_id FK
        int step_order
        string step_type
        string description
        json parameters
        int estimated_duration
    }
    
    CONVERSATION {
        string conversation_id PK
        string user_id FK
        string script_id FK
        string status
        datetime started_at
        datetime completed_at
    }
    
    MESSAGE {
        string message_id PK
        string conversation_id FK
        string sender_type
        text content
        json interactive_elements
        datetime timestamp
    }
    
    USER_INTERVENTION {
        string intervention_id PK
        string message_id FK
        string intervention_type
        json intervention_data
        datetime timestamp
        string resolution_status
    }
    
    TEST_RESULT {
        string test_id PK
        string script_id FK
        string version_id FK
        string status
        int total_steps
        int passed_steps
        int failed_steps
        int duration_seconds
        float performance_score
        float stability_score
        datetime tested_at
    }
    
    TEST_STEP_RESULT {
        string test_step_id PK
        string test_id FK
        int step_order
        string step_name
        string status
        text error_message
        text ai_diagnosis
        json fix_suggestions
        int duration_ms
    }
    
    EXECUTION_HISTORY {
        string execution_id PK
        string script_id FK
        string user_id FK
        string scheduled_task_id FK
        string trigger_type
        string status
        datetime started_at
        datetime completed_at
        int duration_seconds
        json input_parameters
        json output_summary
    }
    
    EXECUTION_LOG {
        string log_id PK
        string execution_id FK
        string log_level
        text message
        datetime timestamp
    }
    
    EXECUTION_STEP_RESULT {
        string step_result_id PK
        string execution_id FK
        int step_order
        string step_name
        string status
        datetime started_at
        datetime completed_at
        text error_message
    }
    
    SCHEDULED_TASK {
        string task_id PK
        string script_id FK
        string user_id FK
        string schedule_type
        string cron_expression
        json schedule_config
        boolean is_active
        datetime next_run_at
        datetime created_at
        datetime updated_at
    }
```

---

## 2. 核心实体详解

### 2.1 用户相关实体

#### USER (用户)
**描述**：系统的核心主体，代表使用平台的每一位用户。

**关键字段**：
- `user_id`：用户唯一标识符
- `email`：用户邮箱，用于登录和通知
- `name`：用户姓名
- `avatar_url`：用户头像URL
- `subscription_plan`：订阅计划（如免费版、专业版、企业版）
- `created_at`：注册时间
- `last_login`：最后登录时间

**关系**：
- 一个用户可以创建多个脚本
- 一个用户可以有多个对话会话
- 一个用户可以触发多次脚本执行
- 一个用户可以设置多个定时任务

#### MEMBER（成员）
略，多租户的设计不过多描述

---

### 2.2 业务流程相关实体
#### Businessflow（业务流程）
**描述**：Businessflow 是比 Script 更高层次的业务抽象，它代表用户的一个完整业务需求。一个 Businessflow 可以包含：
- 多个 Script/tool
- AI 决策节点：在运行时由大模型进行判断和调度
- 人工审核节点：需要用户确认或输入
- 条件分支：根据执行结果选择不同路径
- 循环逻辑：重复执行某些步骤直到满足条件

**关键字段**：
- `businessflow_id`：业务流程唯一标识符
- `user_id`：业务流程所属用户
- `name`：业务流程名称（如"每日新闻采集"）
- `flow_description`：流程的业务描述，描述这个业务流程能做什么
- `flow_bus_doc`：流程的需求文档，详细阐述流程的业务需求
- `flow_bus_map`：流程的业务流程图，nmd文档，用图形化的结构展示流程的关键业务节点
- `flow_tools`：业务流程所需要使用的
- `status`：流程状态
  - `draft`：草稿，正在设计中
  - `active`：已激活，可以运行
  - `disabled`：已禁用，无法被运行
  - `archived`：已归档


**flow_definition说明**：
- `flow_definition` 是 Businessflow 的核心配置，采用类似 **有向无环图（DAG）** 的结构。
- 在 `flow_definition` 中，使用 `${}` 语法引用变量：
    - `${Businessflow.input.xxx}`：Businessflow 的输入参数
    - `${node_1.output.xxx}`：节点1的输出数据
    - `${context.xxx}`：执行上下文中的全局变量
    - `${env.xxx}`：环境变量
- 举例：
```json
{
  "version": "1.0",
  "nodes": [
    {
      "id": "node_1",
      "type": "script_execution",
      "name": "采集竞品价格",
      "config": {
        "script_id": "script_abc123",
        "input_mapping": {
          "target_url": "${Businessflow.input.competitor_url}"
        },
        "output_mapping": {
          "prices": "${node.output.scraped_prices}"
        }
      },
      "position": {"x": 100, "y": 100}
    },
    {
      "id": "node_2",
      "type": "ai_decision",
      "name": "分析价格趋势",
      "config": {
        "model": "gpt-4",
        "prompt_template": "分析以下价格数据：${node_1.output.prices}，判断是否需要调价。",
        "output_schema": {
          "should_adjust": "boolean",
          "reason": "string",
          "suggested_price": "number"
        }
      },
      "position": {"x": 300, "y": 100}
    },
    {
      "id": "node_3",
      "type": "condition",
      "name": "判断是否需要调价",
      "config": {
        "condition": "${node_2.output.should_adjust} == true"
      },
      "position": {"x": 500, "y": 100}
    },
    {
      "id": "node_4",
      "type": "human_review",
      "name": "运营审核调价方案",
      "config": {
        "review_type": "approval",
        "timeout": 3600,
        "review_data": {
          "current_price": "${Businessflow.input.current_price}",
          "suggested_price": "${node_2.output.suggested_price}",
          "reason": "${node_2.output.reason}"
        }
      },
      "position": {"x": 700, "y": 50}
    },
    {
      "id": "node_5",
      "type": "script_execution",
      "name": "更新商品价格",
      "config": {
        "script_id": "script_def456",
        "input_mapping": {
          "new_price": "${node_2.output.suggested_price}"
        }
      },
      "position": {"x": 900, "y": 50}
    },
    {
      "id": "node_6",
      "type": "script_execution",
      "name": "生成监控报告",
      "config": {
        "script_id": "script_ghi789"
      },
      "position": {"x": 700, "y": 200}
    }
  ],
  "edges": [
    {
      "id": "edge_1",
      "source": "node_1",
      "target": "node_2"
    },
    {
      "id": "edge_2",
      "source": "node_2",
      "target": "node_3"
    },
    {
      "id": "edge_3",
      "source": "node_3",
      "target": "node_4",
      "condition": "${node_2.output.should_adjust} == true",
      "label": "需要调价"
    },
    {
      "id": "edge_4",
      "source": "node_3",
      "target": "node_6",
      "condition": "${node_2.output.should_adjust} == false",
      "label": "不需要调价"
    },
    {
      "id": "edge_5",
      "source": "node_4",
      "target": "node_5",
      "condition": "${node_4.output.approved} == true",
      "label": "审核通过"
    },
    {
      "id": "edge_6",
      "source": "node_4",
      "target": "node_6",
      "condition": "${node_4.output.approved} == false",
      "label": "审核拒绝"
    },
    {
      "id": "edge_7",
      "source": "node_5",
      "target": "node_6"
    }
  ],
  "global_config": {
    "max_execution_time": 3600,
    "retry_policy": {
      "max_retries": 3,
      "retry_delay": 60
    },
    "notification": {
      "on_success": ["email"],
      "on_failure": ["email", "sms"]
    }
  }
}
```

**关系**：
- **Script**：原子级的自动化脚本，专注于单一任务（如"采集网页数据"、"发送邮件"）
- **Tool**：原子级的工具能力，专注与单一场景/应用（如“发送飞书消息”、“获取飞书文档内容”）
- **Businessflow**：业务级的流程编排，组合多个 Script 和 AI 决策，完成复杂业务


**关系类型**：
- 一个 Businessflow 可以包含多个 Script、tool等（通过 Businessflow_NODE 关联）
- 一个 Script/tool 可以被多个 Businessflow 复用
- Businessflow 的节点执行会创建对应的 Script 执行记录（EXECUTION_HISTORY）


#### BusinessflowVersion（业务流程版本）
**描述**：Businessflow 的版本管理，支持流程的迭代和回滚。
**关键字段**：
- `version_id`：版本唯一标识符
- `Businessflow_id`：所属业务流程
- `version_number`：版本号（如"v1.0"、"v1.1"）
- `flow_definition`：流程定义（JSON格式，包含节点、连接、条件等）
- `change_summary`：变更摘要（版本更新说明）
- `created_at`：创建时间
- `created_by`：创建者（用户ID或"AI"）


#### Businessflow_NODE（流程节点）
**描述**：Businessflow 中的每个节点，可以是脚本执行、AI决策、人工审核等。
**关键字段**：
- node_id
- Businessflow_id
- node_name
- node_type
- node_order
- node_config
- script_id
- created_at

**node_type 类型说明**：

| 节点类型 | 描述 | 配置示例 |
|---------|------|---------|
| **script_execution** | 执行一个脚本 | `{"script_id": "xxx", "input_mapping": {...}}` |
| **tool_execution** | 调用一个工具 | `{"tool_id": "xxx", "input_mapping": {...}}` |
| **ai_decision** | AI进行决策或数据处理 | `{"prompt_template": "...", "model": "gpt-4", "output_schema": {...}}` |
| **human_review** | 需要人工审核或输入 | `{"review_type": "approval", "timeout": 3600, "assignee": "user_id"}` |
| **condition** | 条件分支 | `{"condition_expression": "...", "branches": [...]}` |
| **loop** | 循环执行 | `{"loop_type": "for_each", "items_source": "...", "max_iterations": 100}` |
| **parallel** | 并行执行多个子流程 | `{"parallel_nodes": [...], "wait_for_all": true}` |

#### Businessflow_EDGE (流程连接)
**描述**：定义 Businessflow 中节点之间的连接关系和执行顺序。
**关键字段**：
- edge_id
- Businessflow_id
- source_node_id
- target_node_id
- condition_expression
- edge_label
- created_at
---

#### Businessflow_EXECUTION (业务流程执行)
**描述**：Businessflow 的每次运行记录，类似于 EXECUTION_HISTORY，但针对整个业务流程。
**关键字段**：
- execution_id
- Businessflow_id
version_id
user_id
trigger_type
scheduled_task_id
status
started_at
completed_at
duration_seconds
input_data
output_data
execution_context

**execution_context 说明**：
这是一个关键字段，用于在 Businessflow 的不同节点之间传递数据。例如：
```json
{
  "node_1_output": {
    "scraped_data": [...],
    "count": 50
  },
  "node_2_output": {
    "ai_analysis": {...},
    "decision": "approve"
  },
  "global_variables": {
    "user_email": "user@example.com",
    "execution_date": "2025-10-14"
  }
}
```

#### Businessflow_NODE_EXECUTION (流程节点执行)
**描述**：Businessflow 执行过程中每个节点的执行记录。
**关键字段**：
```
    node_execution_id VARCHAR(36) PRIMARY KEY,
    Businessflow_execution_id VARCHAR(36) NOT NULL,
    node_id VARCHAR(36) NOT NULL,
    
    -- 执行顺序
    execution_order INT,
    
    -- 执行状态
    status VARCHAR(50) DEFAULT 'pending',
    -- pending, running, completed, failed, skipped, waiting_for_human
    
    -- 时间信息
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    duration_seconds INT,
    
    -- 输入输出
    input_data JSON,
    output_data JSON,
    
    -- 关联的脚本执行（如果节点类型是script_execution）
    script_execution_id VARCHAR(36),
    
    -- 错误信息
    error_message TEXT,
    retry_count INT DEFAULT 0,
```

#### AI_DECISION_LOG (AI决策日志)
**描述**：记录 Businessflow 中 AI 决策节点的详细信息，用于审计和优化。
**关键字段**：
```
    decision_id VARCHAR(36) PRIMARY KEY,
    Businessflow_execution_id VARCHAR(36) NOT NULL,
    node_execution_id VARCHAR(36) NOT NULL,
    
    -- AI调用信息
    model_name VARCHAR(100),
    -- gpt-4, claude-3, etc.
    prompt TEXT,
    response TEXT,
    
    -- 决策结果
    decision_output JSON,
    confidence_score DECIMAL(5,2),
    
    -- 成本和性能
    tokens_used INT,
    cost_usd DECIMAL(10,4),
    latency_ms INT,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
```

#### HUMAN_REVIEW_TASK (人工审核任务)
**描述**：Businessflow 中需要人工介入的审核任务。
**关键字段**：
```
    task_id VARCHAR(36) PRIMARY KEY,
    Businessflow_execution_id VARCHAR(36) NOT NULL,
    node_execution_id VARCHAR(36) NOT NULL,
    
    -- 任务信息
    task_type VARCHAR(50),
    -- approval, data_input, selection, verification
    task_title VARCHAR(255),
    task_description TEXT,
    
    -- 审核数据
    review_data JSON,
    -- 需要审核的数据
    
    -- 分配信息
    assigned_to VARCHAR(36),
    assigned_at TIMESTAMP,
    
    -- 任务状态
    status VARCHAR(50) DEFAULT 'pending',
    -- pending, in_progress, completed, rejected, timeout
    
    -- 审核结果
    review_result JSON,
    reviewed_by VARCHAR(36),
    reviewed_at TIMESTAMP,
    review_comment TEXT,
    
    -- 超时设置
    timeout_seconds INT,
    timeout_at TIMESTAMP,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
```




### 2.3 脚本相关实体

#### SCRIPT (脚本)
**描述**：用户通过自然语言创建的自动化脚本的核心实体。每个脚本代表一个完整的自动化任务。

**关键字段**：
- `script_id`：脚本唯一标识符
- `user_id`：脚本所属用户
- `name`：脚本名称（如"每日新闻采集"）
- `description`：脚本功能描述
- `status`：脚本状态（如"设计中"、"测试中"、"已完成"、"已归档"）
- `current_version_id`：当前活跃版本ID
- `total_runs`：总运行次数
- `success_rate`：成功率（百分比）

**关系**：
- 一个脚本可以有多个版本（支持版本管理）
- 一个脚本包含多个执行步骤
- 一个脚本可以被执行多次
- 一个脚本可以有多个测试结果
- 一个脚本可以被多个定时任务调度

**设计考虑**：
- 脚本与版本分离，支持用户查看历史版本、回滚到旧版本
- 记录运行统计数据，帮助用户了解脚本的可靠性

#### SCRIPT_VERSION (脚本版本)
**描述**：脚本的版本管理实体。每次脚本修改都会生成新版本，确保可追溯性。

**关键字段**：
- `version_id`：版本唯一标识符
- `script_id`：所属脚本
- `version_number`：版本号（如"v1.0"、"v1.1"）
- `code_language`：代码语言（如"Python"、"JavaScript"）
- `metadata`：版本元数据（JSON格式，包括依赖项、环境要求等）
- `input_parameters`：版本入参，运行此脚本必须提供的参数及参数说明
- `created_at`：创建时间
- `created_by`：创建者（用户ID或"AI"）

**关系**：
- 一个版本包含多个代码文件

**设计考虑**：
- 支持多语言脚本生成（当前只有Python，但是不排除未来有其他语言的可能，因此设计此字段）
- 元数据存储依赖项信息

#### CODE_FILE (代码文件)
**描述**：脚本版本中的具体代码文件。一个复杂脚本可能包含多个文件。

**关键字段**：
- `file_id`：文件唯一标识符
- `version_id`：所属版本
- `file_name`：文件名（如"main.py"、"config.json"）
- `file_path`：文件相对路径
- `content`：文件内容（代码或配置）
- `file_type`：文件类型（如"script"、"config"、"readme"）

**设计考虑**：
- 支持多文件脚本，便于组织复杂的自动化任务
- 可以包含配置文件、说明文档等辅助文件

#### SCRIPT_STEP (脚本步骤)
**描述**：脚本的执行步骤分解。每个步骤代表一个原子操作（如"打开浏览器"、"点击按钮"）。

**关键字段**：
- `step_id`：步骤唯一标识符
- `script_id`：所属脚本
- `step_order`：步骤顺序
- `step_type`：步骤类型（如"browser_action"、"data_extraction"、"file_operation"）
- `description`：步骤描述（通俗语言）
- `parameters`：步骤参数（JSON格式）
- `estimated_duration`：预计耗时（秒）

**设计考虑**：
- 步骤信息用于在UI中展示流程图和执行进度
- 参数以JSON格式存储，支持灵活的步骤配置

---

### 2.4 对话与人机协作实体

#### CONVERSATION (对话会话)
**描述**：用户与AI进行需求确认和脚本设计的对话会话。每个脚本的创建都对应一个对话会话。

**关键字段**：
- `conversation_id`：会话唯一标识符
- `user_id`：用户ID
- `script_id`：生成的脚本ID（会话完成后关联）
- `status`：会话状态（如"进行中"、"已完成"、"已放弃"）
- `started_at`：会话开始时间
- `completed_at`：会话完成时间

**关系**：
- 一个会话包含多条消息
- 一个会话最终生成一个脚本

**设计考虑**：
- 保留完整对话历史，便于用户回顾和AI学习优化

#### MESSAGE (消息)
**描述**：对话会话中的每一条消息，可以是用户发送的，也可以是AI回复的。

**关键字段**：
- `message_id`：消息唯一标识符
- `conversation_id`：所属会话
- `sender_type`：发送者类型（"user"或"ai"）
- `content`：消息内容（文本）
- `interactive_elements`：交互元素（JSON格式，如内嵌的选择框、输入框）
- `timestamp`：消息时间戳

**关系**：
- 一条消息可能触发多次用户介入

**设计考虑**：
- `interactive_elements`字段存储AI消息中的内嵌表单，支持富交互
- 完整记录对话，支持"撤销"功能

#### USER_INTERVENTION (用户介入)
**描述**：在脚本设计过程中，AI遇到困难时请求用户介入的记录。这是"人机协作"的核心数据。

**关键字段**：
- `intervention_id`：介入记录唯一标识符
- `message_id`：触发介入的消息ID
- `intervention_type`：介入类型（如"element_selection"、"text_description"、"manual_demo"）
- `intervention_data`：介入数据（JSON格式，如用户点击的元素坐标、描述文本等）
- `timestamp`：介入时间
- `resolution_status`：解决状态（如"已解决"、"已跳过"）

**设计考虑**：
- 记录所有用户介入，用于AI学习和优化
- 支持多种介入方式，数据以JSON格式灵活存储

---

### 2.5 测试相关实体

#### TEST_RESULT (测试结果)
**描述**：脚本自动化测试的整体结果。每次测试都会生成一条记录。

**关键字段**：
- `test_id`：测试唯一标识符
- `script_id`：被测试的脚本ID
- `version_id`：被测试的版本ID
- `status`：测试状态（如"通过"、"失败"、"部分通过"）
- `total_steps`：总步骤数
- `passed_steps`：通过步骤数
- `failed_steps`：失败步骤数
- `duration_seconds`：测试总耗时
- `performance_score`：性能评分（0-100）
- `stability_score`：稳定性评分（0-100）
- `tested_at`：测试时间

**关系**：
- 一个测试结果包含多个步骤测试结果

**设计考虑**：
- 记录详细的测试指标，帮助用户评估脚本质量
- 支持多轮测试，每次修复后重新测试

#### TEST_STEP_RESULT (测试步骤结果)
**描述**：测试过程中每个步骤的执行结果。

**关键字段**：
- `test_step_id`：测试步骤唯一标识符
- `test_id`：所属测试
- `step_order`：步骤顺序
- `step_name`：步骤名称
- `status`：步骤状态（如"成功"、"失败"、"跳过"）
- `error_message`：错误信息（如果失败）
- `ai_diagnosis`：AI诊断结果
- `fix_suggestions`：修复建议（JSON格式）
- `duration_ms`：步骤耗时（毫秒）

**设计考虑**：
- 详细记录每个步骤的执行情况，便于定位问题
- AI诊断和修复建议直接存储，支持"一键修复"功能

---

### 2.6 执行相关实体

#### EXECUTION_HISTORY (执行历史)
**描述**：脚本的每次实际运行记录。无论是手动触发还是定时任务触发，都会生成执行历史。

**关键字段**：
- `execution_id`：执行唯一标识符
- `script_id`：被执行的脚本ID
- `user_id`：触发用户ID
- `scheduled_task_id`：如果是定时任务触发，记录任务ID
- `trigger_type`：触发类型（如"manual"、"scheduled"）
- `status`：执行状态（如"运行中"、"成功"、"失败"）
- `started_at`：开始时间
- `completed_at`：完成时间
- `duration_seconds`：执行耗时
- `input_parameters`：输入参数（JSON格式）
- `output_summary`：输出摘要（JSON格式，如采集了多少条数据、保存路径等）

**关系**：
- 一次执行生成多条执行日志
- 一次执行记录多个步骤的执行结果

**设计考虑**：
- 完整记录每次执行的上下文，便于追溯和分析
- 输出摘要以JSON格式存储，支持灵活的结果展示

#### EXECUTION_LOG (执行日志)
**描述**：脚本执行过程中的详细日志。

**关键字段**：
- `log_id`：日志唯一标识符
- `execution_id`：所属执行
- `log_level`：日志级别（如"INFO"、"WARNING"、"ERROR"）
- `message`：日志消息
- `timestamp`：日志时间戳

**设计考虑**：
- 实时记录执行日志，支持在UI中实时展示
- 日志级别便于筛选和问题定位

#### EXECUTION_STEP_RESULT (执行步骤结果)
**描述**：实际执行时每个步骤的结果。

**关键字段**：
- `step_result_id`：步骤结果唯一标识符
- `execution_id`：所属执行
- `step_order`：步骤顺序
- `step_name`：步骤名称
- `status`：步骤状态
- `started_at`：步骤开始时间
- `completed_at`：步骤完成时间
- `error_message`：错误信息（如果失败）

**设计考虑**：
- 记录每个步骤的时间，便于性能分析
- 与测试步骤结果类似，但用于实际执行场景

---

### 2.7 定时任务实体

#### SCHEDULED_TASK (定时任务)
**描述**：用户为脚本设置的定时运行规则。

**关键字段**：
- `task_id`：任务唯一标识符
- `script_id`：关联的脚本ID
- `user_id`：创建用户ID
- `schedule_type`：调度类型（如"daily"、"weekly"、"monthly"、"cron"）
- `cron_expression`：Cron表达式（如果使用Cron调度）
- `schedule_config`：调度配置（JSON格式，如具体时间、运行条件等）
- `is_active`：是否激活
- `next_run_at`：下次运行时间
- `created_at`：创建时间
- `updated_at`：更新时间

**关系**：
- 一个定时任务可以触发多次执行

**设计考虑**：
- 支持多种调度类型，满足不同用户需求
- `next_run_at`字段便于调度系统快速查询待执行任务
- `schedule_config`以JSON格式存储复杂的调度规则（如"仅工作日"、"失败重试"等）

---

## 3. 关键关系说明

### 3.1 脚本生命周期
```
USER → CONVERSATION → MESSAGE → SCRIPT → SCRIPT_VERSION → CODE_FILE
                                    ↓
                              TEST_RESULT → TEST_STEP_RESULT
                                    ↓
                              EXECUTION_HISTORY → EXECUTION_LOG
```

**流程说明**：
1. 用户发起对话，通过消息与AI交互
2. 对话完成后生成脚本
3. 脚本包含版本和代码文件
4. 脚本经过自动化测试
5. 测试通过后可以执行，生成执行历史和日志

### 3.2 人机协作流程
```
MESSAGE (AI请求帮助) → USER_INTERVENTION (用户提供指导) → MESSAGE (AI继续设计)
```

**流程说明**：
- AI在设计脚本时遇到困难，通过消息请求用户介入
- 用户提供指导（选择、标注或描述）
- 系统记录介入数据
- AI根据用户指导继续完成设计

### 3.3 定时执行流程
```
SCHEDULED_TASK → EXECUTION_HISTORY → EXECUTION_STEP_RESULT
                                   → EXECUTION_LOG
```

**流程说明**：
- 定时任务到期时自动触发脚本执行
- 生成执行历史记录
- 记录每个步骤的结果和详细日志

---

## 4. 数据库设计建议

### 4.1 索引策略
为了确保系统性能，建议在以下字段上建立索引：

- `USER.email`：用于登录查询
- `SCRIPT.user_id`：用于查询用户的所有脚本
- `SCRIPT.status`：用于筛选不同状态的脚本
- `EXECUTION_HISTORY.script_id`：用于查询脚本的执行历史
- `EXECUTION_HISTORY.user_id`：用于查询用户的执行历史
- `SCHEDULED_TASK.next_run_at`：用于调度系统快速查询待执行任务
- `MESSAGE.conversation_id`：用于快速加载对话历史

### 4.2 数据分区建议
对于可能快速增长的表，建议采用分区策略：

- `EXECUTION_LOG`：按时间分区（如按月），便于归档和清理旧日志
- `EXECUTION_HISTORY`：按时间分区，提高查询性能

### 4.3 数据归档策略
- **执行日志**：保留最近3个月的详细日志，旧日志归档或删除
- **测试结果**：保留最近10次测试结果，旧结果可归档
- **对话历史**：永久保留，但可以压缩存储

---

## 5. 扩展性考虑

### 5.1 未来可能新增的实体

#### SCRIPT_TEMPLATE (脚本模板)
**描述**：官方或用户分享的脚本模板，便于快速创建常见任务。

**关键字段**：
- `template_id`
- `name`
- `description`
- `category`
- `author_id`
- `is_official`
- `usage_count`

#### TEAM (团队)
**描述**：支持企业用户的团队协作功能。

**关键字段**：
- `team_id`
- `team_name`
- `owner_id`
- `subscription_plan`

#### TEAM_MEMBER (团队成员)
**描述**：团队成员关系。

**关键字段**：
- `member_id`
- `team_id`
- `user_id`
- `role`（如"owner"、"admin"、"member"）

#### SCRIPT_SHARE (脚本分享)
**描述**：用户之间或团队内部的脚本分享。

**关键字段**：
- `share_id`
- `script_id`
- `shared_by`
- `shared_to`（用户ID或团队ID）
- `permission`（如"view"、"run"、"edit"）

### 5.2 性能优化实体

#### SCRIPT_CACHE (脚本缓存)
**描述**：缓存脚本的执行结果，避免重复执行。

**关键字段**：
- `cache_id`
- `script_id`
- `input_hash`（输入参数的哈希值）
- `output_data`
- `cached_at`
- `expires_at`

---

## 6. 总结

这套实体关系设计充分考虑了智能自动化脚本生成平台的核心功能需求：

✅ **用户管理**：支持用户注册、订阅管理
✅ **脚本生命周期**：从创建、版本管理到执行，全流程覆盖
✅ **对话交互**：完整记录用户与AI的对话过程
✅ **人机协作**：记录用户介入的详细数据
✅ **自动化测试**：详细的测试结果和步骤记录
✅ **脚本执行**：完整的执行历史、日志和结果
✅ **定时任务**：灵活的调度配置

这个设计具有良好的扩展性，可以在未来轻松添加团队协作、脚本市场、缓存优化等高级功能。

