import json, sys

sys.stdout = open('check_output.txt', 'w', encoding='utf-8')

posts = json.load(open('data/posts.json', encoding='utf-8'))
relations = json.load(open('data/relations.json', encoding='utf-8'))

print(f'Posts: {len(posts)}')
print(f'Relations: {len(relations)}')

print('\n--- Sample relations ---')
for r in relations[:5]:
    print(json.dumps(r, ensure_ascii=False))

print('\n--- Posts with reposts ---')
repost_posts = [(p['weibo_id'], p['user_name'], p['reposts_count'], p['content'][:50]) for p in posts if p['reposts_count'] > 0]
repost_posts.sort(key=lambda x: x[2], reverse=True)
print(f'Posts with reposts > 0: {len(repost_posts)}')
for p in repost_posts[:10]:
    print(f'  ID:{p[0]} User:{p[1]} Reposts:{p[2]} Content:{p[3]}')
