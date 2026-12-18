"""Automated checks for Traditional Chinese translation + segment alignment.
usage: checks_tc.py DATA_JSON [OUT_PROBLEMS_JSON]
DATA_JSON: {id: {'segs': [{'g': int, 't': str}, ...], 'note': str, ...}}
"""
import json, re, sys, collections

R = '/home/eliran/dev/LXX-Rahlfs-1935/17_Chinese_translation'
T = {json.loads(l)['id']: json.loads(l) for l in open(R + '/work/tc_tasks.jsonl', encoding='utf8')}
D = json.load(open(sys.argv[1], encoding='utf8'))

# Strictly simplified-only characters (not valid Traditional Chinese)
SIMP_ONLY = set("国这对着时过还发门问东车后个来为里众体广书买乱亲产亿仅从仓仪优会传伤伦伪侦侧侨儿充兰关兴养写军农决况净减凑凝凤凭凯击凿划刘则创删刮制剂剑剧剩剪劝办务动助努劲劳势勋协卖卫厅历厉压厌厕县参变叙号叹吓吗吧听启吴吸吹吻吼呀呆员呢周味呵呼咱咳咸咽哄哇哈响哑哗哥哦哨哭哲哺哼售唯唱唾商啊问啥啦啪善喇喊喜喝喧喻丧乔单嗅嗜嗟嗣嗯嘉尝嘘嘛器噪噬严嚼团园困围图圆圈圣场坏坛坝坟坠坡坤坦坪垂型垒垢垫垮埃埋城域培基堂堆堕堡堪报堵塑塔涂塞填境增墨壁壮声壳处备复够头夸夺奇奈奋奔奖套奥妇妈妖妙妥妹妻姆始姐姑委姿威娃娘婆婚媒嫁嫌嫩孙宁学宝实审客宣室宫害家容宽宿寂寄密富寒察寡寝写宠将尊小少尔尘尚尝尤就尺尼尽尾局层居屈屋展属岁岂岗岛岩岭岳岸峡峰峭峻崇崎崩嵌巅工左巧巨差己已巴巷币师希帐帕帖帝帅带帮常幅幕干平年幸幻幼庄庆庇床序库应底店庙府度座庭庶康庸廉廊廓延建开异弃弄式引弟张弥弦弯弱弹强归当录彦彩雕影彻彼往征待很律徒得徘徙御循微德徽必忆忌忍志忘忙忠忧快念忽怀态怒怕怜思急怨怪总恋恐恒恕恩息恰恶恳患悬悲情惊惑惜惠惰恼想愁愈意愚爱感愤愧愿慈慌慎慕慢慧虑慰庆憋凭") - set("里征后划為裡眾台體廣書買亂親產億僅從倉儀優會傳傷倫偽偵側僑兒充蘭關興養寫軍農決況淨減湊凝鳳憑凱擊鑿劃劉則創刪刮制劑劍劇剩剪勸辦務動助努勁勞勢勳協賣衛廳歷厲壓厭廁縣參變敘號嘆嚇嗎吧聽啟吳吸吹吻吼呀呆員呢周味呵呼咱咳咸咽哄哇哈響啞嘩哥哦哨哭哲哺哼售唯唱唾商啊問啥啦啪善喇喊喜喝喧喻喪喬單嗅嗜嗟嗣嗯嘉嘗噓嘛器噪噬嚴嚼團園困圍圖圓圈聖場壞壇壩墳墜坡坤坦坪垂型壘垢墊垮埃埋城域培基堂堆墮堡堪報堵塑塔塗塞填境增墨壁壯聲殼處備復夠頭誇奪奇奈奮奔獎套奧婦媽妖妙妥妹妻姆始姐姑委姿威娃娘婆婚媒嫁嫌嫩孫寧學寶實審客宣室宮害家容寬宿寂寄密富寒察寡寢寫寵將尊小少爾塵尚嘗尤就尺尼盡尾局層居屈屋展屬歲豈崗島岩嶺岳岸峽峰峭峻崇崎崩嵌巔工左巧巨差己已巴巷幣師希帳帕帖帝帥帶幫常幅幕干平年幸幻幼莊慶庇床序庫應底店廟府度座庭庶康庸廉廊廓延建開異棄弄式引弟張彌弦彎弱彈強歸當錄彥彩雕影徹彼往徵待很律徒得徘徙御循微德徽必憶忌忍志忘忙忠憂快念忽懷態怒怕憐思急怨怪總戀恐恆恕恩息恰惡懇患懸悲情驚惑惜惠惰惱想愁愈意愚愛感憤愧願慈慌慎慕慢慧慮慰慶憋憑")
PUNCT_SET = set("。，、？！；：「」『』（）—…《》〈〉—")

probs = {}; stats = collections.Counter()
by_chap_q = collections.defaultdict(lambda: [0, 0, 0, 0])
for i, t in T.items():
    if i not in D: continue
    r = D[i]; segs = r.get('segs', [])
    p = []
    txt = ''.join(x['t'] for x in segs)
    if not txt.strip(): probs[i] = ['empty']; stats['empty'] += 1; continue
    N = len(t['greek'])
    for s in segs:
        gnum, segt = s['g'], s['t']
        if not isinstance(gnum, int) or gnum < 0 or gnum > N:
            p.append(f'bad greek_num {gnum}'); break
        if gnum == 0:
            if any(c not in PUNCT_SET for c in segt):
                p.append(f'non-punct in g=0: {segt}'); break
        else:
            if any(c in PUNCT_SET or c in '",.!?;:' for c in segt):
                p.append(f'punct inside g={gnum}: {segt}'); break
    if re.search(r'[A-Za-z<>]|&[a-z]+;|"', txt):
        p.append('ascii or markup in text')
    if '耶和華' in txt or '上帝' in txt or '祂' in txt:
        p.append('forbidden term (耶和華/上帝/祂)')
    bad_simp = [c for c in txt if c in SIMP_ONLY]
    if bad_simp: p.append('simplified chars: ' + ''.join(sorted(set(bad_simp))))
    note = r.get('note') or ''
    if any(q in note for q in '「」『』""'): p.append('quotes in note')
    k = (t['src'], t['book'], t['chapter'])
    by_chap_q[k][0] += txt.count('「'); by_chap_q[k][1] += txt.count('」')
    by_chap_q[k][2] += txt.count('『'); by_chap_q[k][3] += txt.count('』')
    if p: probs[i] = p
    stats['checked'] += 1

badq = [k for k, (a, b, c, d) in by_chap_q.items() if a != b or c != d]
print(dict(stats), '| verses with problems:', len(probs), '| chapters with quote mismatch:', len(badq))
if badq: print('quote mismatches:', badq[:10])
json.dump({'verse_problems': probs, 'quote_chapters': [list(k) for k in badq]}, open(sys.argv[2] if len(sys.argv) > 2 else 'work/tc_problems.json', 'w'), ensure_ascii=False)
