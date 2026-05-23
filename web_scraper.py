import requests
from bs4 import BeautifulSoup
import time
import random
import re
from urllib.parse import urljoin, urlparse
from config import USER_AGENTS, REQUEST_TIMEOUT, MAX_RETRIES, RETRY_DELAY, SEARCH_KEYWORDS
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class WebScraper:
    """网页内容抓取器"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
    
    def _get_random_user_agent(self):
        """获取随机User-Agent"""
        return random.choice(USER_AGENTS)
    
    def _make_request(self, url, retries=0):
        """发送HTTP请求，带重试机制"""
        try:
            headers = {'User-Agent': self._get_random_user_agent()}
            response = self.session.get(
                url, 
                headers=headers, 
                timeout=REQUEST_TIMEOUT,
                allow_redirects=True
            )
            response.encoding = response.apparent_encoding or 'utf-8'
            return response
        except requests.exceptions.RequestException as e:
            if retries < MAX_RETRIES:
                logger.warning(f"请求失败，{RETRY_DELAY}秒后重试: {url}")
                time.sleep(RETRY_DELAY)
                return self._make_request(url, retries + 1)
            else:
                logger.error(f"请求失败，已达最大重试次数: {url}")
                raise e
    
    def fetch_page(self, url):
        """抓取单个页面"""
        try:
            logger.info(f"正在抓取: {url}")
            response = self._make_request(url)
            if response.status_code == 200:
                return response.text
            else:
                logger.warning(f"HTTP {response.status_code}: {url}")
                return None
        except Exception as e:
            logger.error(f"抓取失败 {url}: {str(e)}")
            return None
    
    def search_university_pages(self, university_name, major_name):
        """
        搜索院校官网中与复试相关的页面
        返回可能的URL列表
        """
        search_urls = []
        
        # 常见院校官网URL模式
        common_patterns = [
            f"https://www.{university_name}.edu.cn",
            f"https://{university_name}.edu.cn",
            f"https://yz.{university_name}.edu.cn",  # 研究生招生网
            f"https://gs.{university_name}.edu.cn",   # 研究生院
        ]
        
        # 搜索关键词组合
        keywords = SEARCH_KEYWORDS['general']
        
        # 尝试搜索相关页面
        for base_url in common_patterns:
            try:
                # 先访问主页
                response = self._make_request(base_url)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, 'html.parser')
                    
                    # 查找包含复试关键词的链接
                    for link in soup.find_all('a', href=True):
                        href = link.get('href', '')
                        text = link.get_text(strip=True)
                        
                        # 检查链接文本是否包含关键词
                        if any(kw in text for kw in keywords):
                            full_url = urljoin(base_url, href)
                            search_urls.append({
                                'url': full_url,
                                'title': text,
                                'source': base_url
                            })
            except Exception as e:
                logger.debug(f"搜索失败 {base_url}: {str(e)}")
                continue
        
        # 去重
        seen = set()
        unique_urls = []
        for item in search_urls:
            if item['url'] not in seen:
                seen.add(item['url'])
                unique_urls.append(item)
        
        return unique_urls[:10]  # 返回前10个结果
    
    def extract_relevant_content(self, html_content, major_name):
        """
        从HTML中提取与指定专业相关的复试内容
        """
        if not html_content:
            return None
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 移除脚本和样式
        for script in soup(["script", "style"]):
            script.decompose()
        
        # 提取文本
        text = soup.get_text()
        
        # 清理文本
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)
        
        # 查找包含专业名称和复试关键词的段落
        relevant_sections = []
        paragraphs = text.split('\n')
        
        for i, para in enumerate(paragraphs):
            if major_name in para:
                # 获取前后上下文
                start = max(0, i - 3)
                end = min(len(paragraphs), i + 4)
                context = '\n'.join(paragraphs[start:end])
                relevant_sections.append(context)
        
        return '\n\n---\n\n'.join(relevant_sections) if relevant_sections else text[:5000]
    
    def analyze_interview_mode(self, content):
        """
        分析内容是线上还是线下复试
        返回: 'online', 'offline', 'unknown', 'mixed'
        """
        if not content:
            return 'unknown', 0.0
        
        content_lower = content.lower()
        
        # 计算线上关键词匹配数
        online_score = 0
        online_matches = []
        for keyword in SEARCH_KEYWORDS['online']:
            count = len(re.findall(re.escape(keyword), content))
            if count > 0:
                online_score += count
                online_matches.extend([keyword] * count)
        
        # 计算线下关键词匹配数
        offline_score = 0
        offline_matches = []
        for keyword in SEARCH_KEYWORDS['offline']:
            count = len(re.findall(re.escape(keyword), content))
            if count > 0:
                offline_score += count
                offline_matches.extend([keyword] * count)
        
        # 判断逻辑
        total_score = online_score + offline_score
        if total_score == 0:
            return 'unknown', 0.0
        
        online_ratio = online_score / total_score
        
        # 置信度计算
        confidence = min(total_score / 5, 1.0)  # 最多5个匹配词达到100%置信度
        
        if online_score > 0 and offline_score == 0:
            return 'online', confidence
        elif offline_score > 0 and online_score == 0:
            return 'offline', confidence
        elif online_score > offline_score:
            return 'mixed_online', confidence * 0.7
        elif offline_score > online_score:
            return 'mixed_offline', confidence * 0.7
        else:
            return 'mixed', confidence * 0.5
    
    def extract_date_info(self, content):
        """
        从内容中提取日期信息
        """
        if not content:
            return None
        
        # 匹配常见日期格式
        date_patterns = [
            r'20\d{2}年\d{1,2}月\d{1,2}日',
            r'20\d{2}-\d{1,2}-\d{1,2}',
            r'20\d{2}/\d{1,2}/\d{1,2}',
            r'\d{1,2}月\d{1,2}日',
        ]
        
        dates = []
        for pattern in date_patterns:
            matches = re.findall(pattern, content)
            dates.extend(matches)
        
        return dates[:5] if dates else None
    
    def extract_contact_info(self, content):
        """
        从内容中提取联系方式
        """
        if not content:
            return None
        
        # 匹配电话、邮箱等
        phone_pattern = r'\d{3,4}-\d{7,8}|1[3-9]\d{9}'
        email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        
        phones = re.findall(phone_pattern, content)
        emails = re.findall(email_pattern, content)
        
        return {
            'phones': phones[:3],
            'emails': emails[:3]
        }


if __name__ == '__main__':
    # 测试代码
    scraper = WebScraper()
    
    # 测试抓取
    test_url = "https://yz.tsinghua.edu.cn"
    content = scraper.fetch_page(test_url)
    if content:
        print(f"成功抓取，内容长度: {len(content)}")
        mode, confidence = scraper.analyze_interview_mode(content)
        print(f"分析结果: {mode}, 置信度: {confidence}")
