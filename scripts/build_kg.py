# -*- coding: utf-8 -*-
"""StoryPath AI - WP1.1 Heritage Data Collection (v0.1)
Builds a provenance-tracked heritage knowledge graph for two case-study precincts:
Chinatown and Kampong Gelam (Singapore).

Edge provenance levels:
  source      - relationship stated in an authoritative source (source_ids given)
  derived     - produced by a documented rule over source-stated attributes (rule given)
  background  - domain knowledge not yet verified against a cited source (needs check)
"""
import csv, json, re
from collections import defaultdict, Counter
import networkx as nx

OUT = "../data"

# ---------------------------------------------------------------- SOURCES
SOURCES = [
 ("S01","NHB - List of National Monuments (PDF, 77 monuments)","https://www.nhb.gov.sg/api/media/16f8290d-c3c8-42e6-add7-04cc09760078","NHB","official list"),
 ("S02","Roots.sg - Chinatown Clans & Associations Trail","https://www.roots.gov.sg/en/places/places-landing/trails/chinatown-clans-associations-trail","NHB/Roots","trail"),
 ("S03","URA/SFCCA - Chinatown Clans & Associations Trail brochure (PDF)","https://www.roots.gov.sg/-/media/Roots/Files/ura-chinatown-clans-and-associations-trail/uracombinedchinatowntrail19_-brochure.pdf","URA/SFCCA via Roots","trail brochure"),
 ("S04","NHB - Kampong Glam Heritage Trail brochure (2012, PDF)","https://www.nhb.gov.sg/~/media/nhb/files/places/trails/kampong%20glam/kgglamtrail.pdf","NHB","trail brochure"),
 ("S05","Roots.sg - Kampong Glam Heritage Trail","https://www.roots.gov.sg/places/places-landing/trails/kampong-glam-heritage-trail","NHB/Roots","trail"),
 ("S06","Roots.sg - Kampong Gelam Citizen Engagement Project (Mapping of Heritage Businesses)","https://www.roots.gov.sg/places/places-landing/trails/kampong-gelam-citizen-engagement-project","NHB/Roots","community documentation"),
 ("S07","URA press release (26 Nov 2022) - 451 heritage businesses mapped in Kampong Gelam","https://www.ura.gov.sg/news/media/pr22-45/","URA/NHB","press release"),
 ("S08","Roots.sg - Intangible Cultural Heritage inventory","https://www.roots.gov.sg/ich-landing","NHB/Roots","ICH inventory"),
 ("S09","Roots.sg ICH - Chinese Opera","https://www.roots.gov.sg/ich-landing/ich/chinese-opera","NHB/Roots","ICH inventory"),
 ("S10","Roots.sg ICH - Making and Wearing of Songkok","https://www.roots.gov.sg/ich-landing/ich/making-and-wearing-of-songkok","NHB/Roots","ICH inventory"),
 ("S11","Roots.sg ICH - Hawker Culture","https://www.roots.gov.sg/ich-landing/ich/hawker-culture","NHB/Roots","ICH inventory"),
 ("S12","URA - Chinatown Kreta Ayer Conservation Area","https://www.ura.gov.sg/conservation/find-a-building/conservation-portal/ktay/","URA","conservation portal"),
 ("S13","URA - Chinatown Bukit Pasoh Conservation Area","https://www.ura.gov.sg/conservation/find-a-building/conservation-portal/bkps/","URA","conservation portal"),
 ("S14","NParks - Pioneers Trail: Ann Siang Hill Park & Telok Ayer Green (PDF)","https://www.nparks.gov.sg/-/media/nparks-real-content/gardens-parks-and-nature/diy-walk/diy-walk-pdf-files/pioneers-trail-ann-siang-hill-park-and-telok-ayer-green.pdf","NParks","trail brochure"),
 ("S15","STB - Explore Chinatown walking guide (PDF)","https://Visitsingapore.com/content/dam/desktop/global/walking-tour/culture-tour/english-project-explore-chinatown-guide-digital.pdf","STB","visitor guide"),
 ("S16","NHB MUSE SG Vol.12 Issue 1 - 'Kreta Ayer: A Cantonese Past'","https://www.roots.gov.sg/-/media/Roots/Images/resources/muse/issues/010719_muse-magazine_vol12_issue1.pdf","NHB","magazine"),
 ("S17","URA (Google Arts & Culture) - The Story of Telok Ayer","https://artsandculture.google.com/exhibit/the-story-of-telok-ayer- /xQJStNxuAmOVJQ","URA","online exhibit"),
 ("S18","Roots.sg - National Monuments","https://roots.gov.sg/nhb/monuments","NHB/Roots","official list"),
 ("S19","Roots.sg - Street Corner Heritage Galleries: Kampong Gelam","https://www.roots.gov.sg/stories-landing/stories/street-corner-heritage-galleries-kampong-gelam","NHB/Roots","story"),
 ("S20","Roots.sg - Dichetak Oleh: A Walk Through Kampong Gelam","https://www.roots.gov.sg/stories-landing/stories/dichetak-oleh-a-walk-through-kampong-gelam/story","NHB/Roots","story"),
]

# ---------------------------------------------------------------- NODES
# (id, label, type, subtype, heritage_class, precinct, address, year_start, year_end, description, sources)
N = []
def node(i, label, t, sub="", hc="tangible", prec="", addr="", y0="", y1="", desc="", src=""):
    N.append(dict(id=i, label=label, type=t, subtype=sub, heritage_class=hc, precinct=prec,
                  address=addr, year_start=y0, year_end=y1, description=desc, sources=src))

CT, KG = "Chinatown", "Kampong Gelam"
# Precincts & sub-districts
node("PR_CT","Chinatown","Precinct","historic district","tangible",CT,desc="Largest conserved historic district; earliest Chinese settlement south of the Singapore River (from 1820s).",src="S02;S12")
node("PR_KG","Kampong Gelam","Precinct","historic district","tangible",KG,desc="Historic Malay-Muslim quarter and former royal seat; home to Malay, Javanese, Sumatran, Baweanese, Banjarese, Arab, Chinese and Indian communities.",src="S05")
node("SD_TA","Telok Ayer","SubDistrict","conservation area","tangible",CT,y0=1820,desc="'Water bay' in Malay; developed from the 1820s on the former shoreline.",src="S12;S14")
node("SD_KA","Kreta Ayer","SubDistrict","conservation area","tangible",CT,y0=1830,desc="'Water cart' in Malay (Niu Che Shui / Gu Chia Chwi); developed from the 1830s; strong Cantonese links.",src="S12;S16;S17")
node("SD_TP","Tanjong Pagar","SubDistrict","conservation area","tangible",CT,y0=1885,desc="Developed in the late 1880s.",src="S12")
node("SD_BP","Bukit Pasoh","SubDistrict","conservation area","tangible",CT,y0=1920,desc="'Pasoh' = pot in Malay; developed early 1920s; conservation status 7 Jul 1989; clan-association street.",src="S12;S13;S15")

