from web_scraper import WebScraper
from data_manager import DataManager
from config import DELAY_BETWEEN_REQUESTS, MAX_WORKERS
from datetime import datetime
import time
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('data/research.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class ResearchEngine:
    """研究引擎，负责批量处理院校专业复试信息搜集"""
    
    def __init__(self):
        self.scraper = WebScraper()
        self.data_manager = DataManager()
        self.results = []
        self.completed_items = []
        self.failed_items = []
    
    def analyze_single_school(self, school_name, college_name, province, major_code_name, official_url=None):
        """
        分析单个院校专业的调剂复试情况
        
        参数:
            school_name: 学校名称
            college_name: 招生学院
            province: 所在省份
            major_code_name: 专业代码及名称
            official_url: 院校官网URL
        
        返回: 分析结果字典
        """
        logger.info(f"开始分析: {school_name} - {college_name} - {major_code_name}")
        
        # 提取专业名称（去掉代码部分）用于内容匹配
        major_name = major_code_name.split(' ', 1)[1] if ' ' in major_code_name else major_code_name
        
        result = {
            '学校名称': school_name,
            '招生学院': college_name,
            '所在省份': province,
            '专业代码及名称': major_code_name,
            '复试形式（线上/线下）': '未知',
            '官方复试通知/实施细则溯源链接': '',
            '置信度': '',
            '关键内容摘要': '',
            '日期信息': '',
            '备注': '',
            '分析时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        try:
            # 1. 如果提供了官网URL，直接访问
            if official_url and official_url.strip():
                content = self.scraper.fetch_page(official_url)
                if content:
                    relevant_content = self.scraper.extract_relevant_content(content, major_name)
                    mode, confidence = self.scraper.analyze_interview_mode(relevant_content)
                    dates = self.scraper.extract_date_info(relevant_content)
                    contacts = self.scraper.extract_contact_info(relevant_content)
                    
                    result.update({
                        '复试形式（线上/线下）': self._translate_mode(mode),
                        '官方复试通知/实施细则溯源链接': official_url,
                        '置信度': f"{confidence:.2%}",
                        '关键内容摘要': relevant_content[:500] if relevant_content else '',
                        '日期信息': ', '.join(dates) if dates else ''
                    })
                    
                    logger.info(f"完成分析: {school_name} - {major_code_name}, 结果: {mode}")
                    return result
            
            # 2. 搜索相关页面
            search_results = self.scraper.search_university_pages(school_name, major_name)
            
            if not search_results:
                result['备注'] = '未找到相关页面'
                logger.warning(f"未找到相关页面: {school_name} - {major_name}")
                return result
            
            # 3. 分析搜索结果
            best_result = None
            best_confidence = 0
            
            for search_item in search_results[:3]:  # 分析前3个结果
                try:
                    content = self.scraper.fetch_page(search_item['url'])
                    if content:
                        relevant_content = self.scraper.extract_relevant_content(content, major_name)
                        mode, confidence = self.scraper.analyze_interview_mode(relevant_content)
                        
                        if confidence > best_confidence:
                            best_confidence = confidence
                            dates = self.scraper.extract_date_info(relevant_content)
                            contacts = self.scraper.extract_contact_info(relevant_content)
                            
                            best_result = {
                                '复试形式': self._translate_mode(mode),
                                '置信度': confidence,
                                '信息来源': search_item['source'],
                                '相关链接': search_item['url'],
                                '关键内容摘要': relevant_content[:500] if relevant_content else '',
                                '日期信息': dates if dates else [],
                                '联系方式': contacts if contacts else {}
                            }
                        
                        time.sleep(DELAY_BETWEEN_REQUESTS)  # 请求间隔
                        
                except Exception as e:
                    logger.debug(f"分析页面失败 {search_item['url']}: {str(e)}")
                    continue
            
            # 4. 更新结果
            if best_result:
                result.update({
                    '复试形式（线上/线下）': best_result['复试形式'],
                    '官方复试通知/实施细则溯源链接': best_result['相关链接'],
                    '置信度': f"{best_result['置信度']:.2%}",
                    '关键内容摘要': best_result['关键内容摘要'],
                    '日期信息': ', '.join(best_result['日期信息']) if best_result['日期信息'] else ''
                })
                logger.info(f"完成分析: {school_name} - {major_code_name}, 结果: {best_result['复试形式']}")
            else:
                result['备注'] = '无法确定复试形式'
                logger.warning(f"无法确定复试形式: {school_name} - {major_code_name}")
            
            return result
            
        except Exception as e:
            result['备注'] = f'分析出错: {str(e)}'
            logger.error(f"分析失败 {school_name} - {major_code_name}: {str(e)}")
            return result
    
    def _translate_mode(self, mode):
        """翻译复试形式为中文"""
        mode_map = {
            'online': '线上复试',
            'offline': '线下复试',
            'mixed_online': '混合（偏线上）',
            'mixed_offline': '混合（偏线下）',
            'mixed': '混合形式',
            'unknown': '未知'
        }
        return mode_map.get(mode, '未知')
    
    def _format_contacts(self, contacts):
        """格式化联系方式"""
        parts = []
        if contacts.get('phones'):
            parts.append(f"电话: {', '.join(contacts['phones'])}")
        if contacts.get('emails'):
            parts.append(f"邮箱: {', '.join(contacts['emails'])}")
        return '; '.join(parts)
    
    def batch_research(self, input_file=None, output_file=None, resume=False):
        """
        批量研究多个院校专业
        
        input_file: 输入Excel文件路径
        output_file: 输出Excel文件路径
        resume: 是否从上次断点继续
        """
        # 读取输入数据
        df = self.data_manager.read_input_data(input_file)
        if df is None:
            logger.error("无法读取输入数据")
            return None
        
        # 加载进度
        if resume:
            progress = self.data_manager.load_progress()
            self.completed_items = progress.get('completed', [])
            self.failed_items = progress.get('failed', [])
            logger.info(f"加载进度: 已完成 {len(self.completed_items)} 条，失败 {len(self.failed_items)} 条")
        
        # 准备任务列表
        tasks = []
        for _, row in df.iterrows():
            task_id = f"{row.get('学校名称', '')}_{row.get('招生学院', '')}_{row.get('专业代码及名称', '')}"
            if task_id not in self.completed_items:
                tasks.append({
                    'id': task_id,
                    'school': row.get('学校名称', ''),
                    'college': row.get('招生学院', ''),
                    'province': row.get('所在省份', ''),
                    'major_code_name': row.get('专业代码及名称', ''),
                    'url': row.get('院校官网', '')
                })
        
        logger.info(f"共 {len(tasks)} 个任务待处理")
        
        if not tasks:
            logger.info("所有任务已完成")
            return self.data_manager.save_results(self.results, output_file)
        
        # 执行任务
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            future_to_task = {
                executor.submit(
                    self.analyze_single_school,
                    task['school'],
                    task['college'],
                    task['province'],
                    task['major_code_name'],
                    task['url']
                ): task
                for task in tasks
            }
            
            with tqdm(total=len(tasks), desc="处理进度") as pbar:
                for future in as_completed(future_to_task):
                    task = future_to_task[future]
                    try:
                        result = future.result()
                        self.results.append(result)
                        self.completed_items.append(task['id'])
                        
                        # 实时保存进度
                        if len(self.results) % 5 == 0:
                            self.data_manager.save_progress(self.completed_items, self.failed_items)
                            self.data_manager.save_results(self.results, output_file)
                            
                    except Exception as e:
                        logger.error(f"任务失败 {task['id']}: {str(e)}")
                        self.failed_items.append(task['id'])
                    
                    pbar.update(1)
        
        # 保存最终结果
        self.data_manager.save_progress(self.completed_items, self.failed_items)
        output_path = self.data_manager.save_results(self.results, output_file)
        
        logger.info(f"批量研究完成，结果保存至: {output_path}")
        logger.info(f"成功: {len(self.completed_items)} 条，失败: {len(self.failed_items)} 条")
        
        return output_path
    
    def single_research(self, school_name, college_name, province, major_code_name, official_url=None):
        """
        单个院校专业研究（命令行模式）
        """
        print(f"\n正在分析: {school_name} - {college_name} - {major_code_name}")
        print("-" * 50)

        result = self.analyze_single_school(school_name, college_name, province, major_code_name, official_url)

        # 显示结果
        print(f"\n分析结果:")
        print(f"  复试形式（线上/线下）: {result['复试形式（线上/线下）']}")
        print(f"  置信度: {result['置信度']}")
        print(f"  官方复试通知/实施细则溯源链接: {result['官方复试通知/实施细则溯源链接']}")
        if result['日期信息']:
            print(f"  日期信息: {result['日期信息']}")
        if result['关键内容摘要']:
            print(f"\n  关键内容摘要:")
            print(f"  {result['关键内容摘要'][:300]}...")

        # 保存结果
        self.results.append(result)
        self.data_manager.save_results(self.results)

        return result


if __name__ == '__main__':
    # 测试代码
    engine = ResearchEngine()

    # 测试单个分析
    result = engine.single_research(
        school_name="清华大学",
        college_name="计算机学院",
        province="北京",
        major_code_name="081200 计算机科学与技术",
        official_url="https://yz.tsinghua.edu.cn"
    )
