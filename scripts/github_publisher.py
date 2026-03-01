#!/usr/bin/env python3
"""
GitHub Publisher - GitHub 仓库发布工具

支持创建仓库、推送代码、更新配置
安全存储 Token，一键发布到 GitHub
"""

import os
import subprocess
import requests
import json
from typing import List, Optional, Dict

class GitHubPublisher:
    """GitHub 发布器"""
    
    def __init__(self, token: str = None):
        """
        初始化 GitHub 发布器
        
        Args:
            token: GitHub Personal Access Token，也可以从 GITHUB_TOKEN 环境变量读取
        """
        self.token = token or os.getenv("GITHUB_TOKEN")
        if not self.token:
            raise ValueError("GitHub Token 不能为空，请提供 token 或设置 GITHUB_TOKEN 环境变量")
        
        self.api_base = "https://api.github.com"
        self.headers = {
            "Authorization": f"token {self.token}",
            "Accept": "application/vnd.github.v3+json"
        }
    
    def create_repo(self, name: str, description: str = "", private: bool = False, 
                    homepage: str = "", topics: List[str] = None) -> Dict:
        """
        创建 GitHub 仓库
        
        Args:
            name: 仓库名称
            description: 仓库描述
            private: 是否私有仓库
            homepage: 主页 URL
            topics: Topics 标签列表
            
        Returns:
            仓库信息字典
        """
        url = f"{self.api_base}/user/repos"
        data = {
            "name": name,
            "description": description,
            "private": private,
            "auto_init": False,
            "homepage": homepage or f"https://github.com/{self.get_username()}/{name}"
        }
        
        response = requests.post(url, headers=self.headers, json=data)
        response.raise_for_status()
        repo_info = response.json()
        
        # 添加 Topics
        if topics:
            self.add_topics(name, topics)
        
        return repo_info
    
    def add_topics(self, repo_name: str, topics: List[str]) -> Dict:
        """
        为仓库添加 Topics
        
        Args:
            repo_name: 仓库名称
            topics: Topics 列表
            
        Returns:
            API 响应
        """
        username = self.get_username()
        url = f"{self.api_base}/repos/{username}/{repo_name}/topics"
        data = {"names": topics}
        
        # 需要自定义 Accept header
        headers = self.headers.copy()
        headers["Accept"] = "application/vnd.github.mercy-preview+json"
        
        response = requests.put(url, headers=headers, json=data)
        response.raise_for_status()
        return response.json()
    
    def push_to_github(self, local_path: str, repo_name: str, branch: str = "main") -> bool:
        """
        将本地代码推送到 GitHub
        
        Args:
            local_path: 本地项目路径
            repo_name: GitHub 仓库名称
            branch: 分支名
            
        Returns:
            是否成功
        """
        username = self.get_username()
        remote_url = f"https://{self.token}@github.com/{username}/{repo_name}.git"
        
        try:
            # 检查是否是 git 仓库
            if not os.path.exists(os.path.join(local_path, ".git")):
                subprocess.run(["git", "init"], cwd=local_path, check=True)
            
            # 添加远程仓库
            subprocess.run(
                ["git", "remote", "add", "origin", remote_url],
                cwd=local_path,
                check=True,
                capture_output=True
            )
        except subprocess.CalledProcessError:
            # 如果 remote 已存在，更新它
            subprocess.run(
                ["git", "remote", "set-url", "origin", remote_url],
                cwd=local_path,
                check=True
            )
        
        # 推送代码
        subprocess.run(
            ["git", "push", "-u", "origin", branch],
            cwd=local_path,
            check=True
        )
        
        return True
    
    def get_username(self) -> str:
        """
        获取 GitHub 用户名
        
        Returns:
            用户名
        """
        url = f"{self.api_base}/user"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()["login"]
    
    def update_repo(self, repo_name: str, **kwargs) -> Dict:
        """
        更新仓库信息
        
        Args:
            repo_name: 仓库名称
            **kwargs: 要更新的字段 (description, homepage, private 等)
            
        Returns:
            更新后的仓库信息
        """
        username = self.get_username()
        url = f"{self.api_base}/repos/{username}/{repo_name}"
        
        response = requests.patch(url, headers=self.headers, json=kwargs)
        response.raise_for_status()
        return response.json()
    
    def delete_repo(self, repo_name: str) -> bool:
        """
        删除仓库
        
        Args:
            repo_name: 仓库名称
            
        Returns:
            是否成功
        """
        username = self.get_username()
        url = f"{self.api_base}/repos/{username}/{repo_name}"
        
        response = requests.delete(url, headers=self.headers)
        response.raise_for_status()
        return True
    
    def list_repos(self, sort: str = "updated", per_page: int = 30) -> List[Dict]:
        """
        列出所有仓库
        
        Args:
            sort: 排序方式 (created, updated, pushed, full_name)
            per_page: 每页数量
            
        Returns:
            仓库列表
        """
        url = f"{self.api_base}/user/repos"
        params = {"sort": sort, "per_page": per_page}
        
        response = requests.get(url, headers=self.headers, params=params)
        response.raise_for_status()
        return response.json()


def main():
    """命令行入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description="GitHub Publisher - 一键发布到 GitHub")
    parser.add_argument("--token", help="GitHub Token")
    parser.add_argument("--repo", help="仓库名称")
    parser.add_argument("--desc", "--description", default="", help="仓库描述")
    parser.add_argument("--private", action="store_true", help="是否私有仓库")
    parser.add_argument("--push", action="store_true", help="推送当前目录代码")
    parser.add_argument("--topics", nargs="+", help="Topics 标签")
    parser.add_argument("--path", help="本地项目路径 (默认当前目录)")
    
    args = parser.parse_args()
    
    # 初始化
    gh = GitHubPublisher(token=args.token)
    print(f"✅ 已连接到 GitHub 用户：{gh.get_username()}")
    
    # 创建仓库
    if args.repo:
        print(f"📦 创建仓库：{args.repo}")
        repo_info = gh.create_repo(
            name=args.repo,
            description=args.desc,
            private=args.private,
            topics=args.topics
        )
        print(f"✅ 仓库创建成功：{repo_info['html_url']}")
    
    # 推送代码
    if args.push:
        local_path = args.path or os.getcwd()
        repo_name = args.repo or os.path.basename(local_path)
        print(f"🚀 推送代码到：{repo_name}")
        gh.push_to_github(local_path, repo_name)
        print("✅ 代码推送成功")
    
    print("\n🎉 完成!")


if __name__ == "__main__":
    main()
