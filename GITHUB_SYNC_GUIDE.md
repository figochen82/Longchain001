# 将项目同步到GitHub指南

## 准备工作

1. **在GitHub上创建新仓库**：
   - 访问 [GitHub](https://github.com/) 并登录您的账户
   - 点击右上角的 "+" 按钮，选择 "New repository"
   - 为仓库命名为 `Longchain001`（建议与本地仓库名保持一致）
   - 选择仓库的可见性（Public 或 Private）
   - 不要勾选 "Initialize this repository with a README"（因为我们已经有本地README文件）
   - 点击 "Create repository"

2. **复制仓库的远程URL**：
   - 在新创建的仓库页面，点击 "Code" 按钮
   - 复制显示的HTTPS URL（例如：https://github.com/your-username/Longchain001.git）

## 配置远程仓库并推送代码

在项目根目录打开终端，执行以下命令：

### 1. 关联本地仓库与远程GitHub仓库
```bash
git remote add origin https://github.com/your-username/Longchain001.git
```

将 `your-username` 替换为您的GitHub用户名。

### 2. 验证远程仓库配置
```bash
git remote -v
```

您应该会看到类似以下输出：
```
origin  https://github.com/your-username/Longchain001.git (fetch)
origin  https://github.com/your-username/Longchain001.git (push)
```

### 3. 推送本地代码到GitHub
```bash
git push -u origin master
```

这个命令会：
- 将本地 `master` 分支推送到远程 `origin` 仓库
- 使用 `-u` 参数建立本地分支与远程分支的关联

### 4. 输入GitHub凭证（仅首次推送）
如果系统提示您输入GitHub用户名和密码，请输入您的GitHub账户信息。

**注意**：如果您使用的是GitHub的两步验证，或者系统拒绝了密码认证，您需要：
- 生成一个 [GitHub Personal Access Token](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/creating-a-personal-access-token)
- 使用这个Token作为密码进行认证

## 验证同步结果

访问您在GitHub上创建的仓库页面，您应该能看到本地仓库中的所有文件都已经成功同步到GitHub上。

## 后续操作

- **推送新提交**：在本地进行修改并提交后，只需执行 `git push` 即可将更改推送到GitHub
- **拉取更新**：如果有其他人修改了GitHub上的代码，执行 `git pull` 即可将远程更改拉取到本地

## 常见问题

### 1. 推送失败 - 仓库已存在README等文件
如果在创建GitHub仓库时勾选了"Initialize this repository with a README"或其他选项，推送可能会失败。这时需要先将远程仓库的内容合并到本地：

```bash
git pull --rebase origin master
git push -u origin master
```

### 2. 权限错误
确保您的GitHub账户有权限推送到该仓库，或者检查Personal Access Token是否具有正确的权限。

### 3. 网络错误
如果遇到网络连接问题，请检查您的网络设置或尝试使用SSH协议替代HTTPS：

```bash
git remote remove origin
git remote add origin git@github.com:your-username/Longchain001.git
git push -u origin master
```

使用SSH需要先配置SSH密钥，详情请参考 [GitHub SSH配置指南](https://docs.github.com/en/authentication/connecting-to-github-with-ssh)。