# Streets
streets_ct = {"ST_TELOKAYER":"Telok Ayer Street","ST_AMOY":"Amoy Street","ST_BUKITPASOH":"Bukit Pasoh Road","ST_TEOHONG":"Teo Hong Road",
              "ST_NEWBRIDGE":"New Bridge Road","ST_EUTONGSEN":"Eu Tong Sen Street","ST_NEIL":"Neil Road","ST_MAXWELL":"Maxwell Road",
              "ST_PHILIP":"Philip Street","ST_SOUTHBRIDGE":"South Bridge Road","ST_ANNSIANG":"Ann Siang Road","ST_KRETAAYER":"Kreta Ayer Road"}
streets_kg = {"ST_SULTANGATE":"Sultan Gate","ST_BUSSORAH":"Bussorah Street","ST_ARAB":"Arab Street","ST_KANDAHAR":"Kandahar Street",
              "ST_NORTHBRIDGE":"North Bridge Road","ST_JALANSULTAN":"Jalan Sultan","ST_BEACH":"Beach Road","ST_BAGHDAD":"Baghdad Street",
              "ST_MUSCAT":"Muscat Street","ST_ALIWAL":"Aliwal Street","ST_PAHANG":"Pahang Street","ST_CLYDE":"Clyde Street"}
for k,v in streets_ct.items(): node(k,v,"Street","street","tangible",CT,src="S03")
for k,v in streets_kg.items(): node(k,v,"Street","street","tangible",KG,src="S04")

# Historical place names (toponymic heritage)
node("HN_KAJI","Kampong Kaji (Pilgrim Village)","HistoricalPlaceName","former kampong","intangible",KG,desc="Pilgrim lodging area on Bussorah Street near Masjid Sultan.",src="S04;S05")
node("HN_TEMBAGA","Kampong Tembaga (Copper Village)","HistoricalPlaceName","former kampong","intangible",KG,desc="Coppersmith area on Bussorah Street nearer Beach Road.",src="S04;S05")
node("HN_INTAN","Kampong Intan","HistoricalPlaceName","former kampong","intangible",KG,desc="Diamond traders' area on Baghdad Street.",src="S04")
node("HN_JAWA","Kampong Jawa / 'Jawa Koi'","HistoricalPlaceName","former kampong","intangible",KG,desc="Arab Street was once largely Javanese; called Jawa Koi (Java Street) by the Chinese.",src="S04;S05")
node("HN_BALI","Kampong Bali","HistoricalPlaceName","former kampong","intangible",KG,desc="Javanese settlement around Bali Lane/Ophir Road; later Chinese coolie lodgings; demolished.",src="S04")
node("HN_DALAM","Kampong Dalam","HistoricalPlaceName","former kampong","intangible",KG,addr="Pahang Street",desc="Area reserved for masons and blacksmiths.",src="S04")
node("HN_MALINTANG","Jalan Malintang","HistoricalPlaceName","former street name","intangible",KG,desc="Original name of Jalan Sultan.",src="S04")
node("HN_SULTANRD","Sultan Road","HistoricalPlaceName","former street name","intangible",KG,y1=1910,desc="Name of Bussorah Street until 1910.",src="S04")
node("HN_NIUCHESHUI","Niu Che Shui / Gu Chia Chwi (bullock water-cart)","HistoricalPlaceName","vernacular name","intangible",CT,desc="Chinese vernacular names for Chinatown's commercial heart, after ox-drawn water carts.",src="S17;S12")

