import json
import urllib.request
import urllib.error
import ssl
import urllib.parse

def handler(request, response):
    platform = request.query.get('platform', 'weibo').lower()

    supported = {'weibo': 'weibo', 'douyin': 'douyin', 'xiaohongshu': 'xiaohongshu', 'xhs': 'xiaohongshu'}
    if platform not in supported:
        platform = 'weibo'
    target = f'https://uapis.cn/api/v1/misc/hotboard?type={supported[platform]}'

    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    req = urllib.request.Request(target, headers={
        'User-Agent': 'Mozilla/5.0',
        'Accept': 'application/json'
    })

    try:
        with urllib.request.urlopen(req, context=ctx, timeout=10) as resp:
            data = resp.read()
            return {
                'statusCode': 200,
                'headers': {
                    'Content-Type': 'application/json; charset=utf-8',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': data.decode('utf-8')
            }
    except urllib.error.HTTPError as e:
        return {
            'statusCode': e.code,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': str(e)})
        }
    except Exception as e:
        return {
            'statusCode': 502,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': str(e)})
        }
