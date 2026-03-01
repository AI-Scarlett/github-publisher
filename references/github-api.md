# GitHub API 参考

## 认证方式

使用 Personal Access Token (PAT) 进行认证：

```
Authorization: token ghp_xxx
```

## 创建 Token

1. 访问 https://github.com/settings/tokens
2. 点击 "Generate new token"
3. 选择权限：
   - `repo` - 完整仓库控制（推荐）
   - `public_repo` - 仅公开仓库
   - `workflow` - GitHub Actions
4. 生成并保存 Token（只显示一次！）

## 常用 API

### 创建仓库

```http
POST /user/repos
Content-Type: application/json
Authorization: token ghp_xxx

{
  "name": "my-repo",
  "description": "项目描述",
  "private": false,
  "auto_init": false,
  "homepage": "https://example.com"
}
```

### 更新仓库

```http
PATCH /repos/{owner}/{repo}
Content-Type: application/json
Authorization: token ghp_xxx

{
  "description": "新描述",
  "homepage": "https://new-url.com"
}
```

### 删除仓库

```http
DELETE /repos/{owner}/{repo}
Authorization: token ghp_xxx
```

### 添加 Topics

```http
PUT /repos/{owner}/{repo}/topics
Accept: application/vnd.github.mercy-preview+json
Authorization: token ghp_xxx

{
  "names": ["ai", "llm", "tool"]
}
```

### 列出仓库

```http
GET /user/repos?sort=updated&per_page=30
Authorization: token ghp_xxx
```

### 获取用户信息

```http
GET /user
Authorization: token ghp_xxx
```

## 响应码

| 状态码 | 含义 |
|--------|------|
| 200 | 成功 |
| 201 | 创建成功 |
| 204 | 删除成功 |
| 401 | 认证失败 |
| 403 | 权限不足 |
| 404 | 不存在 |
| 422 | 参数错误 |

## 速率限制

- 认证用户：5000 次/小时
- 未认证：60 次/小时

查看剩余次数：
```
X-RateLimit-Limit: 5000
X-RateLimit-Remaining: 4999
X-RateLimit-Reset: 1617123456
```

## Python 示例

```python
import requests

token = "ghp_xxx"
headers = {
    "Authorization": f"token {token}",
    "Accept": "application/vnd.github.v3+json"
}

# 创建仓库
response = requests.post(
    "https://api.github.com/user/repos",
    headers=headers,
    json={
        "name": "my-repo",
        "private": False
    }
)
print(response.json())
```

## cURL 示例

```bash
# 创建仓库
curl -X POST "https://api.github.com/user/repos" \
  -H "Authorization: token ghp_xxx" \
  -H "Accept: application/vnd.github.v3+json" \
  -d '{"name":"my-repo","private":false}'

# 添加 Topics
curl -X PUT "https://api.github.com/repos/user/my-repo/topics" \
  -H "Authorization: token ghp_xxx" \
  -H "Accept: application/vnd.github.mercy-preview+json" \
  -d '{"names":["ai","llm"]}'
```

## 更多资源

- [GitHub API 文档](https://docs.github.com/en/rest)
- [Personal Access Token 指南](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/creating-a-personal-access-token)
- [速率限制](https://docs.github.com/en/rest/overview/resources-in-the-rest-api#rate-limiting)
