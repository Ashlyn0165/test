# -*- coding: utf-8 -*-
"""
配置文件
"""

# 小红书Cookie（从浏览器复制）
COOKIE = 'abRequestId=e5c78f9c-b0d9-57d2-bc15-2324de34f3af; webBuild=5.11.0; xsecappid=xhs-pc-web; a1=19c28790f40ecxfwvr5pwkby77sq81p5y08f90a8450000223055; webId=7529e7569c4d2ad12643f029ca63d339; gid=yjSJYWjyfjvKyjSJYWj8i88048dSCiEhF2UEYY4TDvWWMi28AYyU2j888JJq8228KWK8ySj4; websectiga=7750c37de43b7be9de8ed9ff8ea0e576519e8cd2157322eb972ecb429a7735d4; web_session=0400698e7d274c57ba6d7d7bb63b4bc8218c29; id_token=VjEAAIebL2srj0iQKAK9rlrrCa2sVCTR0TwaoYJ6Bc/FIvgSou4BAxnfnaZ/DJwob2PWsXe07Urv/d3l5VnTu+OaT61CdkKthQPXyHLRu6y/kUPRTTwN1Qu0d/cFFLT9rDvTyxW7; unread={%22ub%22:%226980bae9000000001a02793c%22%2C%22ue%22:%226981d05b000000000e03c4e1%22%2C%22uc%22:21}; sec_poison_id=55f026f6-f85c-42e0-8259-b4c777959983; loadts=1770206216754'

# 搜索关键词列表（可以添加更多）
KEYWORDS = [
    '香水',
    '香薰',
    # 可以添加更多关键词，如：
    # '香水推荐',
    # '香薰蜡烛',
    # '香薰机',
    # '室内香薰',
]

# 最大爬取数量
MAX_NOTES = 1000

# 每页数量
PAGE_SIZE = 20

# 请求延迟范围（秒），避免被封
MIN_DELAY = 2
MAX_DELAY = 5

# 输出文件名格式（使用时间戳）
OUTPUT_CSV_FORMAT = 'xiaohongshu_data_{timestamp}.csv'
OUTPUT_JSON_FORMAT = 'xiaohongshu_data_{timestamp}.json'
