from urllib.parse import urljoin


# Приводит полученные ссылки к нормальному виду и добавляет в очередь.
#def normalise_url(crd_or_pgn, base_url, visited, queue):
 #   for a in crd_or_pgn:
  #      href = (a.get("href") or "").strip()
   #     full_url = urljoin(base_url, href)
    #    if full_url not in visited:
     #       queue.append(full_url)
            
def normalise_url(tags, base_url):
    urls = []
    for a in tags:
        href = (a.get("href") or "").strip()
        if href:
            urls.append(urljoin(base_url, href))
    return urls