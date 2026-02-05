# -*- coding: utf-8 -*-
"""
知乎爬虫模块
通过知乎搜索接口获取数据
"""

import requests
import time
import re
from datetime import datetime

class ZhihuScraper:
    """知乎爬虫类"""
    
    def __init__(self):
        """初始化爬虫"""
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Referer': 'https://www.zhihu.com/'
        }
    
    def search(self, keyword: str, max_results: int = 50) -> list:
        """
        搜索知乎
        :param keyword: 搜索关键词
        :param max_results: 最大结果数
        :return: 搜索结果列表
        """
        url = 'https://www.zhihu.com/api/v4/search_v3'
        
        data = []
        page = 0
        page_size = 20
        
        while len(data) < max_results:
            print(f"  正在获取第 {page + 1} 页...")
            
            params = {
                't': 'general',
                'q': keyword,
                'correction': 1,
                'offset': page * page_size,
                'limit': page_size,
                'filter_fields': '',
                'lc_idx': 0,
                'show_all_topics': 0,
                'search_hash_id': '',
                'vertical_info': ''
            }
            
            try:
                response = requests.get(url, headers=self.headers, params=params, timeout=10)
                
                if response.status_code == 200:
                    result = response.json()
                    
                    # 提取搜索结果
                    items = result.get('data', [])
                    
                    if not items:
                        break
                    
                    for item in items:
                        try:
                            object_data = item.get('object', {})
                            if object_data:
                                post_data = self.extract_zhihu_data(object_data)
                                if post_data:
                                    data.append(post_data)
                                    if len(data) >= max_results:
                                        break
                        except Exception as e:
                            continue
                    
                    print(f"  本页获取到 {len(data)} 条数据")
                    
                    # 检查是否还有更多数据
                    if len(items) < page_size:
                        break
                    
                elif response.status_code == 403:
                    print(f"  [限制] 请求过于频繁，等待30秒...")
                    time.sleep(30)
                    continue
                else:
                    print(f"  请求失败，状态码: {response.status_code}")
                    break
                
                time.sleep(2)
                page += 1
                
            except Exception as e:
                print(f"  [错误] {str(e)}")
                break
        
        return data
    
    def extract_zhihu_data(self, obj: dict) -> dict:
        """提取知乎数据"""
        try:
            # 根据类型判断是问题还是文章
            obj_type = obj.get('type', '')
            
            data = {
                '平台': '知乎',
                '标题': '',
                '正文': '',
                '作者': '',
                '点赞数': 0,
                '评论数': 0,
                '转发数': 0,
                '发布时间': '',
                '链接': '',
                '数据来源时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            # 提取标题
            if obj_type == 'answer':
                data['标题'] = obj.get('question', {}).get('title', '')[:100]
                content = obj.get('content', '')
                data['正文'] = self.clean_content(content)
                author = obj.get('author', {})
                data['作者'] = author.get('name', '')
                data['点赞数'] = obj.get('voteup_count', 0)
                data['评论数'] = obj.get('comment_count', 0)
                data['发布时间'] = self.format_time(obj.get('created_time', ''))
                data['链接'] = f"https://www.zhihu.com/question/{obj.get('question', {}).get('id', '')}/answer/{obj.get('id', '')}"
                
            elif obj_type == 'question':
                data['标题'] = obj.get('title', '')[:100]
                data['作者'] = '问题作者'
                data['点赞数'] = obj.get('voteup_count', 0)
                data['评论数'] = obj.get('comment_count', 0)
                data['发布时间'] = self.format_time(obj.get('created', ''))
                data['链接'] = f"https://www.zhihu.com/question/{obj.get('id', '')}"
                
            elif obj_type == 'article':
                data['标题'] = obj.get('title', '')[:100]
                content = obj.get('content', '')
                data['正文'] = self.clean_content(content)
                author = obj.get('author', {})
                data['作者'] = author.get('name', '')
                data['点赞数'] = obj.get('voteup_count', 0)
                data['评论数'] = obj.get('comment_count', 0)
                data['发布时间'] = self.format_time(obj.get('created', ''))
                data['链接'] = f"https://zhuanlan.zhihu.com/p/{obj.get('id', '')}"
            
            return data
            
        except Exception as e:
            return None
    
    def clean_content(self, content) -> str:
        """清理内容"""
        if not content or not isinstance(content, dict):
            return ''
        
        try:
            # 尝试从content中提取文本
            text_parts = []
            
            if isinstance(content, list):
                for item in content:
                    if isinstance(item, str):
                        text_parts.append(item)
                    elif isinstance(item, dict):
                        # 提取嵌套内容
                        for key, value in item.items():
                            if isinstance(value, str):
                                text_parts.append(value)
                            elif isinstance(value, list):
                                for v in value:
                                    if isinstance(v, str):
                                        text_parts.append(v)
            elif isinstance(content, dict):
                for key, value in content.items():
                    if isinstance(value, str):
                        text_parts.append(value)
            
            text = ''.join(text_parts)
            # 移除HTML标签和多余空格
            text = re.sub(r'<[^>]+>', '', text)
            text = re.sub(r'\s+', ' ', text)
            return text.strip()[:500]  # 限制长度
            
        except Exception as e:
            return ''
    
    def format_time(self, timestamp) -> str:
        """格式化时间"""
        try:
            if not timestamp:
                return ''
            return str(timestamp)
        except:
            return ''
