# -*- coding: utf-8 -*-
"""
百度搜索爬虫
通过百度搜索API获取各平台的相关内容
"""

import requests
import time
import re
from bs4 import BeautifulSoup
from datetime import datetime

class BaiduScraper:
    """百度搜索爬虫"""
    
    def __init__(self):
        """初始化爬虫"""
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8'
        }
    
    def search(self, keyword: str, max_results: int = 50) -> list:
        """
        通过百度搜索获取内容
        :param keyword: 搜索关键词
        :param max_results: 最大结果数
        :return: 搜索结果列表
        """
        url = 'https://www.baidu.com/s'
        
        data = []
        page = 0
        
        while len(data) < max_results and page < 10:  # 最多搜索10页
            print(f"  正在获取第 {page + 1} 页...")
            
            params = {
                'wd': keyword,
                'pn': page * 10,
                'rn': 10
            }
            
            try:
                response = requests.get(url, headers=self.headers, params=params, timeout=10)
                
                if response.status_code == 200:
                    # 解析HTML
                    soup = BeautifulSoup(response.text, 'lxml')
                    
                    # 提取搜索结果
                    results = soup.select('.c-container')
                    
                    for result in results:
                        try:
                            item = self.extract_result(result, keyword)
                            if item and item['标题']:
                                data.append(item)
                                if len(data) >= max_results:
                                    break
                        except Exception as e:
                            continue
                    
                    print(f"  本页获取到 {len(data)} 条数据")
                    
                    # 检查是否还有更多结果
                    if len(results) < 10:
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
    
    def extract_result(self, result, keyword: str) -> dict:
        """提取搜索结果"""
        try:
            # 标题
            title_elem = result.select_one('h3 a')
            title = title_elem.get_text(strip=True) if title_elem else ''
            
            if not title:
                return None
            
            # 摘要/正文
            summary_elem = result.select_one('.c-abstract')
            summary = summary_elem.get_text(strip=True) if summary_elem else ''
            
            if not summary:
                summary = title  # 如果没有摘要，用标题代替
            
            # 链接
            link_elem = result.select_one('h3 a')
            link = link_elem.get('href', '') if link_elem else ''
            
            # 作者/来源
            source_elem = result.select_one('.c-color-gray')
            source = source_elem.get_text(strip=True) if source_elem else '未知'
            
            # 获取平台信息
            platform = self.detect_platform(link, source)
            
            data = {
                '平台': platform,
                '标题': title,
                '正文': summary[:200],  # 限制长度
                '作者': source,
                '点赞数': 0,  # 百度搜索不提供点赞数
                '评论数': 0,
                '转发数': 0,
                '发布时间': '',  # 搜索结果不提供时间
                '链接': link,
                '数据来源时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            return data
            
        except Exception as e:
            return None
    
    def detect_platform(self, url: str, source: str) -> str:
        """识别平台"""
        if not url:
            return '百度搜索'
        
        if 'weibo.com' in url or 'm.weibo.cn' in url:
            return '微博'
        elif 'zhihu.com' in url or 'zhuanlan.zhihu.com' in url:
            return '知乎'
        elif 'xiaohongshu.com' in url:
            return '小红书'
        elif 'bilibili.com' in url:
            return '哔哩哔哩'
        elif 'toutiao.com' in url:
            return '今日头条'
        elif '163.com' in url:
            return '网易'
        elif 'sina.com.cn' in url:
            return '新浪'
        else:
            return source[:20] if source else '其他'
