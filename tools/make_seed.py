"""Writes data/initial_data.json from the researched content below.
Run again only if you edit the content here:  python tools/make_seed.py
"""
import json
from pathlib import Path

ACCESSED = "2026-12-14"

# key: (title, publisher, url)
SOURCES = {
 "unesco": ("Fort and Shalamar Gardens in Lahore", "UNESCO World Heritage Centre", "https://whc.unesco.org/en/list/171%2F"),
 "akdn": ("Walled City of Lahore conservation", "Aga Khan Development Network", "https://the.akdn/en/where-we-work/south-asia/pakistan/walled-city-of-lahore-conservation-pakistan"),
 "auqaf": ("Wazir Khan Mosque", "Auqaf Department, Government of the Punjab", "https://auqaf.punjab.gov.pk/wazir-khan"),
 "museum": ("History of Lahore Museum", "Lahore Museum, Government of the Punjab", "https://lahoremuseum.punjab.gov.pk/node/21"),
 "wmf": ("Jahangir's Tomb", "World Monuments Fund", "https://www.wmf.org/node/17748"),
 "dawn_chau": ("AROUND TOWN: Remains of another day", "Dawn", "https://www.dawn.com/news/885337"),
 "dawn_part": ("Murder, rape and shattered families: 1947 Partition Archive effort underway", "Dawn (Associated Press story, 13 March 2015)", "https://dawn.com/news/1169309"),
 "tribune": ("The last voices of 1947 (Asif Mehmood, 16 August 2026)", "The Express Tribune", "https://tribune.com.pk/story/2624161/the-last-voices-of-1947"),
 "cap": ("Untold stories of Pakistan's Independence", "The Citizens Archive of Pakistan, on Google Arts & Culture", "https://artsandculture.google.com/story/2AURIClv42WwLA"),
 "w_time": ("Timeline of Lahore", "Wikipedia", "https://en.wikipedia.org/wiki/Timeline_of_Lahore"),
 "w_fort": ("Lahore Fort", "Wikipedia", "https://en.wikipedia.org/wiki/Lahore_Fort"),
 "w_badshahi": ("Badshahi Mosque", "Wikipedia", "https://en.wikipedia.org/wiki/Badshahi_Mosque"),
 "w_shalimar": ("Shalamar Gardens, Lahore", "Wikipedia", "https://en.wikipedia.org/wiki/Shalamar_Gardens,_Lahore"),
 "w_wazir": ("Wazir Khan Mosque", "Wikipedia", "https://en.wikipedia.org/wiki/Wazir_Khan_Mosque"),
 "w_delhi": ("Delhi Gate, Lahore", "Wikipedia", "https://en.wikipedia.org/wiki/Delhi_Gate,_Lahore"),
 "w_hammam": ("Shahi Hammam", "Wikipedia", "https://en.wikipedia.org/wiki/Shahi_Hammam"),
 "w_maryam": ("Begum Shahi Mosque", "Wikipedia", "https://en.wikipedia.org/wiki/Begum_Shahi_Mosque"),
 "w_museum": ("Lahore Museum", "Wikipedia", "https://en.wikipedia.org/wiki/Lahore_Museum"),
 "w_jahangir": ("Tomb of Jahangir", "Wikipedia", "https://en.wikipedia.org/wiki/Tomb_of_Jahangir"),
 "w_asif": ("Tomb of Asif Khan", "Wikipedia", "https://en.wikipedia.org/wiki/Tomb_of_Asif_Khan"),
 "w_chau": ("Chauburji", "Wikipedia", "https://en.wikipedia.org/wiki/Chauburji"),
 "w_minar": ("Minar-e-Pakistan", "Wikipedia", "https://en.wikipedia.org/wiki/Minar-e-Pakistan"),
}

PERIODS = [
 ("Early Lahore", "Before 1524", 1), ("Mughal Period", "1524 to the mid-18th century", 2),
 ("Sikh Period", "1765 to 1849", 3), ("British Colonial Period", "1849 to 1947", 4),
 ("Independence and Partition", "1940 to 1948", 5), ("Modern Lahore", "1948 to today", 6),
]
CATEGORIES = ["Fortification", "Mosque", "Garden", "Gateway", "Public Building", "Museum",
              "Tomb", "National Monument", "Partition Memory", "Broadcast Memory"]

