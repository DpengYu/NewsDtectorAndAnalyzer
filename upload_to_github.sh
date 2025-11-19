#!/bin/bash

# GitHub仓库上传脚本
# 使用方法: ./upload_to_github.sh

echo "🚀 开始上传NewsDetector到GitHub..."

# 检查Git是否已初始化
if [ ! -d ".git" ]; then
    echo "❌ Git仓库未初始化，请先运行 git init"
    exit 1
fi

# 检查是否有未提交的更改
if [ -n "$(git status --porcelain)" ]; then
    echo "📝 发现未提交的更改，正在提交..."
    git add .
    git commit -m "Update before GitHub upload"
fi

# 远程仓库地址
REPO_URL="https://github.com/DpengYu/NewsDtectorAndAnalyzer.git"

echo "🔗 配置远程仓库: $REPO_URL"

# 检查是否已配置远程仓库
if ! git remote get-url origin >/dev/null 2>&1; then
    git remote add origin $REPO_URL
    echo "✅ 已添加远程仓库"
else
    git remote set-url origin $REPO_URL
    echo "✅ 已更新远程仓库地址"
fi

echo "📦 准备推送代码..."

# 尝试推送main分支
echo "🔄 推送main分支..."
if git push -u origin main; then
    echo "✅ 主分支推送成功"
else
    echo "❌ 主分支推送失败"

    # 如果main分支失败，尝试切换到master分支
    echo "🔄 尝试使用master分支..."
    git checkout -b master
    if git push -u origin master; then
        echo "✅ master分支推送成功"
    else
        echo "❌ master分支推送失败"
        echo "🔧 请手动推送到GitHub"
        echo "📋 手动推送命令:"
        echo "   git push -u origin main"
        echo "   git push origin v1.0.0"
        exit 1
    fi
fi

# 推送标签
echo "🏷️ 推送版本标签..."
if git push origin v1.0.0; then
    echo "✅ 版本标签推送成功"
else
    echo "⚠️ 版本标签推送失败，请手动推送"
    echo "📋 手动推送标签命令: git push origin v1.0.0"
fi

echo ""
echo "🎉 GitHub上传完成！"
echo "📍 仓库地址: https://github.com/DpengYu/NewsDtectorAndAnalyzer"
echo ""
echo "📋 后续步骤:"
echo "1. 访问GitHub仓库确认上传成功"
echo "2. 检查文件完整性"
echo "3. 设置GitHub Pages（如果需要）"
echo "4. 配置仓库设置和协作者"