# --- Chinatown places (sites)
P = [
 ("CT_YHCT","Yueh Hai Ching Temple","religious site","30B Philip Street","ST_PHILIP",1852,"","Teochew temple honouring early Teochew pioneers; NM 1996.","S01;S02;S03"),
 ("CT_FTC","Fuk Tak Chi (former museum)","religious site","76 Telok Ayer Street","ST_TELOKAYER",1824,"","Reputedly Singapore's first Chinese temple, begun 1824 as a shrine by Hakka and Cantonese immigrants.","S02;S03"),
 ("CT_YFFK","Ying Fo Fui Kun","clan association","98 Telok Ayer Street","ST_TELOKAYER",1822,"","Hakka association of the five Jiaying districts; one of the oldest associations.","S02;S03"),
 ("CT_ECHK","Eng Choon Hway Kuan","clan association","105 Amoy Street","ST_AMOY",1867,"","Clan association founded 1867, one of Singapore's largest.","S02;S03"),
 ("CT_NAGORE","Nagore Dargah (Indian Muslim Heritage Centre)","religious site","140 Telok Ayer Street","ST_TELOKAYER",1828,1830,"Shrine built by the Chulia community in memory of a south-Indian Muslim saint of Nagore; NM 1974.","S01;S02;S03"),
 ("CT_SEE","Nanyang See's Clan Association","clan association","125 Telok Ayer Street","ST_TELOKAYER",1947,"","Association of See clansmen who settled after WWII.","S02;S03"),
 ("CT_THK","Thian Hock Keng","religious site","158 Telok Ayer Street","ST_TELOKAYER",1839,1842,"Hokkien temple; NM 1973.","S01;S02;S03"),
 ("CT_SHHK","Singapore Hokkien Huay Kuan","clan association","137 Telok Ayer Street","ST_TELOKAYER",1840,"","Hokkien association promoting education, welfare, language and culture.","S02;S03"),
 ("CT_TACMC","Telok Ayer Chinese Methodist Church","religious site","235 Telok Ayer Street","ST_TELOKAYER",1924,1925,"First church exclusively for the Chinese Methodist community; NM 1989.","S01;S02;S03"),
 ("CT_TRAFFIC","Former Traffic Police Building","civic building","28 Maxwell Road","ST_MAXWELL",1928,"","Built 1928 as a police barrack.","S02;S03"),
 ("CT_JINRICK","Former Jinricksha Station","civic building","1 Neil Road","ST_NEIL",1903,"","Built 1903 as the administrative centre for rickshaws.","S02;S03"),
 ("CT_ENGTENG","Eng Teng Association","clan association","132 Neil Road","ST_NEIL",1918,"","Described as the earliest such association in Southeast Asia; Yongding clansmen.","S02;S03"),
 ("CT_YEE","Yee Clan Association","clan association","9 Bukit Pasoh Road","ST_BUKITPASOH",1929,"","Yee clansmen from Taishan, Xinhui, Kaiping and Enping.","S02;S03"),
 ("CT_CHUA","Sehnh Chua Burial Ground","burial ground","12 Bukit Pasoh Road","ST_BUKITPASOH",1866,"","Chua clan burial ground; land bought from colonial government in 1866.","S02;S03"),
 ("CT_KOH","Singapore Koh Clan Association","clan association","15 Bukit Pasoh Road","ST_BUKITPASOH",1948,"","Founded before WWII, revived after the war; registered 1948.","S02;S03"),
 ("CT_GAN","Singapore Gan Clan Association","clan association","18B-20B Bukit Pasoh Road","ST_BUKITPASOH",1966,"","Founded 1966 with roots to 1928.","S02;S03"),
 ("CT_TUNGON","Tung On Wui Kun","clan association","21 Bukit Pasoh Road","ST_BUKITPASOH",1870,"","Founded by clansmen from Dongguan and Bao'an.","S02;S03"),
 ("CT_CHINKANG","Singapore Chin Kang Huay Kuan","clan association","27/29 Bukit Pasoh Road","ST_BUKITPASOH",1918,"","Founded 1918 at Bukit Pasoh Road for clansmen's welfare and traditional culture.","S02;S03"),
 ("CT_EEHOE","Ee Hoe Hean Club","club","43 Bukit Pasoh Road","ST_BUKITPASOH",1895,"","One of Singapore's oldest millionaires' clubs; founded by Hokkien community leaders.","S02;S03"),
 ("CT_SIONGLENG","Siong Leng Musical Association","music association","2 & 4 Bukit Pasoh Road","ST_BUKITPASOH",1941,"","Musical association on Bukit Pasoh Road.","S03"),
 ("CT_HUILAI","Hui Lai Countrymen Association","clan association","23B Teo Hong Road","ST_TEOHONG",1947,"","Hui Lai is one of ten districts of Chaozhou (Teochew) prefecture.","S02;S03"),
 ("CT_AMOY","Singapore Amoy Association","clan association","19 Teo Hong Road","ST_TEOHONG",1938,"","Set up 1938 to support the war against Japan in Xiamen; registered 1939.","S02;S03"),
 ("CT_CHIA","Singapore Chia General Association","clan association","1 Teo Hong Road","ST_TEOHONG",1929,"","Set up 1929; office moved to Teo Hong Road in 1969.","S02;S03"),
 ("CT_KONGCHOW","Kong Chow Wui Koon","clan association","321 New Bridge Road","ST_NEWBRIDGE",1840,"","Xinhui clansmen (sources give 1839/1840); building 1924; hosts Cantonese opera.","S02;S03;S09"),
 ("CT_POONYUE","Poon Yue Association","clan association","281 New Bridge Road","ST_NEWBRIDGE",1879,"","Panyu district (Guangdong) Cantonese association.","S02;S03"),
 ("CT_ANNKWAY","Singapore Ann Kway Association","clan association","265C New Bridge Road","ST_NEWBRIDGE",1923,"","Anxi clansmen; proposed 1922, established 1923.","S02;S03"),
 ("CT_MAJESTIC","Former Majestic Theatre","theatre","80 Eu Tong Sen Street","ST_EUTONGSEN",1927,"","Built 1927 by Eu Tong Sen; popular venue for Cantonese opera.","S02;S03"),
 ("CT_THONGCHAI","Former Thong Chai Medical Institution","medical institution","50 Eu Tong Sen Street","ST_EUTONGSEN",1892,"","Singapore's first free traditional Chinese medical clinic for the poor; NM 1973.","S01;S02;S03"),
 ("CT_KWS","Kwong Wai Siew Li Si She Shut","clan association","25 Ann Siang Road","ST_ANNSIANG",1874,"","Li clansmen of Guangzhou, Huizhou and Zhaoqing; premises since 1954.","S03"),
 ("CT_HOKSAN","Singapore Hok San Association","clan association","21 Kreta Ayer Road","ST_KRETAAYER",1920,"","Heshan (Guangdong) clansmen.","S03"),
 ("CT_SRIMARIAMMAN","Sri Mariamman Temple","religious site","South Bridge Road","ST_SOUTHBRIDGE",1827,"","Singapore's oldest Hindu temple; founded 1827 by Narayana Pillay; rebuilt 1843; NM 1973.","S01;S15;S18"),
 ("CT_JAMAE","Jamae (Chulia) Mosque","religious site","South Bridge Road","ST_SOUTHBRIDGE",1830,1835,"Mosque of the Chulia community; rebuilt 1830-1835; NM 1974.","S01;S15;S18"),
 ("CT_ALABRAR","Al-Abrar Mosque","religious site","Telok Ayer Street","ST_TELOKAYER",1850,1855,"Mosque near Telok Ayer Green; NM 1974.","S01;S14"),
 ("CT_TAGREEN","Telok Ayer Green","park","Telok Ayer Street","ST_TELOKAYER","","","Park flanked by Thian Hock Keng and Nagore Dargah.","S14"),
 ("CT_KAPT","Kreta Ayer People's Theatre","theatre","Kreta Ayer","", "","","Theatre where Chinese opera was staged.","S09"),
 ("CT_CCFC","Chinatown Complex Food Centre","hawker centre","Chinatown","", "","","Hawker centre cited in the Hawker Culture ICH entry.","S11"),
 ("CT_MAXWELL","Maxwell Food Centre","hawker centre","Maxwell Road","ST_MAXWELL","","","Hawker centre cited in the Hawker Culture ICH entry.","S11"),
 ("CT_CHC","Chinatown Heritage Centre","museum","Pagoda Street","", "","","Museum recreating 1950s shophouse tenant interiors.","S15"),
]
NM = {"CT_YHCT":"1996-06-28","CT_NAGORE":"1974-11-19","CT_THK":"1973-06-28","CT_TACMC":"1989-03-23","CT_THONGCHAI":"1973-06-28",
      "CT_SRIMARIAMMAN":"1973-06-28","CT_JAMAE":"1974-11-19","CT_ALABRAR":"1974-11-19",
      "KG_ISTANA":"2015-08-07","KG_SULTAN":"1975-03-08","KG_HAJJAH":"1973-06-28"}
for i,l,s,a,st,y0,y1,d,src in P:
    node(i,l,"Place",s,"tangible",CT,a,y0,y1,d,src)

