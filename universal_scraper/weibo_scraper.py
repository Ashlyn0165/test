# -*- coding: utf-8 -*-
"""
微博爬虫模块
通过微博移动端API搜索数据
"""

import requests
import time
from datetime import datetime

class WeiboScraper:
    """微博爬虫类"""
    
    def __init__(self):
        """初始化爬虫"""
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Mobile/15E148 Safari/604.1',
            'Referer': 'https://m.weibo.cn/'
        }
    
    def search(self, keyword: str, max_results: int = 50) -> list:
        """
        搜索微博
        :param keyword: 搜索关键词
        :param max_results: 最大结果数
        :return: 搜索结果列表
        """
        url = 'https://m.weibo.cn/api/container/getIndex'
        
        data = []
        page = 1
        
        while len(data) < max_results:
            print(f"  正在获取第 {page} 页...")
            
            params = {
                'containerid': '100103type=1&q=' + keyword,
                'page_type': 'searchall',
                'page': page
            }
            
            try:
                response = requests.get(url, headers=self.headers, params=params, timeout=10)
                
                if response.status_code == 200:
                    result = response.json()
                    
                    # 提取数据
                    cards = result.get('data', {}).get('cards', [])
                    for card in cards:
                        try:
                            item_group = card.get('card_group', [])
                            for item in item_group:
                                # 尝试提取微博数据
                                mblog = item.get('mblog', {})
                                if mblog:
                                    post_data = self.extract_weibo_data(mblog)
                                    if post_data:
                                        data.append(post_data)
                                        if len(data) >= max_results:
                                            break
                        except Exception as e:
                            continue
                    
                    print(f"  本页获取到 {len(data)} 条数据")
                    
                    # 检查是否还有更多数据
                    if not cards or len(cards) == 0:
                        break
                    
                else:
                    print(f"  请求失败，状态码: {response.status_code}")
                    break
                
                time.sleep(1)
                page += 1
                
            except Exception as e:
                print(f"  [错误] {str(e)}")
                break
        
        return data
    
    def extract_weibo_data(self, mblog: dict) -> dict:
        """提取微博数据"""
        try:
            user = mblog.get('user', {})
            
            data = {
                '平台': '微博',
                '标题': mblog.get('text_raw', '')[:100] if mblog.get('text_raw') else '',
                '正文': self.clean_text(mblog.get('text', '')),
                '作者': user.get('screen_name', ''),
                '点赞数': mblog.get('attitudes_count', 0),
                '评论数': mblog.get('comments_count', 0),
                '转发数': mblog.get('reposts_count', 0),
                '发布时间': self.format_time(mblog.get('created_at', '')),
                '链接': f"https://m.weibo.cn/detail/{mblog.get('mid', '')}",
                '数据来源时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            return data
            
        except Exception as e:
            return None
    
    def clean_text(self, text: str) -> str:
        """清理文本"""
        if not text:
            return ''
        
        # 移除HTML标签
        import re
        text = re.sub(r'<[^>]+>', '', text)
        # 移除表情符号
        text = re.sub(r'[\U00010000-\U0010ffff]', '', text)
        return text.strip()
    
    def format_time(self, timestamp: str) -> str:
        """格式化时间"""
        try:
            if not timestamp:
                return ''
            return timestamp
        except:
            return ''