def place(name, category, period, date, location, intro, background, architecture, significance, facts, notes, sources):
    return dict(name=name, category=category, period=period, construction_date=date, location=location,
                introduction=intro, background=background, architecture=architecture,
                significance=significance, facts=facts, notes=notes, sources=sources)

PLACES = [
 place("Lahore Fort", "Fortification", "Mughal Period", "Present fort begun 1566", "Northern edge of the Walled City",
  "A royal citadel holding 21 surviving monuments, listed by UNESCO as World Heritage.",
  "Earlier forts stood here; an 11th-century mud fort was destroyed by the Mongols in 1241. Foundations of the present fort were laid in 1566 under Emperor Akbar. Jahangir and Shah Jahan added palaces and pavilions, and Aurangzeb built the Alamgiri Gate in 1674.",
  "Brick walls, white marble, mirror work, frescoes and glazed tile. Highlights include the Sheesh Mahal (1631-32), Naulakha Pavilion (1633) and the long tiled Picture Wall.",
  "With Shalamar Gardens it was inscribed on the World Heritage List in 1981 as a testimony to Mughal civilisation.",
  "The Picture Wall is about 442 metres long.\nAlamgiri Gate faces the Badshahi Mosque across Hazuri Bagh.",
  "", [("unesco","The fort has 21 surviving monuments and was inscribed in 1981."),("w_fort","Foundations laid in 1566; Alamgiri Gate built in 1674."),("akdn","Picture Wall is about 442 m long and 15 m high.")]),
 place("Badshahi Mosque", "Mosque", "Mughal Period", "1671 to 1673/74", "Opposite Lahore Fort, across Hazuri Bagh",
  "Aurangzeb's great congregational mosque and one of Lahore's best-known landmarks.",
  "Commissioned by Emperor Aurangzeb in 1671 and opened in 1673/74. Sikh forces used the courtyard for stables and the cells as quarters. The British used it as a garrison and returned it to worship in the 1850s. A major restoration ran from 1939 to 1960.",
  "Red sandstone with white marble inlay, three marble domes, eight minarets and a vast courtyard.",
  "It was the largest mosque built in the Mughal era.",
  "The courtyard can hold about 100,000 worshippers.\nEach of the taller minarets is about 60 metres high.",
  "", [("w_badshahi","Commissioned in 1671, opened 1673/74; restored 1939-1960."),("w_time","Listed among major Mughal buildings of 1632-1673.")]),
 place("Shalimar Gardens", "Garden", "Mughal Period", "1641 to 1642", "Baghbanpura, about 7 km from Lahore Fort",
  "A Mughal water garden laid out on three terraces.",
  "Work began in June 1641 under Shah Jahan and took about seventeen months. Ali Mardan Khan oversaw much of the work, including a canal that brought water to the site.",
  "Three descending terraces with fountains, cascades and pavilions covering about 16 hectares.",
  "Inscribed with Lahore Fort as World Heritage in 1981. It was on the List of World Heritage in Danger from 2000 to 2012.",
  "Two of the three historic hydraulic works were destroyed in 1999 during road widening.\nThe middle terrace has the most elaborate waterworks.",
  "Fountain count: one reference gives 414 fountains, but its terrace figures add up to 410.",
  [("unesco","16-hectare garden on three terraces; danger listing 2000-2012."),("w_shalimar","Construction began 6 June 1641 and finished in 1642.")]),
 place("Wazir Khan Mosque", "Mosque", "Mughal Period", "Begun 1634/35, completed 1641", "Shahi Guzargah, Walled City, near Delhi Gate",
  "A Walled City mosque celebrated for its tile work and frescoes.",
  "Commissioned under Shah Jahan by Ilam-ud-din Ansari, known as Wazir Khan, a physician who became governor. Conservation has involved the Punjab government and the Aga Khan Trust for Culture.",
  "Punjabi kashi-kari tile mosaic, rich interior frescoes, five domes and four minarets about 33 metres high.",
  "One of the finest examples of Mughal decoration in Lahore. It was added to UNESCO's tentative list in 1993.",
  "The courtyard holds the grave of the Sufi saint Miran Badshah.\nThe courtyard is lined with 32 study cells.",
  "Start date: sources give 1634 or 1635.",
  [("auqaf","Commissioned by Wazir Khan; built around the tomb of Miran Badshah."),("akdn","Built 1634-35; northern facade conservation completed 2016."),("w_wazir","Completed 1641; UNESCO tentative list 1993.")]),
 place("Delhi Gate", "Gateway", "Mughal Period", "Mughal (Akbar's era); rebuilt in the 19th century", "Eastern side of the Walled City",
  "An eastern gateway to the Walled City, named because it faced the road to Delhi.",
  "It was a main entrance in Mughal times. The British damaged the city's walls and gates after 1857 and the gate was rebuilt. It was conserved in the 2010s.",
  "A vaulted brick gateway in its rebuilt British-period form.",
  "It is the start of the Shahi Guzargah (Royal Trail), which leads to the Shahi Hammam and Wazir Khan Mosque.",
  "Its doors were once closed every evening.\nAfter Partition the gate housed a girls' school.",
  "Date: one reference says the gates were built under Akbar 'in the mid-1600s', but Akbar died in 1605, so no exact year is given here.",
  [("w_delhi","Mughal origin, British-period rebuilding and later restoration."),("akdn","The Shahi Guzargah opens from Delhi Gate.")]),
 place("Shahi Hammam", "Public Building", "Mughal Period", "1634-35", "Just inside Delhi Gate",
  "A 17th-century Mughal public bathhouse.",
  "Built under Shah Jahan by Wazir Khan. Its income supported the Wazir Khan Mosque. It was conserved between 2013 and 2015 and opened as a museum in 2016.",
  "Dressing area, warm baths and hot baths, lit and ventilated through roof openings, with surviving frescoes and remains of under-floor heating.",
  "The conservation received a UNESCO Asia-Pacific Award of Merit in 2016.",
  "Excavation exposed drains and the water heating system.\nMen and women used the baths separately.",
  "Date: sources give 1634 or 1635.",
  [("akdn","Built 1634; conservation completed 2015; UNESCO Award of Merit 2016."),("w_hammam","Endowment for Wazir Khan Mosque; layout of the baths.")]),
 place("Masjid Mariyam Zamani", "Mosque", "Mughal Period", "1611 to 1614", "Walled City, near the eastern side of Lahore Fort",
  "Lahore's earliest dated Mughal-era mosque, also called Begum Shahi Mosque.",
  "Built in Jahangir's reign for his mother, Mariam-uz-Zamani. Under Ranjit Singh it was used as a gunpowder factory. The British returned it to Muslims in 1850.",
  "Brick and plaster, a five-bay prayer chamber with domes, and finely painted frescoes.",
  "Its prayer-hall layout anticipates later mosques such as Wazir Khan.",
  "It was nicknamed the Gunpowder Mosque.\nTwo of its three original gateways survive.",
  "", [("w_maryam","Built 1611-1614; Persian inscription dated 1614."),("w_fort","Foundation laid in 1611.")]),
 place("Lahore Museum", "Museum", "British Colonial Period", "Present building opened 1894", "The Mall (Shahrah-e-Quaid-e-Azam)",
  "Pakistan's largest museum.",
  "The collection began in the 19th century and moved to the present building in 1894. John Lockwood Kipling served as curator. The collection was divided between Pakistan and India after Partition.",
  "Indo-Saracenic building associated with Bhai Ram Singh and John Lockwood Kipling.",
  "It holds Gandharan art, Indus Valley material, coins, and Mughal, Sikh and colonial objects.",
  "The famous Fasting Buddha is displayed here.\nSadequain painted a large ceiling mural in the entrance hall.",
  "Founding date: the museum's own history traces a collection in Wazir Khan's Baradari from 1855; another reference gives 1865 as the founding year.",
  [("museum","Collection history and 1894 opening of the new building."),("w_museum","Founding, architects and collections.")]),
 place("Tomb of Jahangir", "Tomb", "Mughal Period", "Completed 1637", "Shahdara, across the River Ravi",
  "The mausoleum of Emperor Jahangir, who died in 1627.",
  "Built under his son Shah Jahan. The complex suffered damage and removal of materials during the Sikh period.",
  "A single-storey red sandstone tomb with marble inlay, four corner minarets about 30 metres high, set in a four-part Persian-style garden.",
  "One of the most important Mughal monuments in Lahore; highlighted by the 2022 World Monuments Watch.",
  "There is no central dome.\nA major flood affected the site in 1988.",
  "Stories that a dome or upper floor was removed are not supported by evidence, according to the reference used.",
  [("wmf","Jahangir died 1627; tomb completed 1637; 2022 World Monuments Watch."),("w_jahangir","Minarets, garden and Sikh-era damage.")]),
 place("Tomb of Asif Khan", "Tomb", "Mughal Period", "1641 to 1645", "Shahdara, beside the Tomb of Jahangir",
  "The tomb of Asif Khan, a powerful Mughal noble and brother of Empress Nur Jahan.",
  "Commissioned by Shah Jahan after Asif Khan died in 1641. Its marble and stone facing were stripped in the Sikh period.",
  "An octagonal brick tomb with a bulbous double dome, set in a Persian-style garden.",
  "Forms part of the Shahdara group of Mughal monuments.",
  "Each side of the octagon is about 11.7 metres.\nTraces of blue tile work survive.",
  "", [("w_asif","Built 1641-1645; octagonal plan; later stripping of marble.")]),
 place("Chauburji", "Gateway", "Mughal Period", "1646", "Multan Road",
  "A four-towered gateway that once led into a large Mughal garden.",
  "Completed in 1646 under Shah Jahan. The garden largely disappeared through later flooding. An earthquake brought down one minaret, and it was restored in the 1960s.",
  "Four minarets that widen towards the top, arched recesses and remains of blue and green tile work.",
  "A surviving reminder of Lahore's lost Mughal gardens; the Orange Line now passes nearby.",
  "Its name refers to its four towers.\nIn 2016 the Lahore High Court restricted metro construction near heritage sites.",
  "Disputes: the patron is often named as Princess Zeb-un-Nisa, but she was a child then, so some suggest Jahanara. The earthquake is dated 1843 by Dawn and 1846 by Wikipedia.",
  [("dawn_chau","Dated 1646; 1843 earthquake; restored about 1960."),("w_chau","Patron debate; 1846 earthquake; late-1960s restoration.")]),
 place("Minar-e-Pakistan", "National Monument", "Modern Lahore", "1960 to 1968", "Iqbal Park, beside the Walled City",
  "A national tower marking where the Lahore Resolution was passed in March 1940.",
  "The foundation stone was laid on 23 March 1960 and the tower was completed in 1968. Nasreddin Murat-Khan designed it.",
  "A tower about 70 metres high rising from a flower-like base on a star-shaped platform, built mainly of reinforced concrete with stone and marble.",
  "A national symbol of the movement for Pakistan.",
  "It was partly funded by an extra tax on cinema and horse-race tickets.\nThe base suggests opening petals.",
  "", [("w_minar","Design, dates, height and purpose.")]),
]