# --- Kampong Gelam places
Q = [
 ("KG_ISTANA","Istana Kampong Gelam / Malay Heritage Centre","palace / museum","85 Sultan Gate","ST_SULTANGATE",1840,"","Former residence of Malay royalty; current building commissioned by Tunku Ali c.1840; Malay Heritage Centre since 2005; NM 2015.","S01;S04"),
 ("KG_GEDUNG","Gedung Kuning","residence","73 Sultan Gate","ST_SULTANGATE","","","Wood-and-brick residence; bought by Haji Yusoff 1912; acquired by government 1999.","S04"),
 ("KG_PONDOK","Former Pondok Java","lodging house (lost)","Sultan Gate","ST_SULTANGATE","",2003,"Javanese lodging house (rumah bujangan) and centre of Javanese performing arts; demolished 2003.","S04;S05"),
 ("KG_KANDAHAR","Kandahar Street shophouses (Nos. 18, 44-54)","shophouse row","Kandahar Street","ST_KANDAHAR",1900,"","Late Shophouse Style (c.1900-1940) and Art Deco (c.1930-1960) shophouses.","S04"),
 ("KG_780NBR","780 North Bridge Road shophouse","shophouse","780 North Bridge Road","ST_NORTHBRIDGE","","","Early Shophouse Style (typical 1840-1900).","S04"),
 ("KG_KOTARAJA","Kota Raja Community Centre","community centre","Pahang Street","ST_PAHANG",1963,"","Opened 1963 on the former Kampong Dalam football field.","S04"),
 ("KG_CHONGCHENG","Former Chong Cheng & Chong Pun Schools","school (former)","30-32 Aliwal Street","ST_ALIWAL",1938,1984,"Chinese schools (founded 1903 / 1910s) here from 1938; closed 1982/1984; Art Deco building conserved 2011.","S04"),
 ("KG_TIMBER","Singapore Timber Association","trade association","341B Beach Road","ST_BEACH",2001,"","Traces lineage to sawmill and timber exporter associations.","S04"),
 ("KG_MADRASAH","Madrasah Alsagoff Al-Arabiah","school","111 Jalan Sultan","ST_JALANSULTAN",1913,"","Oldest surviving madrasah in Singapore; founded by Syed Mohamed bin Ahmed Alsagoff; opened 1913.","S04"),
 ("KG_AHMADIAH","Al-Ahmadiah Press (site)","printing press","101 Jalan Sultan","ST_JALANSULTAN",1920,"","Malay printing press established 1920.","S04;S20"),
 ("KG_ISLAMICREST","Islamic Restaurant","restaurant","745 North Bridge Road","ST_NORTHBRIDGE","","","Started by M. Abdul Rahiman (from Madras, 1900); known for nasi biryani.","S04"),
 ("KG_CLYDE","Former Clyde Terrace Market","market (lost)","Beach Road / Rochor Road","ST_BEACH",1872,1983,"Market built 1872, demolished 1983.","S04"),
 ("KG_BAHRU","Former Masjid Bahru","mosque (lost)","Jeddah Street","", 1870,"","Mosque built in the 1870s, demolished in the 1980s.","S04"),
 ("KG_SULTAN","Masjid Sultan","religious site","3 Muscat Street","ST_MUSCAT",1924,1928,"First mosque on site 1824-1826; present building designed by Denis Santry, 1924-1928; NM 1975.","S01;S04"),
 ("KG_HAJJAH","Masjid Hajjah Fatimah","religious site","4001 Beach Road","ST_BEACH",1845,1846,"Built on the residence site of Hajjah Fatimah; minaret nicknamed 'Leaning Tower of Singapore'; NM 1973.","S01;S04"),
 ("KG_STJOHN","St John Ambulance HQ","civic building","420 Beach Road","ST_BEACH",1960,"","Opened 23 July 1960.","S04"),
 ("KG_GMC","Golden Mile Complex","modernist building","5001 Beach Road","ST_BEACH",1972,"","Opened 1972; early large mixed-use building; first step-terraced building in Singapore.","S04"),
 ("KG_GMFC","Golden Mile Food Centre","hawker centre","Beach Road","ST_BEACH",1975,"","Received Jalan Sultan street hawkers resettled in 1975.","S04"),
 ("KG_CAFELECAIRE","Cafe Le Caire","restaurant","39 Arab Street","ST_ARAB",2001,"","Opened 2001.","S04"),
 ("KG_ALJUNIED","Aljunied Brothers","shop","95 Arab Street","ST_ARAB",1966,"","Founded 1966.","S04"),
]
for i,l,s,a,st,y0,y1,d,src in Q:
    node(i,l,"Place",s,"tangible",KG,a,y0,y1,d,src)

# --- Kampong Gelam heritage businesses (Citizen Engagement Project list, S06); details from S04/S19 when available
BIZ_EXTRA = {
 "Warong Nasi Pariaman":("738 North Bridge Road",1948,"S04"),
 "Jamal Kazura Aromatics":("728 North Bridge Road",1933,"S04"),
 "V.S.S. Varusai Mohamed & Sons":("719 North Bridge Road",1935,"S04"),
 "Mesra Enterprises":("741 North Bridge Road",2002,"S04"),
 "Rumah Makan Minang":("18 & 48 Kandahar Street",1947,"S04"),
 "Sabar Menanti":("747 North Bridge Road",1947,"S04"),
 "Sin Hin Chuan Kee":("47 Clyde Street","","S19"),
}
BIZ = [("Aik Bee Textile Co.","textile"),("Bamadhaj Brothers","textile"),("Basharahil Bros Batik","batik"),("Batik Emporium","batik"),
 ("Bhai Sarbat","food & drink"),("Blanco Court Prawn Mee","food & drink"),("Bobby Fabrics","textile"),("C.P. Ghariwala","souvenirs/shawls"),
 ("Digvijay Sequins","trimmings"),("Frangipani Wellness Spa","wellness"),("Habib Crafts Pte Ltd","leather goods"),("Haji V Syed Abu Thahir Trading","trading"),
 ("Halijah Travels Pte Ltd","pilgrimage travel"),("Hjh Maimunah Restaurant and Catering","food & drink"),("Honly Company","marine accessories"),
 ("Jamal Kazura Aromatics","aromatics"),("Joe Fishing Tackle","fishing tackle"),("Kampong Glam Cafe","food & drink"),("Kebaya by Ratianah","kebaya"),
 ("KH Plastics","n/s"),("Kiah's Gallery","batik"),("Kin Soon Pte Ltd - House of Ribbons","trimmings"),("Leong Poh Kee Pte Ltd","timepieces"),
 ("Luk Lu Eating House","food & drink"),("Mahaco Impex","n/s"),("Mesra Enterprises","gemstones"),("Ming Sing Flowers","n/s"),
 ("Nan Hwa Chong Fish-Head Steamboat","food & drink"),("Osman Silk House","textile"),("Paramount Traders (S) Pte Ltd","textile"),
 ("Prince Coffee House","food & drink"),("Rishi Handicrafts","rattanware"),("Rumah Makan Minang","food & drink"),("Sabar Menanti","food & drink"),
 ("Sifr Aromatics","aromatics"),("Sin Hin Chuan Kee","sewing materials"),("Teng Joo Textiles","textile"),("Thahirah Kazura Pte Ltd","aromatics"),
 ("The Heritage Shop","n/s"),("Toko Aljunied","batik"),("Town Clinic","clinic"),("V.S.S. Varusai Mohamed & Sons","pilgrimage necessities"),
 ("Victory Restaurant","food & drink"),("Wardah Books","bookstore"),("Warong Nasi Pariaman","food & drink")]
def slug(s): return re.sub(r"[^A-Z0-9]+","_",s.upper()).strip("_")[:28]
BIZID = {}
for name,trade in BIZ:
    i = "BZ_"+slug(name); BIZID[name]=i
    a,y,s2 = BIZ_EXTRA.get(name,("","",""))
    src = "S06" + (";"+s2 if s2 else "")
    node(i,name,"HeritageBusiness",trade,"tangible",KG,a,y,"",f"Heritage business ({trade}).",src)

# --- Communities
C = [
 ("CM_HOKKIEN","Hokkien community","dialect group",CT,"S02;S03"),("CM_TEOCHEW","Teochew community","dialect group",CT,"S02;S03"),
 ("CM_CANTONESE","Cantonese community","dialect group",CT,"S03;S16"),("CM_HAKKA","Hakka community","dialect group",CT,"S02;S03"),
 ("CM_CHULIA","Chulia / Indian Muslim community","ethno-religious",CT,"S02;S03;S15"),("CM_HINDU","Indian Hindu community","ethno-religious",CT,"S15;S18"),
 ("CM_CHMETH","Chinese Methodist community","religious",CT,"S02"),
 ("CM_ROYAL","Malay royalty","social group",KG,"S04;S05"),("CM_JAVANESE","Javanese community","ethnic group",KG,"S04;S05"),
 ("CM_SUMATRAN","Sumatran (incl. Minangkabau) community","ethnic group",KG,"S05"),("CM_BAWEANESE","Baweanese community","ethnic group",KG,"S05"),
 ("CM_BANJARESE","Banjarese community","ethnic group",KG,"S05"),("CM_ARAB","Arab community","ethnic group",KG,"S05"),
 ("CM_KGCHINESE","Chinese community of Kampong Gelam","ethnic group",KG,"S04;S05"),("CM_KGINDIAN","Indian community of Kampong Gelam","ethnic group",KG,"S04;S05"),
]
for i,l,s,p,src in C: node(i,l,"Community",s,"intangible",p,src=src)

