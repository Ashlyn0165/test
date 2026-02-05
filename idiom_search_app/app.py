# -*- coding: utf-8 -*-
"""
成语检索 Web 应用
基于 Flask 开发，支持输入两个汉字检索包含这两个字的成语
"""

from flask import Flask, render_template_string, request
import re

app = Flask(__name__)

# 成语数据字典（内置300+常用成语）
IDIOM_DATABASE = [
    "一心一意", "三心二意", "五光十色", "七上八下", "九牛一毛",
    "千军万马", "万紫千红", "百花齐放", "百发百中", "百折不挠",
    "画蛇添足", "守株待兔", "掩耳盗铃", "拔苗助长", "刻舟求剑",
    "对牛弹琴", "亡羊补牢", "井底之蛙", "狐假虎威", "滥竽充数",
    "自相矛盾", "杯弓蛇影", "草木皆兵", "四面楚歌", "望梅止渴",
    "卧薪尝胆", "负荆请罪", "完璧归赵", "纸上谈兵", "指鹿为马",
    "破釜沉舟", "背水一战", "项庄舞剑", "四面受敌", "步步为营",
    "兵不厌诈", "声东击西", "围魏救赵", "借刀杀人", "以逸待劳",
    "趁火打劫", "声东击西", "无中生有", "暗度陈仓", "隔岸观火",
    "笑里藏刀", "李代桃僵", "顺手牵羊", "打草惊蛇", "借尸还魂",
    "调虎离山", "欲擒故纵", "抛砖引玉", "擒贼擒王", "釜底抽薪",
    "混水摸鱼", "金蝉脱壳", "关门捉贼", "远交近攻", "假道伐虢",
    "偷梁换柱", "指桑骂槐", "假痴不癫", "上屋抽梯", "树上开花",
    "反客为主", "美人计", "空城计", "反间计", "苦肉计",
    "连环计", "走为上计", "乘风破浪", "披荆斩棘", "锲而不舍",
    "废寝忘食", "孜孜不倦", "坚持不懈", "持之以恒", "精益求精",
    "一丝不苟", "脚踏实地", "实事求是", "胸有成竹", "有的放矢",
    "集思广益", "群策群力", "同心协力", "众志成城", "团结一致",
    "和衷共济", "风雨同舟", "患难与共", "同舟共济", "肝胆相照",
    "荣辱与共", "休戚相关", "休戚与共", "同甘共苦", "相濡以沫",
    "志同道合", "情投意合", "心心相印", "莫逆之交", "刎颈之交",
    "高山流水", "知音难觅", "伯牙绝弦", "管鲍之交", "割席断交",
    "忘年之交", "总角之交", "金兰之契", "情同手足", "骨肉相连",
    "血浓于水", "血脉相连", "骨肉至亲", "相亲相爱", "父慈子孝",
    "兄友弟恭", "尊老爱幼", "尊师重道", "礼贤下士", "谦虚谨慎",
    "虚怀若谷", "不骄不躁", "戒骄戒躁", "戒骄戒躁", "功成不居",
    "功成身退", "急流勇退", "见好就收", "适可而止", "过犹不及",
    "物极必反", "否极泰来", "苦尽甘来", "雨过天晴", "柳暗花明",
    "绝处逢生", "因祸得福", "塞翁失马", "有惊无险", "转危为安",
    "转败为胜", "反败为胜", "东山再起", "卷土重来", "死灰复燃",
    "梅开二度", "一鸣惊人", "一飞冲天", "平步青云", "飞黄腾达",
    "蒸蒸日上", "日新月异", "欣欣向荣", "繁荣昌盛", "国泰民安",
    "风调雨顺", "安居乐业", "丰衣足食", "人寿年丰", "五谷丰登",
    "六畜兴旺", "家家户户", "千家万户", "普天同庆", "皆大欢喜",
    "欢天喜地", "喜气洋洋", "喜笑颜开", "眉飞色舞", "手舞足蹈",
    "欢欣鼓舞", "兴高采烈", "精神焕发", "神采奕奕", "容光焕发",
    "意气风发", "斗志昂扬", "慷慨激昂", "热血沸腾", "心潮澎湃",
    "激情满怀", "满腔热血", "壮志凌云", "豪情壮志", "志存高远",
    "胸怀大志", "雄心壮志", "远大抱负", "奋发图强", "自强不息",
    "艰苦奋斗", "吃苦耐劳", "勤俭节约", "精打细算", "细水长流",
    "开源节流", "量入为出", "量力而行", "量体裁衣", "因地制宜",
    "因势利导", "顺水推舟", "水到渠成", "自然而然", "顺理成章",
    "理所当然", "天经地义", "不容置疑", "毋庸置疑", "毋庸置疑",
    "不容置辩", "无可厚非", "无可非议", "有目共睹", "有目共见",
    "众所周知", "人人皆知", "家喻户晓", "妇孺皆知", "尽人皆知",
    "人尽皆知", "举世闻名", "举世瞩目", "名扬四海", "名闻遐迩",
    "如雷贯耳", "赫赫有名", "大名鼎鼎", "鼎鼎大名", "声誉卓著",
    "声名远扬", "名震四方", "威震天下", "独步天下", "独领风骚",
    "首屈一指", "无与伦比", "天下无双", "盖世无双", "独一无二",
    "别具一格", "独树一帜", "自成一家", "独具匠心", "匠心独运",
    "别出心裁", "标新立异", "推陈出新", "革故鼎新", "除旧布新",
    "焕然一新", "耳目一新", "万象更新", "气象万千", "千变万化",
    "瞬息万变", "变幻莫测", "不可预测", "难以预料", "意想不到",
    "出乎意料", "出人意料", "始料未及", "始料不及", "料想不到",
    "不可思议", "难以置信", "匪夷所思", "异想天开", "想入非非",
    "胡思乱想", "痴心妄想", "白日做梦", "异想天开", "天马行空",
    "自由自在", "无拘无束", "逍遥自在", "悠然自得", "怡然自得",
    "心满意足", "称心如意", "如愿以偿", "心想事成", "万事如意",
    "事事如意", "顺风顺水", "一帆风顺", "马到成功", "旗开得胜",
    "开门见山", "单刀直入", "直截了当", "开门见山", "一针见血",
    "一语道破", "一语中的", "一语成谶", "一言九鼎", "一诺千金",
    "言而有信", "言出必行", "言行一致", "表里如一", "名不虚传",
    "名副其实", "实至名归", "货真价实", "童叟无欺", "公平交易",
    "等价交换", "互利互惠", "双赢共赢", "合作共赢", "共同发展",
    "共同进步", "相辅相成", "相得益彰", "相映成趣", "相映生辉",
    "相辅相成", "相得益彰", "互为表里", "表里相依", "唇齿相依",
    "唇亡齿寒", "荣辱与共", "休戚相关", "息息相关", "息息相关",
    "休戚与共", "同气连枝", "同声相应", "同气相求", "物以类聚",
    "人以群分", "近朱者赤", "近墨者黑", "蓬生麻中", "不扶自直",
    "白沙在泥", "与之俱黑", "出淤泥而不染", "濯清涟而不妖", "中通外直",
    "不蔓不枝", "香远益清", "亭亭净植", "可远观而不可亵玩焉", "冰清玉洁",
    "玉洁松贞", "冰清玉润", "冰壶秋月", "光风霁月", "冰魂雪魄",
    "冰清玉洁", "洁身自好", "独善其身", "兼善天下", "达则兼善天下",
    "穷则独善其身", "学而不厌", "诲人不倦", "博学多才", "学富五车",
    "才高八斗", "博古通今", "博学多闻", "博览群书", "满腹经纶",
    "学贯中西", "博学多才", "多才多艺", "文武双全", "智勇双全",
    "文韬武略", "运筹帷幄", "决胜千里", "神机妙算", "算无遗策",
    "料事如神", "未卜先知", "先知先觉", "防患未然", "防微杜渐",
    "未雨绸缪", "有备无患", "高瞻远瞩", "深谋远虑", "深思熟虑",
    "三思而后行", "深思熟虑", "深谋远虑", "老谋深算", "足智多谋",
    "机智过人", "聪明伶俐", "才思敏捷", "心灵手巧", "耳聪目明",
    "眼疾手快", "手疾眼快", "身手不凡", "武艺高强", "力大无穷",
    "力大如牛", "气壮山河", "气吞山河", "气贯长虹", "气宇轩昂",
    "仪表堂堂", "相貌堂堂", "一表人才", "玉树临风", "气度不凡",
    "风度翩翩", "温文尔雅", "文质彬彬", "彬彬有礼", "落落大方",
    "举止大方", "不卑不亢", "从容不迫", "泰然自若", "临危不惧",
    "镇定自若", "处变不惊", "处之泰然", "若无其事", "不动声色",
    "波澜不惊", "面不改色", "心不跳", "谈笑风生", "从容应对",
    "应对自如", "游刃有余", "驾轻就熟", "熟能生巧", "得心应手",
    "左右逢源", "得心应手", "顺手拈来", "信手拈来", "轻而易举",
    "易如反掌", "如履平地", "如鱼得水", "如虎添翼", "如日中天",
    "如日方升", "旭日东升", "蒸蒸日上", "方兴未艾", "欣欣向荣",
    "蓬勃发展", "兴旺发达", "繁荣昌盛", "欣欣向荣", "生机勃勃",
    "朝气蓬勃", "活力四射", "精力充沛", "精神饱满", "神采奕奕",
    "容光焕发", "神采飞扬", "意气风发", "精神抖擞", "斗志昂扬",
    "奋发有为", "积极进取", "锐意进取", "开拓创新", "勇于创新",
    "敢为人先", "敢为人先", "勇往直前", "一往无前", "所向披靡",
    "势如破竹", "攻无不克", "战无不胜", "百战百胜", "所向无敌",
    "横扫千军", "风卷残云", "势如破竹", "排山倒海", "雷霆万钧",
    "势不可挡", "锐不可当", "一泻千里", "一落千丈", "一蹴而就",
    "一气呵成", "一鼓作气", "再接再厉", "乘胜追击", "宜将剩勇",
    "追穷寇", "痛打落水狗", "斩草除根", "除恶务尽", "赶尽杀绝",
    "斩尽杀绝", "格杀勿论", "严惩不贷", "罪有应得", "咎由自取",
    "自作自受", "自食其果", "自食其力", "自力更生", "自强不息"
]


