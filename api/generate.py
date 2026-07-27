import json
import urllib.request
import urllib.error
import ssl
import os

DASHSCOPE_API_URL = 'https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation'
DASHSCOPE_API_KEY = os.environ.get('DASHSCOPE_API_KEY', '')
DASHSCOPE_MODEL = 'qwen-max'

def handler(request, response):
    headers = {
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
        'Access-Control-Allow-Headers': 'Content-Type'
    }

    if request.method == 'OPTIONS':
        return {
            'statusCode': 200,
            'headers': headers,
            'body': ''
        }

    try:
        body = json.loads(request.body) if request.body else {}
        title = body.get('title', '')
        keywords = body.get('keywords', '')
    except Exception:
        return {
            'statusCode': 400,
            'headers': {**headers, 'Content-Type': 'application/json; charset=utf-8'},
            'body': json.dumps({'error': '请求格式错误'}, ensure_ascii=False)
        }

    if not title:
        return {
            'statusCode': 400,
            'headers': {**headers, 'Content-Type': 'application/json; charset=utf-8'},
            'body': json.dumps({'error': '缺少热搜标题'}, ensure_ascii=False)
        }

    if not DASHSCOPE_API_KEY:
        return {
            'statusCode': 500,
            'headers': {**headers, 'Content-Type': 'application/json; charset=utf-8'},
            'body': json.dumps({'error': 'API Key 未配置，请在 Vercel 环境变量中设置 DASHSCOPE_API_KEY'}, ensure_ascii=False)
        }

    keyword_desc = keywords if keywords else '（用户未提供，请假设一个年轻化消费品牌，如零食/奶茶/潮玩）'
    prompt = f'''# 角色
你是顶级广告公司的创意总监，最擅长的就是——**把任何热点和任何产品，玩出让人拍大腿的借势营销**。

# 输入
- 热点话题：「{title}」
- 客户产品：「{keyword_desc}」

# 核心铁则（违反就是不合格）
1. **产品必须是借势的主角**，不是背景板。文案里不能只是提一嘴产品名，产品要承担情绪价值或解决方案。
2. **不准写"这个热点+我们产品=好"这种废话**。要找到热点情绪和产品的「隐秘连接点」。
3. **不准跑题**。每一个角度、每一句文案，都必须让人看完后第一反应是「哦，这个产品适合这个场景」，而不是「这跟产品有啥关系」。

# 思考三步法
1. **拆情绪**：这个热点里的人，到底在爽/痛/焦虑/怀念什么？一句话说透。
2. **找场景**：这种情绪，发生在什么具体的、有画面感的场景里？
3. **嫁产品**：产品在这个场景里，扮演什么角色？是情绪的出口？是仪式感的载体？是尴尬的救星？是偷懒的借口？

# 优秀借势示范（请学习这种「产品是主角」的感觉）
- 热点「世界杯」× 零食：「嘘——别出声，点球了。嘴里有东西，才不会喊出来」→ 零食=紧张时的嘴替，产品是核心
- 热点「高考结束」× 奶茶：「走出考场那一刻，先干一杯奶茶庆祝一下自由」→ 奶茶=成人礼第一杯，产品是情绪载体
- 热点「年轻人不结婚」× 潮玩：「不结婚，但要和我的手办白头偕老」→ 潮玩=孤独感的解药，产品是态度
- 热点「不想上班」× 咖啡：「早上的咖啡，是给灵魂装的电池」→ 咖啡=续命刚需，产品是解决方案
- 热点「旅游自由」× 美团团购：「说走就走的旅行，到了地方先团个券吃饭」→ 团购=旅行省钱神器，产品自然融入场景

# 禁止的烂借势（看到直接打回）
- "蹭个热度，我们产品也来凑个热闹"式硬广
- "热点很火，我们产品也很棒"式硬凑
- 角度浮于表面："适合年轻用户""广大消费者都喜欢"这种空话
- 文案里没有产品名，或者产品名是硬塞进去的

# 输出格式（严格遵守）

## 一、借势切入点分析

**切入角度1：[4-8字吸睛标题]**
🎯 情绪锚点：[一句话，这个热点里的人在情绪什么]
💡 创意玩法：[具体怎么把产品嫁进去，要有画面、有梗、有具体的文案感觉]
📱 适合平台：[微博/小红书/抖音 选一个，说为什么]

**切入角度2：[标题]**
🎯 情绪锚点：...
💡 创意玩法：...
📱 适合平台：...

**切入角度3：[标题]**
🎯 情绪锚点：...
💡 创意玩法：...
📱 适合平台：...

三个角度风格必须不一样：一个走情绪共鸣，一个玩梗搞笑，一个反向犀利/反套路。

## 二、推荐文案示例
挑你最有信心的那个角度，写一段发布在社交媒体的文案。

硬要求：
- 产品名「{keyword_desc}」**必须自然地出现在文案里**，而且是核心角色，不是打酱油
- 开头3秒抓住人，别铺垫
- 像真人说话，不像官方广告
- 80-150字，短而炸
- 带2-3个贴合的hashtag
- 结尾留个钩子，让人想评论或转发'''

    dashscope_body = json.dumps({
        'model': DASHSCOPE_MODEL,
        'input': {
            'messages': [
                {'role': 'user', 'content': prompt}
            ]
        },
        'parameters': {
            'temperature': 0.9,
            'max_tokens': 2000
        }
    }).encode('utf-8')

    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    req = urllib.request.Request(DASHSCOPE_API_URL, data=dashscope_body, headers={
        'Authorization': f'Bearer {DASHSCOPE_API_KEY}',
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    }, method='POST')

    try:
        with urllib.request.urlopen(req, context=ctx, timeout=60) as resp:
            resp_data = resp.read().decode('utf-8')
            result = json.loads(resp_data)
            return {
                'statusCode': 200,
                'headers': {**headers, 'Content-Type': 'application/json; charset=utf-8'},
                'body': json.dumps({'output': result}, ensure_ascii=False)
            }
    except urllib.error.HTTPError as e:
        err_body = e.read().decode('utf-8', errors='ignore')
        return {
            'statusCode': e.code,
            'headers': {**headers, 'Content-Type': 'application/json; charset=utf-8'},
            'body': json.dumps({'error': f'百炼API错误: {err_body}'}, ensure_ascii=False)
        }
    except Exception as e:
        return {
            'statusCode': 502,
            'headers': {**headers, 'Content-Type': 'application/json; charset=utf-8'},
            'body': json.dumps({'error': f'请求失败: {str(e)}'}, ensure_ascii=False)
        }
