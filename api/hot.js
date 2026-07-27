export default async function handler(req, res) {
  const platform = (req.query.platform || 'weibo').toLowerCase();

  const supported = { weibo: 'weibo', douyin: 'douyin', xiaohongshu: 'xiaohongshu', xhs: 'xiaohongshu' };
  const targetPlatform = supported[platform] || 'weibo';
  const target = `https://uapis.cn/api/v1/misc/hotboard?type=${targetPlatform}`;

  try {
    const response = await fetch(target, {
      headers: {
        'User-Agent': 'Mozilla/5.0',
        'Accept': 'application/json'
      },
      timeout: 10000
    });

    const data = await response.text();
    res.setHeader('Content-Type', 'application/json; charset=utf-8');
    res.setHeader('Access-Control-Allow-Origin', '*');
    res.status(response.status).send(data);
  } catch (error) {
    res.setHeader('Content-Type', 'application/json; charset=utf-8');
    res.setHeader('Access-Control-Allow-Origin', '*');
    res.status(502).json({ error: error.message });
  }
}
