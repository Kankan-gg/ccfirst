import json, sys
sys.stdout = open('post_samples.txt', 'w', encoding='utf-8')
posts = json.load(open('data/posts.json', encoding='utf-8'))

sources = {}
for p in posts:
    s = p.get('source','')
    sources[s] = sources.get(s, 0) + 1
print('=== Sources Distribution ===')
for s, c in sorted(sources.items(), key=lambda x: -x[1])[:15]:
    print(f'  {s}: {c}')

users = set(p['user_name'] for p in posts)
print(f'\n=== Unique users: {len(users)} ===')

timestamps = [p['timestamp'] for p in posts if p['timestamp']]
timestamps.sort()
print(f'Time range: {timestamps[0]} to {timestamps[-1]}')

print('\n=== Top 10 by reposts ===')
posts_sorted = sorted(posts, key=lambda p: p['reposts_count'], reverse=True)
for p in posts_sorted[:10]:
    print(f'  {p["reposts_count"]:>5} reposts | {p["user_name"]:>12} | {p["content"][:60]}')

print('\n=== Post types by content keywords ===')
disaster = sum(1 for p in posts if '洪' in p['content'] or '灾' in p['content'] or '救' in p['content'])
donation = sum(1 for p in posts if '捐' in p['content'] or '物资' in p['content'] or '公益' in p['content'])
emotion = sum(1 for p in posts if '加油' in p['content'] or '挺住' in p['content'] or '平安' in p['content'])
print(f'  Disaster/info posts: {disaster}')
print(f'  Donation/material posts: {donation}')
print(f'  Emotional support posts: {emotion}')
