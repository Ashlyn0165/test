# -*- coding: utf-8 -*-
"""
通用爬虫主程序
支持微博、知乎等平台的数据爬取
用户输入关键词即可获取相关内容
"""

import requests
import json
import csv
import time
from datetime import datetime
from baidu_scraper import BaiduScraper
from weibo_scraper import WeiboScraper
from zhihu_scraper import ZhihuScraper

class UniversalScraper:
    """通用爬虫类"""
    
    def __init__(self):
        """初始化爬虫"""
        self.baidu_scraper = BaiduScraper()
        self.weibo_scraper = WeiboScraper()
        self.zhihu_scraper = ZhihuScraper()
        self.all_data = []
    
    def search_all_platforms(self, keyword: str, max_results: int = 100):
        """
        在所有平台搜索关键词
        :param keyword: 搜索关键词
        :param max_results: 每个平台最大结果数
        :return: 所有平台的数据
        """
        print(f"\n{'='*60}")
        print(f"开始搜索关键词: {keyword}")
        print(f"{'='*60}\n")
        
        # 通过百度搜索（推荐）
        print("[推荐] 使用百度搜索（更稳定）...")
        baidu_data = self.baidu_scraper.search(keyword, max_results)
        self.all_data.extend(baidu_data)
        print(f"[百度] 获取到 {len(baidu_data)} 条数据\n")
        
        # 也可以选择在微博搜索
        print("\n[可选] 是否在微博搜索？(y/n，默认n)")
        search_weibo = input("> ").strip().lower()
        if search_weibo == 'y':
            print("[微博] 正在搜索微博...")
            weibo_data = self.weibo_scraper.search(keyword, max_results // 2)
            self.all_data.extend(weibo_data)
            print(f"[微博] 获取到 {len(weibo_data)} 条数据\n")
        
        # 也可以选择在知乎搜索
        print("\n[可选] 是否在知乎搜索？(y/n，默认n)")
        search_zhihu = input("> ").strip().lower()
        if search_zhihu == 'y':
            print("[知乎] 正在搜索知乎...")
            zhihu_data = self.zhihu_scraper.search(keyword, max_results // 2)
            self.all_data.extend(zhihu_data)
            print(f"[知乎] 获取到 {len(zhihu_data)} 条数据\n")
        
        print(f"\n{'='*60}")
        print(f"搜索完成！共获取 {len(self.all_data)} 条数据")
        print(f"{'='*60}\n")
        
        return self.all_data
    
    def save_to_csv(self, filename: str = None):
        """保存数据到CSV"""
        if not self.all_data:
            print("[错误] 没有数据可保存")
            return
        
        if not filename:
            filename = f'search_results_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        
        # 定义CSV字段
        fieldnames = [
            '平台', '标题', '正文', '作者', '点赞数', '评论数', 
            '转发数', '发布时间', '链接', '数据来源时间'
        ]
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(self.all_data)
            
            print(f"[成功] 数据已保存到: {filename}")
            
        except Exception as e:
            print(f"[错误] 保存失败: {str(e)}")
    
    def save_to_json(self, filename: str = None):
        """保存数据到JSON"""
        if not self.all_data:
            print("[错误] 没有数据可保存")
            return
        
        if not filename:
            filename = f'search_results_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.all_data, f, ensure_ascii=False, indent=2)
            
            print(f"[成功] 数据已保存到: {filename}")
            
        except Exception as e:
            print(f"[错误] 保存失败: {str(e)}")
    
    def show_statistics(self):
        """显示数据统计"""
        if not self.all_data:
            return
        
        print(f"\n{'='*60}")
        print("数据统计")
        print(f"{'='*60}")
        print(f"总记录数: {len(self.all_data)}")
        
        # 按平台统计
        platform_stats = {}
        for item in self.all_data:
            platform = item['平台']
            platform_stats[platform] = platform_stats.get(platform, 0) + 1
        
        print("\n各平台数据量:")
        for platform, count in platform_stats.items():
            print(f"  {platform}: {count} 条")
        
        # 计算平均数据
        total_likes = sum(item['点赞数'] for item in self.all_data)
        total_comments = sum(item['评论数'] for item in self.all_data)
        
        print(f"\n平均数据:")
        print(f"  平均点赞数: {total_likes // len(self.all_data):.1f}")
        print(f"  平均评论数: {total_comments // len(self.all_data):.1f}")
        print(f"{'='*60}\n")


def interactive_mode():
    """交互式模式"""
    scraper = UniversalScraper()
    
    print("=" * 60)
    print("通用搜索爬虫系统")
    print("支持平台: 微博、知乎")
    print("=" * 60)
    
    while True:
        print("\n请输入关键词（输入 'exit' 退出）:")
        keyword = input("关键词 > ").strip()
        
        if keyword.lower() == 'exit':
            print("退出系统...")
            break
        
        if not keyword:
            print("[提示] 关键词不能为空")
            continue
        
        print(f"\n请输入每个平台需要获取的数据量（默认50）:")
        max_input = input("数据量 > ").strip()
        max_results = int(max_input) if max_input.isdigit() else 50
        
        # 开始搜索
        data = scraper.search_all_platforms(keyword, max_results)
        
        if data:
            # 显示统计
            scraper.show_statistics()
            
            # 询问是否保存
            print("是否保存数据？(y/n)")
            save_choice = input("> ").strip().lower()
            
            if save_choice == 'y':
                scraper.save_to_csv()
                scraper.save_to_json()
        else:
            print("[提示] 未获取到数据")
        
        # 清空数据，准备下一次搜索
        scraper.all_data = []


def main():
    """主函数 - 命令行模式"""
    import sys
    
    if len(sys.argv) > 1:
        # 命令行模式
        keyword = sys.argv[1]
        max_results = int(sys.argv[2]) if len(sys.argv) > 2 else 50
        
        scraper = UniversalScraper()
        data = scraper.search_all_platforms(keyword, max_results)
        
        if data:
            scraper.show_statistics()
            scraper.save_to_csv()
            scraper.save_to_json()
    else:
        # 交互式模式
        interactive_mode()


if __name__ == '__main__':
    main()
