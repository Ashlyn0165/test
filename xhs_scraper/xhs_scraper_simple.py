# -*- coding: utf-8 -*-
"""
小红书香水香薰评价爬虫（简化版）
用于爬取小红书上关于香水、香薰等产品的用户评价
注意：需要手动更新Cookie
"""

import requests
import time
import csv
import json
from datetime import datetime

def main():
    """主函数"""
    
    # 配置参数 - 请定期更新Cookie
    COOKIE = 'abRequestId=e5c78f9c-b0d9-57d2-bc15-2324de34f3af; webBuild=5.11.0; xsecappid=xhs-pc-web; a1=19c28790f40ecxfwvr5pwkby77sq81p5y08f90a8450000223055; webId=7529e7569c4d2ad12643f029ca63d339; gid=yjSJYWjyfjvKyjSJYWj8i88048dSCiEhF2UEYY4TDvWWMi28AYyU2j888JJq8228KWK8ySj4; websectiga=7750c37de43b7be9de8ed9ff8ea0e576519e8cd2157322eb972ecb429a7735d4; web_session=0400698e7d274c57ba6d7d7bb63b4bc8218c29; id_token=VjEAAIebL2srj0iQKAK9rlrrCa2sVCTR0TwaoYJ6Bc/FIvgSou4BAxnfnaZ/DJwob2PWsXe07Urv/d3l5VnTu+OaT61CdkKthQPXyHLRu6y/kUPRTTwN1Qu0d/cFFLT9rDvTyxW7; unread={%22ub%22:%226980bae9000000001a02793c%22%2C%22ue%22:%226981d05b000000000e03c4e1%22%2C%22uc%22:21}; sec_poison_id=55f026f6-f85c-42e0-8259-b4c777959983; loadts=1770206216754'
    
    KEYWORDS = ['香水', '香薰']
    MAX_NOTES = 100
    
    print("=" * 60)
    print("小红书香水香薰评价爬虫")
    print("=" * 60)
    print("\n[注意] 本程序需要有效的Cookie才能运行")
    print("[建议] 由于小红书API频繁更新，建议使用手动收集数据")
    print("\n[替代方案] 推荐使用以下方式：")
    print("1. 手动访问小红书搜索页面")
    print("2. 使用浏览器插件（如 Web Scraper）")
    print("3. 使用小红书开放平台API（需要申请）")
    print("\n[当前Cookie有效性测试]")
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Accept-Encoding': 'gzip, deflate, br',
        'Origin': 'https://www.xiaohongshu.com',
        'Referer': 'https://www.xiaohongshu.com/',
        'Cookie': COOKIE
    }
    
    # 测试API是否可用
    test_url = 'https://edith.xiaohongshu.com/api/sns/web/v1/search/notes'
    params = {
        'keyword': '香水',
        'page': 1,
        'page_size': 1,
        'search_id': f"test_{int(time.time())}",
        'sort': 'general'
    }
    
    try:
        print(f"[测试] 正在测试API连接...")
        response = requests.get(test_url, headers=headers, params=params, timeout=10)
        print(f"[测试] 状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"[成功] API正常响应")
            print(f"[数据] 返回数据: {json.dumps(data, ensure_ascii=False, indent=2)[:200]}...")
        else:
            print(f"[失败] API返回错误: {response.status_code}")
            print(f"[响应] {response.text[:200]}...")
            
            print("\n" + "=" * 60)
            print("Cookie可能已过期或API地址已更新")
            print("=" * 60)
            print("\n建议操作：")
            print("1. 重新获取Cookie（登录小红书 -> F12 -> Network -> 复制Cookie）")
            print("2. 检查是否有网络连接问题")
            print("3. 联系开发者获取最新API地址")
            
    except Exception as e:
        print(f"[错误] 测试失败: {str(e)}")
        print("\n可能的原因：")
        print("- Cookie已过期")
        print("- 网络连接问题")
        print("- API地址已更改")
        
        print("\n建议的解决方案：")
        print("方案1: 手动数据收集")
        print("- 访问 https://www.xiaohongshu.com")
        print("- 搜索关键词：香水、香薰")
        print("- 手动记录感兴趣的笔记数据")
        
        print("\n方案2: 使用专业爬虫工具")
        print("- Octoparse")
        print("- ParseHub")
        print("- ScrapeStorm")
        
        print("\n方案3: 使用浏览器扩展")
        print("- Web Scraper (Chrome扩展)")
        print("- Data Miner")
        print("- Instant Data Scraper")

if __name__ == '__main__':
    main()
