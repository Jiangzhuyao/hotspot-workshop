const DASHSCOPE_API_URL = 'https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation';
const DASHSCOPE_MODEL = 'qwen-max';

export default async function handler(req, res) {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');

  if (req.method === 'OPTIONS') {
    return res.status(200).send('');
  }

  const apiKey = process.env.DASHSCOPE_API_KEY;

  if (!apiKey) {
    return res.status(500).json({ error: 'API Key 未配置，请在 Vercel 环境变量中设置 DASHSCOPE_API_KEY' });
  }

  const { title, keywords } = req.body || {};

  if (!title) {
    return res.status(400).json({ error: '缺少热搜标题' });
  }

  const keywordDesc = keywords || '（用户未提供，请假设一个年轻化消费品牌，如零食/奶茶/潮玩）';

  const prompt = `# 角色
你是顶级广告公司的创意总监，最擅长的就是——**把任何热点和任何产品，玩出让人拍大腿的借势营销**。

# 输入
- 热点话题：「${title}」
- 客户产品：「${keywordDesc}」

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
- 产品名「${keywordDesc}」**必须自然地出现在文案里**，而且是核心角色，不是打酱油
- 开头3秒抓住人，别铺垫
- 像真人说话，不像官方广告
- 80-150字，短而炸
- 带2-3个贴合的hashtag
- 结尾留个钩子，让人想评论或转发`;

  try {
    const response = await fetch(DASHSCOPE_API_URL, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${apiKey}`,
        'Content-Type': 'application/json',
        'Accept': 'application/json'
      },
      body: JSON.stringify({
        model: DASHSCOPE_MODEL,
        input: {
          messages: [
            { role: 'user', content: prompt }
          ]
        },
        parameters: {
          temperature: 0.9,
          max_tokens: 2000
        }
      }),
      timeout: 60000
    });

    const result = await response.json();

    if (!response.ok) {
      return res.status(response.status).json({ error: `百炼API错误: ${JSON.stringify(result)}` });
    }

    res.setHeader('Content-Type', 'application/json; charset=utf-8');
    res.status(200).json({ output: result });
  } catch (error) {
    res.setHeader('Content-Type', 'application/json; charset=utf-8');
    res.status(502).json({ error: `请求失败: ${error.message}` });
  }
}
