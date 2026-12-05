#!/usr/bin/env python3

from datetime import datetime
import requests
from feedgen.feed import FeedGenerator
from bs4 import BeautifulSoup
from urllib.parse import urljoin

BASEURL = "https://www.comune.santhia.vc.it/"
PODCASTPAGE = BASEURL + "registrazioni?RTipo=24"
PODCASTNAME = "audio_cc_santhia.xml"
GITHUBBASE = "https://raw.githubusercontent.com/musuruan/cc_santhia/main/"
PODCASTURL =  GITHUBBASE + PODCASTNAME
LOGOURL = GITHUBBASE + "logo.jpg"

def main():
    fg = FeedGenerator()
    fg.title("Registrazioni Consiglio Comunale Santhià")
    fg.description("Podcast non ufficiale con le registrazioni audio del Consiglio Comunale di Santhià")
    fg.logo(LOGOURL)
    fg.link(href=PODCASTPAGE, rel="alternate")
    fg.language("it")
    fg.load_extension("podcast")
    # https://podcasters.apple.com/support/1691-apple-podcasts-categories
    fg.podcast.itunes_category("News", "Politics")

    html_text = requests.get(PODCASTPAGE).text
    soup = BeautifulSoup(html_text, "html.parser")
    
    cards = soup.find("div", id="ctl00_ContentPlaceHolder1_ctl00_SiscomRegistrazioni1_Panel1").find_all("div", class_="card-body")
    for card in reversed(cards):
        link = card.find("a")
        url = urljoin(PODCASTPAGE, link["href"])
        print(url)
        
        date = card.find("span", class_="data u-grey-light").text
        dt = datetime.strptime(date + " 21:00:00 +0100", "%d/%m/%Y %H:%M:%S %z")

        # parse mp3 page
        html_text = requests.get(url).text
        soup = BeautifulSoup(html_text, "html.parser")

        panel = soup.find("div", id="ctl00_ContentPlaceHolder1_ctl00_SiscomDettaglioRegistrazioni1_Panel1")
        allegati = panel.find("span", id="documentiAllegati") or panel.find("span", id="Collegamenti")
        if allegati is None:
            continue

        # Trova tutti i link che sono dopo la scritta "Documenti allegati"
        following_links = set(allegati.find_all_next("a", href=True))
        # ma che sono anche nel panel
        recs = [a for a in panel.find_all("a", href=True) if a in following_links]

        # Ci possono essere più registrazioni per consiglio comunale
        for rec in recs:
            if rec is not None:
                fe = fg.add_entry()
                mp3 = urljoin(url, rec["href"])
                title = rec.text
                fe.id(mp3)
                fe.title(title)
                fe.description(title)
                fe.published(dt)
                fe.enclosure(mp3, 0, "audio/mpeg")

    fg.rss_file(PODCASTNAME, pretty=True)

if __name__ == "__main__":
    main()

