#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
打包脚本 - 将Python程序打包成可执行文件
使用PyInstaller打包
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path


def check_pyinstaller():
    """检查是否安装了PyInstaller"""
    try:
        import PyInstaller
        return True
    except ImportError:
        return False


def install_pyinstaller():
    """安装PyInstaller"""
    print("正在安装PyInstaller...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
    print("✓ PyInstaller安装完成")


def clean_build_dirs():
    """清理构建目录"""
    dirs_to_clean = ['build', 'dist', '__pycache__', '*.spec']
    for pattern in dirs_to_clean:
        for path in Path('.').glob(pattern):
            if path.is_dir():
                shutil.rmtree(path)
                print(f"✓ 清理目录: {path}")
            elif path.is_file():
                path.unlink()
                print(f"✓ 清理文件: {path}")


def build_executable():
    """打包可执行文件"""
    print("\n" + "=" * 60)
    print("开始打包 - 院校专业复试情况搜集工具")
    print("=" * 60 + "\n")
    
    # 确保数据目录存在
    if not os.path.exists('data'):
        os.makedirs('data')
    
    # PyInstaller命令
    cmd = [
        'pyinstaller',
        '--name=调剂复试信息搜集工具',
        '--onefile',  # 打包成单个文件
        '--console',  # 显示控制台
        '--clean',    # 清理临时文件
        '--noconfirm', # 不确认覆盖
        
        # 添加数据文件
        '--add-data', 'data;data',
        
        # 添加图标（如果有的话）
        # '--icon=icon.ico',
        
        # 隐藏导入
        '--hidden-import=pandas',
        '--hidden-import=openpyxl',
        '--hidden-import=requests',
        '--hidden-import=bs4',
        '--hidden-import=lxml',
        '--hidden-import=tqdm',
        '--hidden-import=PIL',
        
        # 主程序入口
        'main.py'
    ]
    
    print("执行命令:")
    print(" ".join(cmd))
    print()
    
    try:
        subprocess.check_call(cmd)
        print("\n" + "=" * 60)
        print("✓ 打包成功!")
        print("=" * 60)
        print(f"\n可执行文件位置: {os.path.abspath('dist/调剂复试信息搜集工具.exe')}")
        print("\n使用说明:")
        print("  1. 将exe文件复制到任意位置")
        print("  2. 双击运行，会自动创建data目录")
        print("  3. 在data目录中编辑schools_input.xlsx")
        print("  4. 按提示操作即可")
        
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"\n✗ 打包失败: {str(e)}")
        return False


def build_with_window():
    """打包成窗口模式（无控制台）"""
    print("\n" + "=" * 60)
    print("开始打包 - 窗口模式")
    print("=" * 60 + "\n")
    
    # 确保数据目录存在
    if not os.path.exists('data'):
        os.makedirs('data')
    
    cmd = [
        'pyinstaller',
        '--name=调剂复试信息搜集工具_GUI',
        '--onefile',
        '--windowed',  # 无控制台窗口
        '--clean',
        '--noconfirm',
        '--add-data', 'data;data',
        '--hidden-import=pandas',
        '--hidden-import=openpyxl',
        '--hidden-import=requests',
        '--hidden-import=bs4',
        '--hidden-import=lxml',
        '--hidden-import=tqdm',
        '--hidden-import=PIL',
        'main.py'
    ]
    
    try:
        subprocess.check_call(cmd)
        print("\n✓ 窗口模式打包成功!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n✗ 打包失败: {str(e)}")
        return False


def create_distribution_package():
    """创建分发包"""
    print("\n" + "=" * 60)
    print("创建分发包")
    print("=" * 60 + "\n")
    
    # 创建发布目录
    dist_package_dir = '发布包'
    if os.path.exists(dist_package_dir):
        shutil.rmtree(dist_package_dir)
    os.makedirs(dist_package_dir)
    
    # 复制可执行文件
    exe_name = '调剂复试信息搜集工具.exe'
    if os.path.exists(f'dist/{exe_name}'):
        shutil.copy(f'dist/{exe_name}', dist_package_dir)
        print(f"✓ 复制: {exe_name}")
    
    # 创建data目录
    data_dir = os.path.join(dist_package_dir, 'data')
    os.makedirs(data_dir, exist_ok=True)
    
    # 复制说明文档
    if os.path.exists('README.md'):
        shutil.copy('README.md', dist_package_dir)
        print("✓ 复制: README.md")
    
    # 创建使用说明
    usage_file = os.path.join(dist_package_dir, '使用说明.txt')
    with open(usage_file, 'w', encoding='utf-8') as f:
        f.write("""调剂复试信息搜集工具 - 使用说明
=====================================

【快速开始】
1. 双击运行"调剂复试信息搜集工具.exe"
2. 程序会自动创建data目录和模板文件
3. 编辑 data/schools_input.xlsx 填写院校信息
4. 按提示完成操作

【命令行参数】
  --template    创建输入模板
  --single      单个查询模式
  --batch       批量处理模式
  --resume      断点续传

【示例】
  调剂复试信息搜集工具.exe --template
  调剂复试信息搜集工具.exe --batch

【注意事项】
1. 首次运行会自动创建data目录
2. 输入文件必须放在data目录下
3. 结果文件会保存在data目录下
4. 需要联网使用

【技术支持】
如有问题，请查看README.md文件
""")
    print("✓ 创建: 使用说明.txt")
    
    print(f"\n✓ 分发包已创建: {os.path.abspath(dist_package_dir)}")


def main():
    """主函数"""
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║              打包工具 - 院校专业复试情况搜集工具            ║
    ╚═══════════════════════════════════════════════════════════╝
    """)
    
    # 检查PyInstaller
    if not check_pyinstaller():
        print("PyInstaller未安装")
        install = input("是否安装PyInstaller? (y/n): ").strip().lower()
        if install == 'y':
            install_pyinstaller()
        else:
            print("取消打包")
            return
    
    # 清理旧的构建
    print("\n清理旧的构建文件...")
    clean_build_dirs()
    
    # 打包
    if build_executable():
        # 询问是否创建分发包
        create_pkg = input("\n是否创建分发包? (y/n): ").strip().lower()
        if create_pkg == 'y':
            create_distribution_package()
        
        print("\n" + "=" * 60)
        print("打包流程完成!")
        print("=" * 60)
    else:
        print("\n✗ 打包失败，请检查错误信息")


if __name__ == '__main__':
    main()