# --- Ancestral origin places (migration links)
O = [("OR_JIAYING","Jiaying (Meizhou), Guangdong"),("OR_XINHUI","Xinhui, Guangdong"),("OR_PANYU","Panyu, Guangdong"),("OR_DONGGUAN","Dongguan & Bao'an, Guangdong"),
     ("OR_HESHAN","Heshan, Guangdong"),("OR_ANXI","Anxi, Fujian"),("OR_XIAMEN","Xiamen (Amoy), Fujian"),("OR_YONGDING","Yongding, Fujian"),
     ("OR_CHAOZHOU","Chaozhou (Teochew) prefecture"),("OR_TAISHAN","Taishan/Kaiping/Enping, Guangdong"),("OR_GZ","Guangzhou/Huizhou/Zhaoqing, Guangdong"),
     ("OR_QUANZHOU","Quanzhou, Fujian"),("OR_NAGORE","Nagore, South India"),("OR_MADRAS","Madras, India"),("OR_MELAKA","Melaka")]
for i,l in O: node(i,l,"OriginPlace","ancestral origin","intangible")

# --- Persons
PE = [("PE_EUTONGSEN","Eu Tong Sen","builder of the Majestic Theatre (1927)","S02"),("PE_NPILLAY","Narayana Pillay","founder of Sri Mariamman Temple (1827)","S15"),
      ("PE_HFATIMAH","Hajjah Fatimah","wealthy Malay lady from Melaka; mosque built on her residence site","S04"),("PE_TUNKUALI","Tunku Ali","commissioned the current Istana building c.1840","S04"),
      ("PE_SANTRY","Denis Santry","architect of the present Masjid Sultan","S04"),("PE_ALSAGOFF","Syed Mohamed bin Ahmed Alsagoff","founder of Madrasah Alsagoff Al-Arabiah","S04"),
      ("PE_HAJIYUSOFF","Haji Yusoff","bought Gedung Kuning in 1912","S04"),("PE_ABDULRAHIMAN","M. Abdul Rahiman","founder of Islamic Restaurant; came from Madras in 1900","S04")]
for i,l,d,src in PE: node(i,l,"Person","historical figure","intangible",desc=d,src=src)

# --- Intangible heritage: NHB ICH inventory elements + documented practices/trades
ICH = [("ICH_OPERA","Chinese Opera","Performing Arts","S09"),("ICH_HAWKER","Hawker Culture","Food Heritage / Social Practices","S11"),
       ("ICH_SONGKOK","Making and Wearing of Songkok","Traditional Craftsmanship","S10"),("ICH_KEBAYA","Craft and Practices related to Kebaya","Traditional Craftsmanship","S08"),
       ("ICH_BAJU","Making and Wearing of Baju Kurung","Traditional Craftsmanship","S08"),("ICH_MALAYMUSIC","Traditional Malay Music","Performing Arts","S08"),
       ("ICH_MALAYMED","Traditional Malay Medicine","Knowledge & Practices concerning Nature","S08"),("ICH_INDIANCUISINE","Indian Cuisine in Singapore","Food Heritage","S08"),
       ("ICH_KAYAKOPI","Traditional Breakfast of Kaya and Kopi","Food Heritage","S08"),("ICH_WAYANG","Wayang Kulit","Performing Arts","S08")]
for i,l,c,src in ICH: node(i,l,"ICHElement",c,"intangible",desc="Listed in NHB's Intangible Cultural Heritage inventory.",src=src)
PR = [("PX_CLAN","Clan & huay kuan associational life","Social Practices",CT,"S02;S03"),
      ("PX_TCM","Traditional Chinese medicine (charitable clinics)","Knowledge & Practices",CT,"S02;S03"),
      ("PX_RICKSHAW","Rickshaw transport","Livelihoods (historic)",CT,"S02;S03"),
      ("PX_WATERCART","Bullock water-cart water supply","Livelihoods (historic)",CT,"S12;S17"),
      ("PX_HINDU","Hindu temple worship","Social Practices / Rituals",CT,"S18"),
      ("PX_ISLAMIC","Islamic worship & religious education","Social Practices / Rituals",KG,"S04"),
      ("PX_HAJJ","Hajj pilgrimage services & brokering","Social Practices",KG,"S04;S05;S06"),
      ("PX_BLACKSMITH","Blacksmithing & foundry work","Traditional Craftsmanship",KG,"S04;S05"),
      ("PX_COPPER","Coppersmithing","Traditional Craftsmanship",KG,"S04;S05"),
      ("PX_GEM","Gem & diamond trading / setting","Traditional Craftsmanship / Trade",KG,"S04;S06"),
      ("PX_ATTAR","Attar & perfume-making","Traditional Craftsmanship",KG,"S04;S06"),
      ("PX_BATIK","Batik & textile trade","Traditional Craftsmanship / Trade",KG,"S04;S06"),
      ("PX_JAVAARTS","Javanese theatre & performing arts","Performing Arts",KG,"S04;S05"),
      ("PX_KERONCONG","Keroncong music & Malay film","Performing Arts",KG,"S04"),
      ("PX_PRINT","Malay printing & publishing","Knowledge / Trade",KG,"S04;S20"),
      ("PX_NASIPADANG","Nasi padang (Minangkabau cuisine)","Food Heritage",KG,"S04;S06"),
      ("PX_BIRYANI","Nasi biryani & murtabak (Indian-Muslim cuisine)","Food Heritage",KG,"S04;S06")]
for i,l,c,p,src in PR: node(i,l,"Practice",c,"intangible",p,desc="Practice/trade documented in source; not (yet) a separate NHB ICH inventory entry.",src=src)

# --- Designations, trails, periods, events
node("DS_NM","National Monument","Designation","Preservation of Monuments Act","tangible",desc="77 National Monuments in NHB list.",src="S01")
node("DS_CA1989","Conservation Area (1989)","Designation","URA conservation","tangible",y0=1989,desc="10 conservation areas gazetted 1989, incl. Chinatown's four precincts and Kampong Glam.",src="S17;S13")
node("TR_CTCLAN","Chinatown Clans & Associations Trail","Trail","heritage trail","intangible",CT,desc="URA/SFCCA trail (27+ sites).",src="S02;S03")
node("TR_KGHT","Kampong Glam Heritage Trail","Trail","heritage trail","intangible",KG,desc="NHB trail (2012), two routes.",src="S04;S05")
node("TR_KGCEP","Kampong Gelam Heritage Business Map","Trail","community mapping","intangible",KG,y0=2022,desc="NHB-URA citizen engagement project; 451 businesses mapped.",src="S06;S07")
PERIODS = [("PD_EARLY","Early settlement (1819-1866)",1819,1866),("PD_COLONY","Crown Colony (1867-1941)",1867,1941),
           ("PD_WAR","War & Occupation (1942-1945)",1942,1945),("PD_POSTWAR","Post-war & merger (1946-1964)",1946,1964),
           ("PD_INDEP","Independent Singapore (1965- )",1965,2100)]
