import json, sys, logging
logging.basicConfig(level=logging.DEBUG)
from crawler.weibo_crawler import read_cookie_file, ForwardAPICrawler

sys.stdout = open('debug_repost.txt', 'w', encoding='utf-8')

cookie_str = read_cookie_file('data/cookies.txt')
fc = ForwardAPICrawler(cookie_str)

# Test with a popular post
weibo_id = '5186226418091858'
forwards = fc._get_forwards(weibo_id)
print(f'Forwards found for {weibo_id}: {len(forwards)}')
if forwards:
    for f in forwards[:3]:
        print(json.dumps(f, ensure_ascii=False))

# Test recursive
print('\n--- Testing crawl_forward_chain ---')
all_f, all_r = fc.crawl_forward_chain(weibo_id, max_depth=2, max_forwards=30,
                                        root_user_id='2803301701', root_user_name='人民日报')
print(f'Total forwards: {len(all_f)}, relations: {len(all_r)}')
if all_r:
    for r in all_r[:3]:
        print(json.dumps(r.to_dict(), ensure_ascii=False))
