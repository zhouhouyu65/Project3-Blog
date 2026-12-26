# Project 3 · 个人博客（Django）

深圳大学《Python 程序设计》Project 3 —— 用 Django 搭建一个可实际运行的个人博客：
访客无需登录即可阅读全部文章；登录用户可以发布文章；每篇文章**只能由它的作者修改**。

- Django 项目名：`Blog`
- 应用名：`blogs`
- 数据模型：`BlogPost`（`title`、`text`、`date_added`、`owner`）
- 技术栈：Python 3.13 · Django 5.2 · SQLite · 原生 HTML/CSS 模板

## 功能一览

| 角色 | 操作 | 结果 |
| --- | --- | --- |
| 访客（未登录） | 打开首页 / 文章详情 | 可阅读博主介绍与全部文章（按日期倒序） |
| 访客（未登录） | 访问「写文章」或编辑地址 | 302 跳转到登录页（带 `next` 参数） |
| 作者（已登录） | 填写「写新文章」表单并保存 | 新增 1 篇，`owner` 自动设为当前登录用户 |
| 作者（已登录） | 打开「编辑文章」并修改标题 | 原记录原地更新，文章总数不变，刷新后仍是新标题 |
| 其他登录用户 | 尝试编辑别人的文章 | 403 Forbidden，文章内容不变 |
| 超级用户 | 访问 `/admin/` | 在后台管理文章与用户 |

## 目录结构

```
Blog/
├── manage.py
├── requirements.txt
├── README.md
├── Blog/                    # 项目配置
│   ├── settings.py
│   ├── urls.py              # /admin/、/accounts/、博客路由
│   └── wsgi.py / asgi.py
├── blogs/                   # 博客应用
│   ├── models.py            # BlogPost 模型
│   ├── forms.py             # NewPostForm / EditPostForm 两个表单
│   ├── views.py             # index / post_detail / new_post / edit_post
│   ├── urls.py
│   ├── admin.py             # 注册 BlogPost
│   ├── tests.py             # 19 个自动化测试
│   ├── migrations/0001_initial.py
│   └── management/commands/seed_demo.py   # 一键准备演示数据
├── templates/
│   ├── base.html
│   ├── 403.html             # 无权编辑的拒绝页面
│   ├── blogs/index.html     # 公开首页（自我介绍 + 文章列表）
│   ├── blogs/post_detail.html
│   ├── blogs/post_form.html # 新增 / 编辑共用模板
│   └── registration/login.html
├── static/blogs/style.css
├── screenshots/             # 报告所用的站点截图
└── report/                  # Overleaf 实验报告源码（main.tex + figs）
```

## 本地运行

环境要求：Python 3.10 及以上（本项目在 Python 3.13 + Django 5.2 上验证）。

```bash
# 1. 创建并激活虚拟环境（Windows PowerShell）
python -m venv .venv
.\.venv\Scripts\Activate.ps1
# macOS / Linux: source .venv/bin/activate

# 2. 安装依赖
python -m pip install -r requirements.txt

# 3. 建表（数据库迁移）
python manage.py migrate

# 4. 准备演示数据（二选一）
python manage.py seed_demo      # 方式 A：一键创建 3 个账号 + 两篇初始文章
# 方式 B：按作业要求手动操作 —— 见下文「手动准备演示数据」

# 5. 启动
python manage.py runserver
```

浏览器打开 <http://127.0.0.1:8000/>。

### 演示账号（`seed_demo` 创建）

| 用户名 | 密码 | 身份 |
| --- | --- | --- |
| `zhouhouyu` | `blog123456` | 博客作者（对应作业示例中的 Mina） |
| `kai` | `kai123456` | 另一位普通用户（对应作业示例中的 Kai） |
| `admin` | `admin123456` | 超级用户，可登录 `/admin/` |

> 以上密码仅用于课程演示。

### 手动准备演示数据（作业要求的方式）

```bash
python manage.py createsuperuser     # 按提示设置用户名/邮箱/密码
python manage.py runserver
```

1. 访问 <http://127.0.0.1:8000/admin/> 并用超级用户登录；
2. 在 **Users** 中新增两位普通用户（例如 `zhouhouyu`、`kai`）；
3. 在 **博文** 中点击「增加」，录入两篇短文，`owner` 选择作者，保存；
4. 退出登录，访问首页即可看到按日期排列的两篇文章。

## 路由与页面

| 路径 | 视图 | 是否公开 | 说明 |
| --- | --- | --- | --- |
| `/` | `blogs:index` | 是 | 博主介绍 + 全部文章（标题、日期、作者、摘要） |
| `/post/<id>/` | `blogs:post_detail` | 是 | 文章全文；仅作者可见「编辑这篇文章」按钮 |
| `/post/new/` | `blogs:new_post` | 否（需登录） | 「写新文章」表单，保存时 `owner = request.user` |
| `/post/<id>/edit/` | `blogs:edit_post` | 否（仅作者） | 「编辑文章」表单；非作者返回 403 |
| `/accounts/login/` | Django `LoginView` | 是 | 登录页 |
| `/accounts/logout/` | Django `LogoutView` | 是（POST） | 退出登录 |
| `/admin/` | Django Admin | 需超级用户 | 管理文章与用户 |

## 关键实现

- **模型**（`blogs/models.py`）：`BlogPost` 含 `title`、`text`、`date_added`（`auto_now_add`）、
  `owner`（外键到 `AUTH_USER_MODEL`）；`Meta.ordering = ['-date_added', '-id']` 保证首页按日期倒序。
- **两个表单**（`blogs/forms.py`）：`NewPostForm`（新建，初始为空）与 `EditPostForm`（绑定已有记录，加载原值）。
  两者都不包含 `owner` 字段，作者只能来自当前登录用户。
- **新增**（`blogs/views.py: new_post`）：`@login_required`；`form.save(commit=False)` 后设置
  `post.owner = request.user` 再保存。
- **编辑**（`blogs/views.py: edit_post`）：`@login_required`；**在处理表单之前**先比较
  `post.owner != request.user`，不相等直接 `raise PermissionDenied`（403）；
  通过检查后用 `EditPostForm(request.POST, instance=post)` 原地更新同一条记录。
- **模板**：`post_detail.html` 只在 `user == post.owner` 时显示编辑按钮，与服务器端权限一致。

## 运行测试

```bash
python manage.py test blogs -v 2
```

共 19 个测试，覆盖：公开首页与日期排序、公开详情、访客被重定向登录、
作者新增（owner 自动设置）、作者原地编辑、非作者 403（含“先校验后处理表单”）、
同名文章互不影响、刷新后持久化、admin 列表等。

### 重置演示数据

如果想回到“只有两篇初始文章”的状态：删除 `db.sqlite3`，重新执行
`python manage.py migrate` 和 `python manage.py seed_demo` 即可。

## 截图与报告

- `screenshots/`：站点运行截图（公开首页、登录要求、作者新增/编辑、他人被拒绝 403）。
- `report/main.tex`：Overleaf 实验报告源码（XeLaTeX 编译）。
- 报告与截图均由本项目实际运行结果生成。