for i,l,a,b in PERIODS: node(i,l,"Period","historical period","intangible",y0=a,y1=b if b<2100 else "",desc="Analytical period used for derived links.")
node("EV_WWII","Second World War / Sino-Japanese War","Event","war","intangible",y0=1937,y1=1945,desc="",src="S02;S03")
node("EV_HAWKERRESETTLE","Street hawker resettlement into hawker centres (1970s)","Event","policy","intangible",y0=1970,y1=1979,desc="",src="S04;S11")
node("EV_CONSERV1989","1989 conservation gazette","Event","policy","intangible",y0=1989,desc="",src="S17;S13")

# ---------------------------------------------------------------- EDGES
E = []
def edge(s,t,rel,prov="source",src="",rule="",note="",conf=1.0):
    E.append(dict(source=s,target=t,relation=rel,provenance=prov,sources=src,rule=rule,note=note,confidence=conf))

nid = {n["id"]:n for n in N}
# containment
for sd in ["SD_TA","SD_KA","SD_TP","SD_BP"]: edge(sd,"PR_CT","PART_OF",src="S12")
for k in streets_ct: edge(k,"PR_CT","LOCATED_IN",src="S03")
for k in streets_kg: edge(k,"PR_KG","LOCATED_IN",src="S04")
edge("ST_TELOKAYER","SD_TA","LOCATED_IN",src="S14"); edge("ST_KRETAAYER","SD_KA","LOCATED_IN",src="S12"); edge("ST_BUKITPASOH","SD_BP","LOCATED_IN",src="S13")
for i,l,s,a,st,*_ ,src in P:
    edge(i, st if st else "PR_CT", "LOCATED_ON" if st else "LOCATED_IN", src=src.split(";")[-1] if not st else "S03" if "S03" in src else src.split(";")[0])
for i,l,s,a,st,*_ ,src in Q:
    edge(i, st if st else "PR_KG", "LOCATED_ON" if st else "LOCATED_IN", src="S04")
edge("CT_KAPT","SD_KA","LOCATED_IN",src="S09",note="name-based")
# businesses on streets (address parsing)
for name,i in BIZID.items():
    a = nid[i]["address"]
    m = [k for k,v in streets_kg.items() if v in a]
    if m: edge(i,m[0],"LOCATED_ON",src=nid[i]["sources"].split(";")[-1])
    else: edge(i,"PR_KG","LOCATED_IN",src="S06")
# toponyms
for h,s in [("HN_KAJI","ST_BUSSORAH"),("HN_TEMBAGA","ST_BUSSORAH"),("HN_INTAN","ST_BAGHDAD"),("HN_JAWA","ST_ARAB"),("HN_DALAM","ST_PAHANG"),("HN_MALINTANG","ST_JALANSULTAN"),("HN_SULTANRD","ST_BUSSORAH")]:
    edge(s,h,"FORMERLY_KNOWN_AS",src="S04")
edge("HN_BALI","PR_KG","LOCATED_IN",src="S04"); edge("SD_KA","HN_NIUCHESHUI","ALSO_KNOWN_AS",src="S17;S12")
edge("KG_KOTARAJA","HN_DALAM","BUILT_ON_SITE_OF",src="S04"); edge("KG_GEDUNG","KG_ISTANA","ADJACENT_TO",src="S04",note="both on Sultan Gate")
# designations
for k,d in NM.items(): edge(k,"DS_NM","DESIGNATED_AS",src="S01",note=f"Preservation Order effective {d}")
for sd in ["SD_TA","SD_KA","SD_TP","SD_BP","PR_KG"]: edge(sd,"DS_CA1989","DESIGNATED_AS",src="S17")
edge("DS_CA1989","EV_CONSERV1989","RESULT_OF",src="S17")
# trails
for i,*_ in P[:30]: edge(i,"TR_CTCLAN","FEATURED_IN",src="S03")
for i in ["KG_ISTANA","KG_GEDUNG","KG_PONDOK","KG_KANDAHAR","KG_780NBR","KG_KOTARAJA","KG_CHONGCHENG","KG_TIMBER","KG_MADRASAH","KG_AHMADIAH","KG_ISLAMICREST",
          "KG_CLYDE","KG_BAHRU","KG_SULTAN","KG_HAJJAH","KG_STJOHN","KG_GMC","KG_CAFELECAIRE","KG_ALJUNIED"]:
    edge(i,"TR_KGHT","FEATURED_IN",src="S04")
for name in ["Warong Nasi Pariaman","Jamal Kazura Aromatics","V.S.S. Varusai Mohamed & Sons","Mesra Enterprises","Rumah Makan Minang","Sabar Menanti"]:
    edge(BIZID[name],"TR_KGHT","FEATURED_IN",src="S04")
for i in BIZID.values(): edge(i,"TR_KGCEP","FEATURED_IN",src="S06")
# communities (source-stated)
for s,c,src in [("CT_YHCT","CM_TEOCHEW","S02;S03"),("CT_FTC","CM_HAKKA","S02;S03"),("CT_FTC","CM_CANTONESE","S02;S03"),("CT_YFFK","CM_HAKKA","S03"),
    ("CT_NAGORE","CM_CHULIA","S02;S03"),("CT_THK","CM_HOKKIEN","S03"),("CT_SHHK","CM_HOKKIEN","S02;S03"),("CT_TACMC","CM_CHMETH","S02"),
    ("CT_EEHOE","CM_HOKKIEN","S03"),("CT_HUILAI","CM_TEOCHEW","S02"),("CT_POONYUE","CM_CANTONESE","S03"),("SD_KA","CM_CANTONESE","S16"),
    ("CT_SRIMARIAMMAN","CM_HINDU","S18"),("CT_JAMAE","CM_CHULIA","S15"),
    ("KG_ISTANA","CM_ROYAL","S04"),("KG_PONDOK","CM_JAVANESE","S04;S05"),("HN_JAWA","CM_JAVANESE","S04"),("HN_BALI","CM_JAVANESE","S04"),
    ("HN_BALI","CM_KGCHINESE","S04"),("KG_CHONGCHENG","CM_KGCHINESE","S04"),("KG_ISLAMICREST","CM_KGINDIAN","S04")]:
    edge(s,c,"ASSOCIATED_WITH_COMMUNITY",src=src)
for c in ["CM_ROYAL","CM_JAVANESE","CM_SUMATRAN","CM_BAWEANESE","CM_BANJARESE","CM_ARAB","CM_KGCHINESE","CM_KGINDIAN"]:
    edge(c,"PR_KG","RESIDED_IN",src="S05")
