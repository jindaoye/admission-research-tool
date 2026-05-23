import pandas as pd
import json
import os
from datetime import datetime
from config import DATA_DIR, INPUT_FILE, OUTPUT_FILE
import logging

logger = logging.getLogger(__name__)


class DataManager:
    """数据管理器，负责Excel文件的读写操作"""
    
    def __init__(self):
        self.ensure_data_dir()
    
    def ensure_data_dir(self):
        """确保数据目录存在"""
        if not os.path.exists(DATA_DIR):
            os.makedirs(DATA_DIR)
            logger.info(f"创建数据目录: {DATA_DIR}")
    
    def create_input_template(self):
        """
        创建输入文件模板
        用户需要填写调剂复试相关信息
        """
        template_data = {
            '学校名称': ['XX大学', 'XX理工大学', 'XX师范大学'],
            '招生学院': ['计算机学院', '软件学院', '信息工程学院'],
            '所在省份': ['北京', '上海', '广东'],
            '专业代码及名称': ['081200 计算机科学与技术', '083500 软件工程', '085400 电子信息'],
            '院校官网': ['https://yz.xxx.edu.cn', '', ''],
            '备注': ['', '', '']
        }
        
        df = pd.DataFrame(template_data)
        df.to_excel(INPUT_FILE, index=False, engine='openpyxl')
        logger.info(f"创建输入模板: {INPUT_FILE}")
        return INPUT_FILE
    
    def read_input_data(self, input_file=None):
        """
        读取输入的院校专业数据
        """
        file_path = input_file or INPUT_FILE
        
        if not os.path.exists(file_path):
            logger.warning(f"输入文件不存在: {file_path}")
            return None
        
        try:
            df = pd.read_excel(file_path, engine='openpyxl')
            logger.info(f"成功读取输入文件: {file_path}, 共 {len(df)} 条记录")
            return df
        except Exception as e:
            logger.error(f"读取输入文件失败: {str(e)}")
            return None
    
    def save_results(self, results, output_file=None):
        """
        保存研究结果到Excel
        
        results: 列表，包含字典形式的分析结果
        """
        file_path = output_file or OUTPUT_FILE
        
        if not results:
            logger.warning("没有结果需要保存")
            return None
        
        try:
            df = pd.DataFrame(results)
            
            # 调整列顺序 - 适配调剂复试字段
            column_order = [
                '学校名称', '招生学院', '所在省份', '专业代码及名称',
                '复试形式（线上/线下）', '官方复试通知/实施细则溯源链接',
                '置信度', '关键内容摘要', '日期信息', '备注', '分析时间'
            ]
            
            # 只保留存在的列
            existing_columns = [col for col in column_order if col in df.columns]
            df = df[existing_columns]
            
            df.to_excel(file_path, index=False, engine='openpyxl')
            logger.info(f"结果已保存: {file_path}, 共 {len(df)} 条记录")
            return file_path
        except Exception as e:
            logger.error(f"保存结果失败: {str(e)}")
            return None
    
    def append_results(self, new_results, output_file=None):
        """
        追加结果到现有文件
        """
        file_path = output_file or OUTPUT_FILE
        
        if os.path.exists(file_path):
            try:
                existing_df = pd.read_excel(file_path, engine='openpyxl')
                new_df = pd.DataFrame(new_results)
                combined_df = pd.concat([existing_df, new_df], ignore_index=True)
                combined_df.to_excel(file_path, index=False, engine='openpyxl')
                logger.info(f"结果已追加: {file_path}")
                return file_path
            except Exception as e:
                logger.error(f"追加结果失败: {str(e)}")
                return None
        else:
            return self.save_results(new_results, file_path)
    
    def export_to_json(self, results, json_file=None):
        """
        导出结果为JSON格式
        """
        if json_file is None:
            json_file = os.path.join(DATA_DIR, 'research_results.json')
        
        try:
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            logger.info(f"JSON结果已保存: {json_file}")
            return json_file
        except Exception as e:
            logger.error(f"导出JSON失败: {str(e)}")
            return None
    
    def load_progress(self):
        """
        加载进度文件
        """
        progress_file = os.path.join(DATA_DIR, 'progress.json')
        if os.path.exists(progress_file):
            try:
                with open(progress_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"加载进度失败: {str(e)}")
        return {'completed': [], 'failed': []}
    
    def save_progress(self, completed_items, failed_items):
        """
        保存进度文件
        """
        progress_file = os.path.join(DATA_DIR, 'progress.json')
        progress = {
            'completed': completed_items,
            'failed': failed_items,
            'last_update': datetime.now().isoformat()
        }
        try:
            with open(progress_file, 'w', encoding='utf-8') as f:
                json.dump(progress, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存进度失败: {str(e)}")


if __name__ == '__main__':
    # 测试代码
    dm = DataManager()
    
    # 创建模板
    template_file = dm.create_input_template()
    print(f"模板文件: {template_file}")
    
    # 测试读取
    data = dm.read_input_data()
    if data is not None:
        print(f"读取到 {len(data)} 条记录")
        print(data.head())
