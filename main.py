#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
院校专业复试情况搜集工具
用于自动搜集各院校专业的复试形式（线上/线下）信息
"""

import argparse
import sys
import os

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from research_engine import ResearchEngine
from data_manager import DataManager
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def print_banner():
    """打印程序横幅"""
    banner = """
    ╔═══════════════════════════════════════════════════════════╗
    ║           院校专业复试情况搜集工具 v1.0                    ║
    ║                                                           ║
    ║   自动搜集院校专业复试形式（线上/线下）信息               ║
    ╚═══════════════════════════════════════════════════════════╝
    """
    print(banner)


def create_template():
    """创建输入模板"""
    dm = DataManager()
    template_file = dm.create_input_template()
    print(f"\n✓ 已创建输入模板: {template_file}")
    print("\n请按以下格式填写调剂复试信息:")
    print("  - 学校名称: 学校全称")
    print("  - 招生学院: 学院名称")
    print("  - 所在省份: 学校所在省份")
    print("  - 专业代码及名称: 如 081200 计算机科学与技术")
    print("  - 院校官网: 研究生招生信息网URL（可选）")
    print("  - 备注: 其他信息（可选）")
    print("\n填写完成后，运行: python main.py --batch")


def single_mode():
    """单个查询模式"""
    print("\n【单个查询模式】")
    print("-" * 50)

    school_name = input("请输入学校名称: ").strip()
    college_name = input("请输入招生学院: ").strip()
    province = input("请输入所在省份: ").strip()
    major_code_name = input("请输入专业代码及名称（如 081200 计算机科学与技术）: ").strip()
    official_url = input("请输入院校官网URL（可选，直接回车跳过）: ").strip()

    if not school_name or not major_code_name:
        print("错误: 学校名称和专业代码及名称不能为空")
        return

    engine = ResearchEngine()
    engine.single_research(
        school_name=school_name,
        college_name=college_name,
        province=province,
        major_code_name=major_code_name,
        official_url=official_url if official_url else None
    )


def batch_mode(input_file=None, output_file=None, resume=False):
    """批量处理模式"""
    print("\n【批量处理模式】")
    print("-" * 50)
    
    dm = DataManager()
    
    # 检查输入文件
    if input_file is None:
        input_file = dm.INPUT_FILE
    
    if not os.path.exists(input_file):
        print(f"错误: 输入文件不存在: {input_file}")
        print("请先运行: python main.py --template 创建输入模板")
        return
    
    print(f"输入文件: {input_file}")
    print(f"输出文件: {output_file or dm.OUTPUT_FILE}")
    if resume:
        print("模式: 断点续传")
    print("-" * 50)
    
    # 确认开始
    confirm = input("\n确认开始处理? (y/n): ").strip().lower()
    if confirm != 'y':
        print("已取消")
        return
    
    engine = ResearchEngine()
    result_file = engine.batch_research(
        input_file=input_file,
        output_file=output_file,
        resume=resume
    )
    
    if result_file:
        print(f"\n✓ 处理完成，结果已保存: {result_file}")
    else:
        print("\n✗ 处理失败")


def main():
    """主函数"""
    print_banner()
    
    parser = argparse.ArgumentParser(
        description='院校专业复试情况搜集工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  # 创建输入模板
  python main.py --template
  
  # 单个查询
  python main.py --single
  
  # 批量处理
  python main.py --batch
  
  # 断点续传
  python main.py --batch --resume
  
  # 指定输入输出文件
  python main.py --batch -i my_schools.xlsx -o my_results.xlsx
        """
    )
    
    parser.add_argument(
        '--template', 
        action='store_true',
        help='创建输入文件模板'
    )
    parser.add_argument(
        '--single', 
        action='store_true',
        help='单个查询模式（交互式）'
    )
    parser.add_argument(
        '--batch', 
        action='store_true',
        help='批量处理模式'
    )
    parser.add_argument(
        '-i', '--input',
        help='输入Excel文件路径（批量模式）'
    )
    parser.add_argument(
        '-o', '--output',
        help='输出Excel文件路径'
    )
    parser.add_argument(
        '--resume', 
        action='store_true',
        help='从上次断点继续（批量模式）'
    )
    
    args = parser.parse_args()
    
    # 如果没有参数，显示帮助
    if len(sys.argv) == 1:
        parser.print_help()
        print("\n" + "=" * 60)
        print("快速开始:")
        print("  1. 创建模板: python main.py --template")
        print("  2. 填写数据: 编辑 data/schools_input.xlsx")
        print("  3. 批量处理: python main.py --batch")
        print("=" * 60)
        return
    
    # 执行对应功能
    if args.template:
        create_template()
    elif args.single:
        single_mode()
    elif args.batch:
        batch_mode(args.input, args.output, args.resume)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
