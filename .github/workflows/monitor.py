import json, os, re, sys, time, urllib.error, urllib.request

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36 LegalGrowth-Monitor'
MODE = sys.argv[1] if len(sys.argv) > 1 else 'key'
SITEMAPS = [
    'https://www.leekelaw.com/page-sitemap1.xml',
    'https://www.leekelaw.com/page-sitemap2.xml',
]


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


opener = urllib.request.build_opener(NoRedirect)


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    try:
        with opener.open(req, timeout=30) as r:
            return r.status, r.read().decode('utf-8', 'ignore')
    except urllib.error.HTTPError as e:
        return e.code, ''
    except Exception:
        return 0, ''


def bypass(url):
    return url + ('?' if '?' not in url else chr(38)) + 'cb=' + str(int(time.time()))


if MODE == 'sitemap':
    urls = []
    for sm in SITEMAPS:
        code, body = fetch(sm)
        urls += re.findall(r'[<]loc[>]\s*(.*?)\s*[<]/loc[>]', body)
        time.sleep(2)
else:
    urls = [u.strip() for u in open('urls.txt') if u.strip()]

bad = []
for u in urls:
    normal = fetch(u)[0] if MODE == 'key' else '-'
    time.sleep(2)
    origin = fetch(bypass(u))[0]
    time.sleep(2)
    if origin != 200 or normal not in (200, '-'):
        bad.append(u + ' | normal ' + str(normal) + ' | bypass ' + str(origin))

print('checked', len(urls), 'bad', len(bad))

if bad or not urls:
    stamp = time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())
    lines = bad if urls else ['Monitor read 0 URLs. Check urls.txt or the sitemap.']
    text = (
        'CRITICAL 404 <users/all> Leeke monitor ('
        + MODE
        + ' run, '
        + stamp
        + ')\n'
        + '\n'.join(lines)
    )
    data = json.dumps({'text': text}).encode('utf-8')
    req = urllib.request.Request(
        os.environ['CHAT_WEBHOOK'],
        data=data,
        headers={'Content-Type': 'application/json'},
    )
    urllib.request.urlopen(req, timeout=30)
