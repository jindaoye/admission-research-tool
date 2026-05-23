# 配置文件

# 用户代理列表，用于模拟不同浏览器访问
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15',
]

# 请求配置
REQUEST_TIMEOUT = 30  # 请求超时时间（秒）
MAX_RETRIES = 3  # 最大重试次数
RETRY_DELAY = 2  # 重试间隔（秒）

# 搜索关键词配置
SEARCH_KEYWORDS = {
    'online': [
        '线上复试', '网络复试', '远程复试', '视频复试', '在线复试',
        '网络远程', '线上考试', '远程面试', '腾讯会议', '钉钉',
        'online interview', 'remote interview', 'video interview'
    ],
    'offline': [
        '线下复试', '现场复试', '到校复试', '现场考试', '笔试',
        '线下面试', '现场面试', '到校参加', '现场考核',
        'offline interview', 'on-site interview', 'in-person'
    ],
    'general': [
        '复试', '面试', '复试通知', '复试安排', '复试公告',
        '复试细则', '复试方案', '复试办法', '复试形式',
        'admission interview', 're-examination', '复试工作'
    ],
    'adjustment': [  # 调剂相关关键词
        '调剂', '调剂复试', '调剂通知', '调剂公告', '调剂系统',
        '调剂信息', '调剂名额', '调剂专业', '调剂要求',
        'adjustment', 'transfer admission', '调剂工作'
    ]
}

# 数据文件路径
DATA_DIR = 'data'
INPUT_FILE = 'data/schools_input.xlsx'
OUTPUT_FILE = 'data/research_results.xlsx'
LOG_FILE = 'data/research.log'

# 并发配置
MAX_WORKERS = 3  # 最大并发数
DELAY_BETWEEN_REQUESTS = 1  # 请求间隔（秒）