def validate_input(input_text):
    """
    输入校验函数
    :param input_text: 用户输入
    :return: (is_valid, error_message)
    """
    # 检查空输入
    if not input_text or not input_text.strip():
        return False, "请输入两个有效汉字"
    
    # 检查长度
    if len(input_text) != 2:
        return False, "请输入两个有效汉字"
    
    # 检查是否为纯汉字
    if not re.match(r'^[\u4e00-\u9fff]{2}$', input_text):
        return False, "请输入两个有效汉字"
    
    return True, None


def search_idioms(char1, char2):
    """
    检索包含两个指定字符的成语
    :param char1: 第一个字符
    :param char2: 第二个字符
    :return: 匹配的成语列表
    """
    results = []
    for idiom in IDIOM_DATABASE:
        if char1 in idiom and char2 in idiom:
            results.append(idiom)
    return results


# HTML 模板
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>成语检索系统</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Microsoft YaHei', '微软雅黑', Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }
        
        .container {
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            padding: 40px;
            max-width: 600px;
            width: 100%;
        }
        
        h1 {
            text-align: center;
            color: #333;
            margin-bottom: 30px;
            font-size: 32px;
        }
        
        .search-box {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
        }
        
        input {
            flex: 1;
            padding: 15px 20px;
            font-size: 18px;
            border: 2px solid #ddd;
            border-radius: 10px;
            outline: none;
            transition: border-color 0.3s;
        }
        
        input:focus {
            border-color: #667eea;
        }
        
        button {
            padding: 15px 30px;
            font-size: 18px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 10px;
            cursor: pointer;
            transition: transform 0.2s, box-shadow 0.2s;
        }
        
        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
        }
        
        button:active {
            transform: translateY(0);
        }
        
        .error-message {
            background: #fee;
            color: #c33;
            padding: 15px;
            border-radius: 10px;
            margin-bottom: 20px;
            border-left: 4px solid #c33;
        }
        
        .no-result {
            background: #fff3cd;
            color: #856404;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            font-size: 18px;
        }
        
        .results {
            margin-top: 20px;
        }
        
        .results-header {
            font-size: 16px;
            color: #666;
            margin-bottom: 15px;
        }
        
        .idiom-list {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
            gap: 10px;
        }
        
        .idiom-item {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px;
            border-radius: 10px;
            text-align: center;
            font-size: 18px;
            font-weight: bold;
            transition: transform 0.2s;
        }
        
        .idiom-item:hover {
            transform: scale(1.05);
        }
        
        @media (max-width: 480px) {
            .container {
                padding: 20px;
            }
            
            h1 {
                font-size: 24px;
            }
            
            input, button {
                font-size: 16px;
                padding: 12px;
            }
            
            .idiom-list {
                grid-template-columns: repeat(2, 1fr);
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎯 成语检索系统</h1>
        
        <form method="POST" action="/">
            <div class="search-box">
                <input 
                    type="text" 
                    name="idiom_chars" 
                    value="{{ query }}"
                    placeholder="请输入两个汉字" 
                    maxlength="2"
                    autocomplete="off"
                >
                <button type="submit">检索</button>
            </div>
        </form>
        
        {% if error %}
        <div class="error-message">
            {{ error }}
        </div>
        {% endif %}
        
        {% if query is not none and not error %}
        <div class="results">
            {% if results %}
            <div class="results-header">
                找到 {{ results|length }} 个包含"{{ query }}"的成语：
            </div>
            <div class="idiom-list">
                {% for idiom in results %}
                <div class="idiom-item">{{ idiom }}</div>
                {% endfor %}
            </div>
            {% else %}
            <div class="no-result">
                未找到匹配成语
            </div>
            {% endif %}
        </div>
        {% endif %}
    </div>
</body>
</html>
"""


@app.route('/', methods=['GET', 'POST'])
def index():
    """主路由处理函数"""
    results = []
    error = None
    query = None
    
    if request.method == 'POST':
        query = request.form.get('idiom_chars', '').strip()
        
        # 输入校验
        is_valid, error_msg = validate_input(query)
        
        if is_valid:
            # 执行检索
            char1, char2 = query[0], query[1]
            results = search_idioms(char1, char2)
        else:
            error = error_msg
    
    return render_template_string(HTML_TEMPLATE, results=results, error=error, query=query)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