def event(period, label, year, certainty, title, description, source):
    return dict(period=period, date_label=label, sort_year=year, certainty=certainty,
                title=title, description=description, source=source)

EVENTS = [
 event("Early Lahore","664 or 682 CE",664,"Disputed","Early recorded siege","A siege by forces under Muhallab ibn Abi Sufra is recorded with two possible dates. Lahore's earlier origins are uncertain.","w_time"),
 event("Early Lahore","1022",1022,"Approximate","Ghaznavid conquest","Mahmud of Ghazni removed the local Hindu rulers.","w_time"),
 event("Early Lahore","1241",1241,"Documented","Mongol sack","Mongol forces sacked the city and destroyed its fort.","w_time"),
 event("Mughal Period","1524",1524,"Documented","Babur takes Lahore","Babur gained control, opening the Mughal era.","w_time"),
 event("Mughal Period","1566",1566,"Documented","Akbar's fort","Foundations of the present Lahore Fort were laid.","w_fort"),
 event("Mughal Period","1584",1584,"Documented","A Mughal capital","Akbar moved the Mughal capital to Lahore.","w_time"),
 event("Mughal Period","1634 to 1642",1634,"Documented","Shah Jahan's building age","Wazir Khan Mosque, the Shahi Hammam and Shalimar Gardens were created.","w_shalimar"),
 event("Mughal Period","1673/74",1673,"Documented","Badshahi Mosque opens","Aurangzeb's great mosque was completed.","w_badshahi"),
 event("Mughal Period","1739",1739,"Documented","Nader Shah","Persian forces under Nader Shah captured the city.","w_time"),
 event("Sikh Period","1765",1765,"Documented","Bhangi Misl rule","Sikh leaders of the Bhangi Misl occupied Lahore.","w_time"),
 event("Sikh Period","1799",1799,"Documented","Ranjit Singh's capital","Ranjit Singh took Lahore and made it his capital.","w_time"),
 event("British Colonial Period","1849",1849,"Documented","British annexation","The East India Company took over the Punjab.","w_time"),
 event("British Colonial Period","1864",1864,"Documented","Government College","Government College Lahore was founded.","w_time"),
 event("British Colonial Period","1894",1894,"Documented","Museum on The Mall","The present Lahore Museum building opened.","museum"),
 event("Independence and Partition","23 March 1940",1940,"Documented","Lahore Resolution","The All-India Muslim League met in Lahore and adopted the resolution.","w_minar"),
 event("Independence and Partition","1947",1947,"Documented","Independence and Partition","Lahore became part of Pakistan amid violence and mass migration.","w_time"),
 event("Modern Lahore","1955",1955,"Documented","Capital of West Pakistan","Lahore became capital of the West Pakistan province.","w_time"),
 event("Modern Lahore","1968",1968,"Documented","Minar-e-Pakistan completed","The national tower was completed.","w_minar"),
 event("Modern Lahore","1974",1974,"Documented","Islamic Summit","Lahore hosted the Islamic Summit Conference.","w_time"),
 event("Modern Lahore","1981",1981,"Documented","World Heritage","The Fort and Shalamar Gardens were inscribed by UNESCO.","unesco"),
]