# communities (derived / background)
edge("BZ_"+slug("Rumah Makan Minang"),"CM_SUMATRAN","ASSOCIATED_WITH_COMMUNITY","derived",rule="R3 cuisine->origin community (Minangkabau = West Sumatra)",conf=0.8)
edge("BZ_"+slug("Warong Nasi Pariaman"),"CM_SUMATRAN","ASSOCIATED_WITH_COMMUNITY","derived",rule="R3 name->origin (Pariaman, West Sumatra)",conf=0.8)
edge("KG_MADRASAH","CM_ARAB","ASSOCIATED_WITH_COMMUNITY","background",note="Alsagoff family of Hadhrami Arab descent - verify",conf=0.7)
edge("CT_ALABRAR","CM_CHULIA","ASSOCIATED_WITH_COMMUNITY","background",note="Built by Chulia Muslims (Kuchu Palli) - verify against NM citation",conf=0.7)
edge("BZ_"+slug("V.S.S. Varusai Mohamed & Sons"),"CM_KGINDIAN","ASSOCIATED_WITH_COMMUNITY","background",note="Tamil-Muslim family business - verify",conf=0.6)
edge("CT_SIONGLENG","ICH_OPERA","RELATED_PRACTICE","background",note="Siong Leng is known for Nanyin (Hokkien music); not stated in S03 - verify",conf=0.5)
# origins
for s,o,src in [("CT_YFFK","OR_JIAYING","S03"),("CT_KONGCHOW","OR_XINHUI","S02;S03"),("CT_POONYUE","OR_PANYU","S02;S03"),("CT_TUNGON","OR_DONGGUAN","S02;S03"),
    ("CT_HOKSAN","OR_HESHAN","S03"),("CT_ANNKWAY","OR_ANXI","S03"),("CT_AMOY","OR_XIAMEN","S02;S03"),("CT_ENGTENG","OR_YONGDING","S03"),
    ("CT_HUILAI","OR_CHAOZHOU","S02"),("CT_YEE","OR_TAISHAN","S02;S03"),("CT_YEE","OR_XINHUI","S02;S03"),("CT_KWS","OR_GZ","S03"),
    ("BZ_"+slug("Sin Hin Chuan Kee"),"OR_QUANZHOU","S19"),("CT_NAGORE","OR_NAGORE","S03"),("PE_ABDULRAHIMAN","OR_MADRAS","S04"),("PE_HFATIMAH","OR_MELAKA","S04")]:
    edge(s,o,"ANCESTRAL_ORIGIN",src=src)
# R1: origin -> dialect group (derived)
ORIG2DIALECT = {"OR_JIAYING":"CM_HAKKA","OR_YONGDING":"CM_HAKKA","OR_XINHUI":"CM_CANTONESE","OR_PANYU":"CM_CANTONESE","OR_DONGGUAN":"CM_CANTONESE",
                "OR_HESHAN":"CM_CANTONESE","OR_TAISHAN":"CM_CANTONESE","OR_GZ":"CM_CANTONESE","OR_ANXI":"CM_HOKKIEN","OR_XIAMEN":"CM_HOKKIEN",
                "OR_QUANZHOU":"CM_HOKKIEN","OR_CHAOZHOU":"CM_TEOCHEW"}
stated_comm = {(e["source"],e["target"]) for e in E if e["relation"]=="ASSOCIATED_WITH_COMMUNITY"}
for e in list(E):
    if e["relation"]=="ANCESTRAL_ORIGIN" and e["target"] in ORIG2DIALECT:
        c = ORIG2DIALECT[e["target"]]
        if (e["source"],c) not in stated_comm:
            edge(e["source"],c,"ASSOCIATED_WITH_COMMUNITY","derived",rule="R1 ancestral origin -> dialect group (linguistic geography)",conf=0.75)
            stated_comm.add((e["source"],c))
# persons
for s,p,rel,src in [("CT_MAJESTIC","PE_EUTONGSEN","BUILT_BY","S02"),("CT_SRIMARIAMMAN","PE_NPILLAY","FOUNDED_BY","S15"),("KG_HAJJAH","PE_HFATIMAH","NAMED_AFTER","S04"),
    ("KG_ISTANA","PE_TUNKUALI","COMMISSIONED_BY","S04"),("KG_SULTAN","PE_SANTRY","DESIGNED_BY","S04"),("KG_MADRASAH","PE_ALSAGOFF","FOUNDED_BY","S04"),
    ("KG_GEDUNG","PE_HAJIYUSOFF","OWNED_BY","S04"),("KG_ISLAMICREST","PE_ABDULRAHIMAN","FOUNDED_BY","S04")]:
    edge(s,p,rel,src=src)
edge("ST_EUTONGSEN","PE_EUTONGSEN","NAMED_AFTER","background",note="street named after Eu Tong Sen - verify",conf=0.8)
# practices / ICH (source-stated)
SP = [("CT_MAJESTIC","ICH_OPERA","S02"),("CT_KAPT","ICH_OPERA","S09"),("CT_KONGCHOW","ICH_OPERA","S09"),("CT_CCFC","ICH_HAWKER","S11"),("CT_MAXWELL","ICH_HAWKER","S11"),
      ("KG_GMFC","ICH_HAWKER","S04"),("CT_THONGCHAI","PX_TCM","S02"),("CT_JINRICK","PX_RICKSHAW","S02"),("SD_KA","PX_WATERCART","S12"),("HN_NIUCHESHUI","PX_WATERCART","S17"),
      ("CT_SRIMARIAMMAN","PX_HINDU","S18"),("KG_SULTAN","PX_ISLAMIC","S04"),("KG_HAJJAH","PX_ISLAMIC","S04"),("KG_BAHRU","PX_ISLAMIC","S04"),("KG_MADRASAH","PX_ISLAMIC","S04"),
      ("HN_KAJI","PX_HAJJ","S04"),("ST_SULTANGATE","PX_BLACKSMITH","S04;S05"),("ST_BAGHDAD","PX_BLACKSMITH","S05"),("HN_DALAM","PX_BLACKSMITH","S04"),
      ("HN_TEMBAGA","PX_COPPER","S04"),("HN_INTAN","PX_GEM","S04"),("KG_PONDOK","PX_JAVAARTS","S04;S05"),("ST_BUSSORAH","PX_KERONCONG","S04"),
      ("KG_AHMADIAH","PX_PRINT","S04;S20"),("KG_ISLAMICREST","PX_BIRYANI","S04")]
for s,t,src in SP: edge(s,t,"PRACTISES" if t.startswith(("ICH","PX")) else "RELATED",src=src)
for i,*_ in P:
    if nid[i]["subtype"] in ("clan association",): edge(i,"PX_CLAN","PRACTISES",src="S02")
# R2: business trade -> practice (derived from S06 trade category)
TRADE2PX = {"batik":"PX_BATIK","textile":"PX_BATIK","aromatics":"PX_ATTAR","gemstones":"PX_GEM","pilgrimage travel":"PX_HAJJ","pilgrimage necessities":"PX_HAJJ","kebaya":"ICH_KEBAYA"}
for name,trade in BIZ:
    if trade in TRADE2PX: edge(BIZID[name],TRADE2PX[trade],"PRACTISES","derived",src="S06",rule="R2 documented trade category -> practice",conf=0.9)
