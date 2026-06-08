import json, sys
from crawler.weibo_crawler import read_cookie_file, fetch_url

sys.stdout = open('api_test_output.txt', 'w', encoding='utf-8')

cookie_str = read_cookie_file('data/cookies.txt')
print(f'Cookie length: {len(cookie_str)}')

# Test with a post that has reposts (微公益, 1871 reposts)
weibo_id = '5186226418091858'
url = f'https://m.weibo.cn/api/statuses/repostTimeline?id={weibo_id}&page=1'
print(f'URL: {url}')

try:
    html = fetch_url(url, cookie_str)
    data = json.loads(html)
    print(f'API ok: {data.get("ok")}')
    print(f'Keys: {list(data.keys())}')

    d = data.get('data', {})
    print(f'data type: {type(d).__name__}')
    if isinstance(d, dict):
        print(f'data keys: {list(d.keys())}')
        print(f'total_number: {d.get("total_number")}')
        inner_data = d.get('data', [])
        print(f'inner data length: {len(inner_data) if inner_data else 0}')
        if inner_data and len(inner_data) > 0:
            first = inner_data[0]
            user = first.get('user', {})
            print(f'First reposter: {user.get("screen_name")} ID:{user.get("id")}')
    elif isinstance(d, list):
        print(f'data list length: {len(d)}')
        if d:
            first = d[0]
            user = first.get('user', {})
            print(f'First reposter: {user.get("screen_name")} ID:{user.get("id")}')
    else:
        print(f'Unexpected data type: {d}')
except Exception as e:
    print(f'Error: {e}')
    print(f'Response preview: {html[:500]}')