def story(title, narrator, category, period, location, recorded, summary, source):
    return dict(title=title, narrator=narrator, kind="First-person account (summarised)", category=category,
                period=period, location=location, recorded_date=recorded, story=summary, source=source)

NOT_STATED = "Interview date not stated"
STORIES = [
 story("Convoys on the road to Lahore","Maqsoodan Begum","Partition Memory","Independence and Partition","Journey to Lahore",NOT_STATED,
  "Summary of a published newspaper account. Aged 91 when reported, she described riots in which Muslim homes were burned. Her father, who owned trucks, loaded the children and belongings and set out. Convoys were attacked and looted on the way, but the family reached Lahore.","tribune"),
 story("A new home near Nisbat Road","Raisa Begum","Partition Memory","Independence and Partition","Nisbat Road area",NOT_STATED,
  "Summary of a published newspaper account. Originally from Delhi, she said an uncle went ahead to Lahore, found a house near Nisbat Road and brought the family over. She remembered attacks on convoys, and also people who helped Muslim families reach safety.","tribune"),
 story("From the camps to the border villages","Sher Muhammad","Partition Memory","Independence and Partition","Lahore refugee camps",NOT_STATED,
  "Summary of a published newspaper account. About ten or eleven in 1947, he remembered children chanting slogans, then attacks, convoys by train and bullock cart, and cholera. After weeks in Lahore's refugee camps, his elders were allotted land in the border areas.","tribune"),
 story("The journey on foot and by cart","Roshan Din","Partition Memory","Independence and Partition","Wagah border",NOT_STATED,
  "Summary of a published newspaper account. His family travelled to Pakistan on foot and by bullock cart. He lost an uncle on the way and his father soon after arriving. He tells young people these memories so they understand the human cost.","tribune"),
 story("Leaving Amritsar for Lahore","Khawaja Muhammad Zakariya","Partition Memory","Independence and Partition","Lahore","Interviewed for The 1947 Partition Archive; reported 2015",
  "Summary of a news report. A retired professor of Urdu literature at Punjab University, he recalled his father warning the family to leave their Amritsar neighbourhood before violence reached it. They later travelled to Lahore on crowded trains.","dawn_part"),
 story("The midnight announcement on Radio Lahore","Agha Salman Baqir","Broadcast Memory","Independence and Partition","Radio Lahore",NOT_STATED,
  "Family memory, summarised from an archive exhibit. The writer and poet described the role of his father, Agha Mohammad Baqir, in the Radio Lahore midnight broadcast of 14 August 1947 announcing independence.","cap"),
]

data = {
 "accessed": ACCESSED,
 "sources": [dict(key=k, title=t, publisher=p, url=u) for k,(t,p,u) in SOURCES.items()],
 "periods": [dict(name=n, date_range=r, sort_order=o) for n,r,o in PERIODS],
 "categories": CATEGORIES, "places": PLACES, "events": EVENTS, "stories": STORIES,
}
out = Path(__file__).resolve().parent.parent / "data" / "initial_data.json"
out.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"Wrote {len(PLACES)} places, {len(EVENTS)} events, {len(STORIES)} stories, {len(SOURCES)} sources")
