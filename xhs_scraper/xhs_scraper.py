# -*- coding: utf-8 -*-
"""
小红书香水香薰评价爬虫
用于爬取小红书上关于香水、香薰等产品的用户评价
"""

import requests
import time
import random
import csv
import json
from datetime import datetime
from typing import List, Dict

class XiaohongshuScraper:
    """小红书爬虫类"""
    
    def __init__(self, cookies: str):
        """初始化爬虫"""
        self.cookies = self.parse_cookies(cookies)
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Origin': 'https://www.xiaohongshu.com',
            'Referer': 'https://www.xiaohongshu.com/',
            'Cookie': cookies
        }
        self.base_url = 'https://edith.xiaohongshu.com/api/sns/web/v1/search/notes'
        self.base_search_url = 'https://www.xiaohongshu.com/web_api/sns/v1/search/notes'
        self.data = []
        
    def parse_cookies(self, cookie_str: str) -> Dict[str, str]:
        """解析Cookie字符串"""
        cookies = {}
        for item in cookie_str.split(';'):
            item = item.strip()
            if '=' in item:
                key, value = item.split('=', 1)
                cookies[key.strip()] = value.strip()
        return cookies
    
    def search_notes(self, keyword: str, page: int = 1, page_size: int = 20) -> Dict:
        """搜索笔记"""
        # 尝试多个API地址
        urls = [
            'https://edith.xiaohongshu.com/api/sns/web/v1/search/notes',
            'https://www.xiaohongshu.com/web_api/sns/v1/search/notes',
            'https://edith.xiaohongshu.com/api/sns/web/v1/search/notes' + f'?keyword={keyword}&page={page}&page_size={page_size}'
        ]
        
        params = {
            'keyword': keyword,
            'page': page,
            'page_size': page_size,
            'search_id': f"search_{int(time.time())}",
            'sort': 'general'
        }
        
        try:
            for url in urls:
                try:
                    response = requests.get(
                        url,
                        headers=self.headers,
                        cookies=self.cookies,
                        params=params,
                        timeout=30
                    )
                    print(f"[调试] 尝试URL: {url[:50]}... 状态码: {response.status_code}")
                    
                    if response.status_code == 200:
                        return response.json()
                except Exception as e:
                    print(f"[调试] URL失败: {str(e)[:50]}...")
                    continue
            
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 429:
                print(f"[警告] 请求过于频繁，等待60秒...")
                time.sleep(60)
                return self.search_notes(keyword, page, page_size)
            else:
                print(f"[错误] 请求失败，状态码: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"[错误] 请求异常: {str(e)}")
            return None
    
    def extract_data(self, item: Dict) -> Dict:
        """提取需要的字段"""
        try:
            note_card = item.get('note_card', {})
            interact_info = note_card.get('interact_info', {})
            
            data = {
                '笔记ID': note_card.get('id', ''),
                '标题': note_card.get('display_title', ''),
                '用户昵称': note_card.get('user', {}).get('nickname', ''),
                '用户ID': note_card.get('user', {}).get('user_id', ''),
                '点赞数': interact_info.get('liked_count', 0),
                '收藏数': interact_info.get('collected_count', 0),
                '评论数': interact_info.get('comment_count', 0),
                '发布时间': self.format_time(note_card.get('time', '')),
                '笔记类型': note_card.get('type', ''),
                '封面图': note_card.get('cover', {}).get('url_default', ''),
                '笔记链接': f"https://www.xiaohongshu.com/explore/{note_card.get('id', '')}"
            }
            
            images = note_card.get('image_list', [])
            if images:
                data['封面图'] = images[0].get('url_default', '')
            
            return data
            
        except Exception as e:
            print(f"[警告] 数据提取失败: {str(e)}")
            return {}
    
    def format_time(self, timestamp: int) -> str:
        """格式化时间戳"""
        try:
            if not timestamp:
                return ''
            timestamp = timestamp / 1000 if timestamp > 1e12 else timestamp
            dt = datetime.fromtimestamp(timestamp)
            return dt.strftime('%Y-%m-%d %H:%M:%S')
        except:
            return ''
    
    def scrape(self, keywords: List[str], max_notes: int = 1000) -> List[Dict]:
        """主爬取函数"""
        total_scraped = 0
        all_data = []
        
        for keyword in keywords:
            print(f"\n{'='*50}")
            print(f"[搜索] 开始搜索关键词: {keyword}")
            print(f"{'='*50}")
            
            page = 1
            while total_scraped < max_notes:
                print(f"\n[第{page}页]")
                
                result = self.search_notes(keyword, page, page_size=20)
                
                if not result or not result.get('success'):
                    print(f"[错误] 搜索失败，跳过该页")
                    break
                
                items = result.get('data', {}).get('items', [])
                if not items:
                    print(f"[完成] 没有更多数据了")
                    break
                
                print(f"[数据] 本页找到 {len(items)} 条笔记")
                
                for item in items:
                    if total_scraped >= max_notes:
                        print(f"\n[完成] 已达到目标数量 {max_notes} 条，停止爬取")
                        break
                    
                    data = self.extract_data(item)
                    if data:
                        data['搜索关键词'] = keyword
                        all_data.append(data)
                        total_scraped += 1
                        print(f"  [{total_scraped}/{max_notes}] {data['标题'][:30]}...")
                
                # 延迟
                delay = random.uniform(2, 5)
                print(f"[等待] 等待 {delay:.1f} 秒...")
                time.sleep(delay)
                
                page += 1
                
                if not items:
                    break
        
        self.data = all_data
        print(f"\n{'='*50}")
        print(f"[完成] 爬取完成！共获取 {len(all_data)} 条数据")
        print(f"{'='*50}")
        
        return all_data
    
    def save_to_csv(self, filename: str = None):
        """保存数据到CSV文件"""
        if not self.data:
            print("[错误] 没有数据可保存")
            return
        
        if not filename:
            filename = f'xiaohongshu_data_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        
        fieldnames = [
            '搜索关键词', '笔记ID', '标题', '用户昵称', '用户ID',
            '点赞数', '收藏数', '评论数', '发布时间',
            '笔记类型', '封面图', '笔记链接'
        ]
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(self.data)
            
            print(f"[完成] 数据已保存到: {filename}")
            
        except Exception as e:
            print(f"[错误] 保存失败: {str(e)}")
    
    def save_to_json(self, filename: str = None):
        """保存数据到JSON文件"""
        if not self.data:
            print("[错误] 没有数据可保存")
            return
        
        if not filename:
            filename = f'xiaohongshu_data_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
            
            print(f"[完成] 数据已保存到: {filename}")
            
        except Exception as e:
            print(f"[错误] 保存失败: {str(e)}")


def main():
    """主函数"""
    
    COOKIE = 'abRequestId=e5c78f9c-b0d9-57d2-bc15-2324de34f3af; webBuild=5.11.0; xsecappid=xhs-pc-web; a1=19c28790f40ecxfwvr5pwkby77sq81p5y08f90a8450000223055; webId=7529e7569c4d2ad12643f029ca63d339; gid=yjSJYWjyfjvKyjSJYWj8i88048dSCiEhF2UEYY4TDvWWMi28AYyU2j888JJq8228KWK8ySj4; web_session=0400698e7d274c57ba6d7d7bb63b4bc8218c29; id_token=VjEAAIebL2srj0iQKAK9rlrrCa2sVCTR0TwaoYJ6Bc/FIvgSou4BAxnfnaZ/DJwob2PWsXe07Urv/d3l5VnTu+OaT61CdkKthQPXyHLRu6y/kUPRTTwN1Qu0d/cFFLT9rDvTyxW7; unread=%7B%22ub%22:%22697cd07f000000002103d324%22%2C%22ue%22:%226965c1a7000000000e00d5f8%22%2C%22uc%22:24%7D; websectiga=3633fe24d49c7dd0eb923edc8205740f10fdb18b25d424d2a2322c6196d2a4ad; sec_poison_id=e1861bba-f0f3-4aa2-9f33-0811899f0fb7; acw_tc=0a0bb37217702652946737629ed8782a1a64fa6597d7754384628baee45d0b'
    
    KEYWORDS = ['香水', '香薰']
    MAX_NOTES = 1000
    
    print("=" * 60)
    print("小红书香水香薰评价爬虫")
    print("=" * 60)
    
    scraper = XiaohongshuScraper(COOKIE)
    data = scraper.scrape(KEYWORDS, max_notes=MAX_NOTES)
    
    if data:
        scraper.save_to_csv()
        scraper.save_to_json()
        
        print("\n" + "=" * 60)
        print("数据统计")
        print("=" * 60)
        print(f"总记录数: {len(data)}")
        
        keyword_stats = {}
        for item in data:
            keyword = item['搜索关键词']
            keyword_stats[keyword] = keyword_stats.get(keyword, 0) + 1
        
        print("\n各关键词数据量:")
        for keyword, count in keyword_stats.items():
            print(f"  {keyword}: {count} 条")
        
        total_likes = sum(item['点赞数'] for item in data)
        total_collects = sum(item['收藏数'] for item in data)
        total_comments = sum(item['评论数'] for item in data)
        
        print(f"\n平均数据:")
        print(f"  平均点赞数: {total_likes // len(data):.1f}")
        print(f"  平均收藏数: {total_collects // len(data):.1f}")
        print(f"  平均评论数: {total_comments // len(data):.1f}")
        print("=" * 60)
    
    else:
        print("[错误] 未获取到任何数据，请检查Cookie是否有效")


if __name__ == '__main__':
    main()