for name in ["Rumah Makan Minang","Sabar Menanti","Warong Nasi Pariaman"]: edge(BIZID[name],"PX_NASIPADANG","PRACTISES",src="S04")
edge(BIZID["Victory Restaurant"],"PX_BIRYANI","PRACTISES",src="S06",note="murtabak")
edge(BIZID["Toko Aljunied"],"ICH_BAJU","RELATED_PRACTICE","derived",src="S06",rule="R2 trade 'batik and traditional clothes' -> Malay attire ICH",conf=0.6)
edge(BIZID["Toko Aljunied"],"ICH_SONGKOK","RELATED_PRACTICE",src="S10",note="listed as related link on ICH songkok page",conf=0.8)
edge(BIZID["Kebaya by Ratianah"],"ICH_SONGKOK","RELATED_PRACTICE",src="S10",note="listed as related link on ICH songkok page",conf=0.8)
edge("PR_KG","ICH_SONGKOK","PRACTISED_IN",src="S10",note="songkok stall in Kampong Glam pictured")
# practices -> communities (source)
edge("PX_JAVAARTS","CM_JAVANESE","PRACTISED_BY",src="S04;S05"); edge("ICH_SONGKOK","CM_ROYAL","PRACTISED_BY","derived",rule="R4 Malay/Muslim attire -> Malay communities",conf=0.5)
edge("PX_NASIPADANG","CM_SUMATRAN","PRACTISED_BY","derived",rule="R3 cuisine->origin community",conf=0.8)
for d in ["CM_HOKKIEN","CM_TEOCHEW","CM_CANTONESE"]: edge("ICH_OPERA",d,"PRACTISED_BY",src="S09")
# events
edge("CT_AMOY","EV_WWII","FOUNDED_IN_RESPONSE_TO",src="S02;S03"); edge("CT_KOH","EV_WWII","AFFECTED_BY",src="S02"); edge("CT_SEE","EV_WWII","AFFECTED_BY",src="S02",note="clansmen settled after WWII")
edge("KG_GMFC","EV_HAWKERRESETTLE","OUTCOME_OF",src="S04"); edge("ICH_HAWKER","EV_HAWKERRESETTLE","SHAPED_BY",src="S11")
edge("ST_JALANSULTAN","EV_HAWKERRESETTLE","AFFECTED_BY",src="S04",note="Jalan Sultan street hawkers resettled 1975")
edge("KG_ISTANA","KG_SULTAN","NEAR",src="S06",note="both national monuments of the precinct")
# R6/R7 cross-precinct derived links
edge("OR_NAGORE","OR_MADRAS","SAME_REGION","derived",rule="R6 both in present-day Tamil Nadu (Coromandel Coast)",conf=0.9)
for i in ["CT_JAMAE","CT_ALABRAR","CT_NAGORE"]:
    edge(i,"PX_ISLAMIC","PRACTISES","derived",rule="R7 place type (mosque/dargah) -> Islamic worship practice",conf=0.95)
# R5: period assignment (derived from year_start)
def period(y):
    for i,l,a,b in PERIODS:
        if a<=y<=b: return i
for n in N:
    if n["type"] in ("Place","HeritageBusiness") and str(n["year_start"]).isdigit():
        p = period(int(n["year_start"]))
        if p: edge(n["id"],p,"ORIGINATES_IN_PERIOD","derived",rule="R5 year_start -> period bin",conf=0.95)

# ---------------------------------------------------------------- ANALYSIS
G = nx.MultiDiGraph()
for n in N: G.add_node(n["id"],**n)
for e in E:
    assert e["source"] in nid and e["target"] in nid, e
    G.add_edge(e["source"],e["target"],**e)
U = nx.Graph(G)
# exclude scaffolding nodes from centrality to surface heritage-level bridges
SCAFF = {i for i,n in nid.items() if n["type"] in ("Period","Designation","Trail","Precinct","Street")}
H = U.subgraph([i for i in U if i not in SCAFF]).copy()
bet = nx.betweenness_centrality(H)
deg = dict(H.degree())

def precincts_reached(x):
    """precincts of all non-scaffold neighbours within 2 hops"""
    out=set()
    for y in nx.single_source_shortest_path_length(H,x,cutoff=2):
        p = nid[y]["precinct"]
        if p: out.add(p)
    return out
bridges = sorted([(i,bet[i]) for i in H if nid[i]["type"] in ("ICHElement","Practice","Community","Event","OriginPlace") and precincts_reached(i)=={CT,KG}],key=lambda x:-x[1])

ti_links = [e for e in E if nid[e["source"]]["heritage_class"]!=nid[e["target"]]["heritage_class"] and nid[e["target"]]["type"] not in ("Period","Designation","Trail")]
prov = Counter(e["provenance"] for e in E)
years = sorted((int(n["year_start"]),n["label"],n["precinct"]) for n in N if n["type"] in ("Place","HeritageBusiness") and str(n["year_start"]).isdigit())
per_count = Counter((nid[e["source"]]["precinct"],e["target"]) for e in E if e["relation"]=="ORIGINATES_IN_PERIOD")
lost = [n for n in N if "lost" in n["subtype"]]
gaps_year = [n["label"] for n in N if n["type"] in ("Place","HeritageBusiness") and not str(n["year_start"]).isdigit()]
gaps_addr = [n["label"] for n in N if n["type"] in ("Place","HeritageBusiness") and not n["address"]]
bp_clans = [n["label"] for n in N if n["address"].endswith(("Bukit Pasoh Road","Teo Hong Road"))]
derived_comm = [(nid[e["source"]]["label"],nid[e["target"]]["label"]) for e in E if e["relation"]=="ASSOCIATED_WITH_COMMUNITY" and e["provenance"]=="derived"]

for n in N:
    n["degree"]=U.degree(n["id"]); n["betweenness"]=round(bet.get(n["id"],0),4)

# ---------------------------------------------------------------- WRITE
import os; os.makedirs(OUT,exist_ok=True)
with open(f"{OUT}/nodes.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=list(N[0].keys())); w.writeheader(); w.writerows(N)
with open(f"{OUT}/edges.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=list(E[0].keys())); w.writeheader(); w.writerows(E)
with open(f"{OUT}/sources.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["source_id","title","url","publisher","source_type"]); w.writerows(SOURCES)
json.dump({"meta":{"project":"StoryPath AI - WP1.1","version":"0.1","built":"2026-12-09","case_studies":[CT,KG]},
           "sources":[dict(zip(["id","title","url","publisher","type"],s)) for s in SOURCES],"nodes":N,"edges":E},
          open(f"{OUT}/heritage_kg.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)

stats = dict(nodes=len(N),edges=len(E),node_types=Counter(n["type"] for n in N),relations=Counter(e["relation"] for e in E),
             provenance=prov,ti_links=len(ti_links),
             bridges=[(nid[i]["label"],round(b,3)) for i,b in bridges[:12]],
             top_bet=[(nid[i]["label"],round(b,3)) for i,b in sorted(bet.items(),key=lambda x:-x[1])[:12]],
             top_deg=[(nid[i]["label"],d) for i,d in sorted(deg.items(),key=lambda x:-x[1])[:12]],
             per_count={f"{a}|{b}":c for (a,b),c in per_count.items()},
             lost=[(n["label"],n["year_start"],n["year_end"]) for n in lost],
             gaps_year=len(gaps_year),gaps_addr=len(gaps_addr),bp_clans=bp_clans,derived_comm=derived_comm,
             oldest=years[:8])
json.dump(stats,open(f"{OUT}/_stats.json","w"),ensure_ascii=False,indent=1,default=dict)
print(json.dumps(stats,ensure_ascii=False,indent=1,default=dict))
