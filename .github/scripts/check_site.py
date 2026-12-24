"""Validate the static GitHub Pages site without network requests."""
import argparse
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

ORIGIN = "https://arikkarim.com"
HOSTS = {"arikkarim.com", "www.arikkarim.com", "arikkarim.github.io"}
# Atlas has its own repository, build, and route tests.
OTHER_PROJECTS = ("/atlas/",)
NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
LEGACY = {
    "/reads/": "/reading/",
    "/work.html": "/work/",
    "/research.html": "/work/",
    "/research/research.html": "/work/",
    "/home.html": "/",
    "/home/": "/",
    "/writing/": "/work/",
    "/writing/ais-antitrust-paradox/": "/work/ais-antitrust-paradox/",
    "/writing/jurisprudence-of-prediction-markets/": "/work/jurisprudence-of-prediction-markets/",
    "/writing/re-evaluating-dual-use-technology-regulation/": "/work/re-evaluating-dual-use-technology-regulation/",
    "/writing/ais-antitrust-paradox/explainer/": "/work/ais-antitrust-paradox/explainer/",
}


def page_url(path):
    return ORIGIN + "/" + (path[:-10] if path.endswith("index.html") else path)


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.anchors = set()
        self.links = []
        self.canonicals = []
        self.noindex = False
        self.refresh = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        for anchor in (a.get("id"), a.get("name") if tag == "a" else None):
            if anchor:
                self.anchors.add(anchor)
        for key in ("href", "src", "poster", "action", "data-src"):
            if a.get(key):
                self.links.append(a[key])
        if a.get("srcset") and not a["srcset"].startswith("data:"):
            self.links.extend(x.strip().split()[0] for x in a["srcset"].split(",") if x.strip())
        if tag == "link" and "canonical" in a.get("rel", "").lower().split():
            self.canonicals.append(a.get("href", ""))
        if tag == "meta":
            if a.get("name", "").lower() in {"robots", "googlebot"}:
                self.noindex |= "noindex" in a.get("content", "").lower()
            if a.get("http-equiv", "").lower() == "refresh":
                value = a.get("content", "")
                match = re.fullmatch(r'\s*0\s*;\s*url\s*=\s*(.+?)\s*', value, re.I)
                self.refresh.append(match.group(1).strip("'\"") if match else None)
            if a.get("property", "").lower() in {"og:url", "og:image"} and a.get("content"):
                self.links.append(a["content"])
        if a.get("style"):
            self.links.extend(css_links(a["style"]))


def css_links(text):
    return [m.group(2).strip() for m in re.finditer(
        r"""url\(\s*(['"]?)(.*?)\1\s*\)""", text, re.I | re.S)]


def sitemap_urls(filename):
    tree = ET.parse(filename)
    if tree.getroot().tag != NS + "urlset":
        raise ValueError("Expected a sitemap urlset")
    return [el.text or "" for el in tree.findall(f"{NS}url/{NS}loc")]


def audit(root, previous_sitemap=None):
    problems = []
    files = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()
             and not any(part.startswith(".") for part in p.relative_to(root).parts)}
    pages = {f: Page((root / f).read_text(encoding="utf-8"))
             for f in files if f.endswith(".html")}
    checked = set()

    def target(url):
        p = urlsplit(url)
        if p.hostname not in HOSTS or p.scheme not in {"http", "https"}:
            return None
        path = unquote(p.path).lstrip("/")
        if not path or p.path.endswith("/"):
            return path + "index.html"
        if path in files:
            return path
        if path + "/index.html" in files:
            return path + "/index.html"
        return path

    def check_link(value, base, source):
        url = urljoin(base, value)
        p = urlsplit(url)
        if p.hostname not in HOSTS or p.scheme not in {"http", "https"}:
            return
        if p.path == "/atlas" or any(p.path.startswith(prefix) for prefix in OTHER_PROJECTS):
            return
        checked.add((p.path, p.fragment))
        f = target(url)
        if f not in files:
            problems.append(f"{source}: broken link or asset {value!r}")
        elif p.fragment and f in pages and unquote(p.fragment) not in pages[f].anchors:
            problems.append(f"{source}: missing anchor #{p.fragment} in {f}")

    redirects = {}
    for file, page in sorted(pages.items()):
        base = page_url(file)
        for link in page.links:
            check_link(link, base, file)
        if len(page.canonicals) > 1:
            problems.append(f"{file}: multiple canonical URLs")
        if page.refresh:
            if len(page.refresh) != 1 or not page.refresh[0]:
                problems.append(f"{file}: expected one immediate meta-refresh redirect")
                continue
            destination = urljoin(base, page.refresh[0])
            if target(destination) not in pages:
                problems.append(f"{file}: redirect target is not a published HTML page: {destination}")
                continue
            if page.canonicals != [destination] or destination != page_url(target(destination)):
                problems.append(f"{file}: redirect and canonical must point to the canonical destination")
            redirects[file] = destination
        elif page.canonicals and page.canonicals != [base]:
            problems.append(f"{file}: incorrect canonical, expected {base}")
    for file, destination in redirects.items():
        if target(destination) in redirects:
            problems.append(f"{file}: redirect chain or loop to {destination}")

    for file in sorted(files):
        if file.endswith(".css"):
            for link in css_links((root / file).read_text(encoding="utf-8")):
                check_link(link, ORIGIN + "/" + file, file)

    urls = sitemap_urls(root / "sitemap.xml")
    listed = set(urls)
    if len(listed) != len(urls):
        problems.append("sitemap.xml: duplicate URLs")
    for url in urls:
        f = target(url)
        if f not in pages:
            problems.append(f"sitemap.xml: missing published HTML page {url}")
        elif pages[f].canonicals != [url] or pages[f].noindex or pages[f].refresh or url != page_url(f):
            problems.append(f"sitemap.xml: URL is not an indexable canonical page: {url}")
    for f, page in pages.items():
        if page.canonicals == [page_url(f)] and not (page.noindex or page.refresh) and page_url(f) not in listed:
            problems.append(f"sitemap.xml: missing canonical public page {page_url(f)}")

    for old, new in LEGACY.items():
        if redirects.get(target(ORIGIN + old)) != ORIGIN + new:
            problems.append(f"legacy route {old} must redirect to {new}")

    if previous_sitemap:
        for old in set(sitemap_urls(previous_sitemap)) - listed:
            f = target(old)
            if f in redirects or (f in pages and pages[f].noindex):
                continue
            problems.append(f"previously advertised URL {old} must retain a redirect or an explicit noindex page")

    robots = (root / "robots.txt").read_text(encoding="utf-8")
    if f"Sitemap: {ORIGIN}/sitemap.xml" not in robots:
        problems.append("robots.txt: missing canonical sitemap reference")
    if not pages.get("404.html") or not pages["404.html"].noindex or pages["404.html"].refresh:
        problems.append("404.html: must remain a genuine unindexed error page, not a blanket redirect")
    return problems, (len(pages), len(checked), len(urls), len(redirects))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--previous-sitemap", type=Path)
    args = parser.parse_args()
    errors, counts = audit(args.root, args.previous_sitemap)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("Checked %d HTML files, %d link/anchor targets, %d sitemap URLs, %d redirects." % counts)
    return 0


if __name__ == "__main__":
    sys.exit(main())
