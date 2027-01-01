"""Rewrite the merged pull request section of README.md between its two markers."""
import html, json, os, urllib.parse, urllib.request

USER = "Sanskriti10247"
START, END = "<!--START_MERGED_PRS-->", "<!--END_MERGED_PRS-->"
QUERY = f"author:{USER} is:pr is:merged is:public -user:{USER}"

url = "https://api.github.com/search/issues?" + urllib.parse.urlencode({"q": QUERY, "per_page": 100})
headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-readme"}
if os.environ.get("GITHUB_TOKEN"):
    headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
    data = json.load(r)

items = sorted(data["items"], key=lambda i: i["pull_request"]["merged_at"], reverse=True)
rows = []
for i in items[:10]:
    repo = i["repository_url"].split("/repos/")[1]
    title = html.escape(i["title"].strip()).replace("|", "&#124;")
    rows.append(f'<tr><td><a href="https://github.com/{repo}"><b>{repo}</b></a></td>'
                f'<td><a href="{i["html_url"]}">{title}</a></td>'
                f'<td><sub>{i["pull_request"]["merged_at"][:10]}</sub></td></tr>')

search = "https://github.com/pulls?q=" + urllib.parse.quote_plus(QUERY)
block = f"""{START}
<div align="center">

<a href="{search}"><img src="https://img.shields.io/badge/MERGED_IN_OTHER_PROJECTS-{data["total_count"]}-FF1493?style=for-the-badge&logo=git&logoColor=white" alt="Merged pull requests"/></a>

<table>
<tr><th>Repository</th><th>Pull request</th><th>Merged</th></tr>
{chr(10).join(rows)}
</table>

</div>
{END}"""

text = open("README.md", encoding="utf-8").read()
head, rest = text.split(START, 1)
tail = rest.split(END, 1)[1]
new = head + block + tail
if new != text:
    open("README.md", "w", encoding="utf-8").write(new)
