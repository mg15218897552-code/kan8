# Author: K仔
# -*- coding: utf-8 -*-
import gzip
import json
import re
import time
from http.cookiejar import CookieJar
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import HTTPCookieProcessor, Request, build_opener

try:
    from base.spider import Spider as BaseSpider
except Exception:
    class BaseSpider(object):
        pass

_HOST = "https://hd.rip"
_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)

_REGIONS = [
    ("hk", "香港", r"翡翠|明珠|無線|无线|無綫|TVB|Viu|港台|RTHK|香港|鳳凰|凤凰|有線|有线|HOY|myTV"),
    ("jp", "日本", r"日本|NHK|日劇|日剧|富士|朝日|TBS|東京|东京|大阪|MBS|日テレ|ウェザー|ショップ|BS11"),
    ("kr", "韩国", r"韓國|韩国|阿里郎|KBS|SBS|MBC|tvN|朝鮮|朝鲜|EBS|KMTV|Arirang|ARIRANG"),
    ("tw", "台湾", r"台視|臺視|台视|中視|中视|華視|华视|民視|民视|東森|东森|三立|TVBS|緯來|纬来|中天|公視|公视|台灣|台湾|年代|八大|ELTA|Elta|MOMO|靖天|龍華|龙华|寰宇|鏡電視|客家|原住民|大愛|好消息|人間|靖洋|博斯|愛爾達|國會|金光|豬哥亮|車迷|滾動力|智林|賽事訊號|天映|美亞|美亚|亞洲旅遊|亞洲新聞|娛樂新聞|新唐人"),
    ("cn", "大陆", r"CCTV|中央|央視|央视|衛視|卫视|湖南|東方|东方|浙江|江蘇|江苏|北京|廣東|广东|深圳|四川|福建|雲南|云南|咪咕|愛奇藝|爱奇艺|中國|中国|CGTN|金鷹|金鹰|睛彩|求索|探索紀錄|探索纪录|風尚|风尚|戲曲|戏曲|五星|少儿|少兒|精品劇場|精品剧场|經典電影|经典电影|歐美影院|欧美影院|亞洲影院|亚洲影院|半島|半岛"),
    ("sea", "东南亚", r"Astro|馬來|马来|新加|泰國|泰国|越南|印尼|菲律賓|菲律宾|Bernama|Channel\s*5|Channel\s*8|Channel\s*U|Al-Hijrah|Awani|Citra|Prima|TV3|AEC|AOD|Arena|Awesome|Bollyone|Ceria|INULTRA|KIX|One$"),
    ("us", "欧美", r"BBC|CNN|HBO|Fox|Discovery|ESPN|France|FRANCE|Sky|ABC|NBC|CBS|USA|Nat\s*Geo|History|NBA|EUROSPORT|Animal Planet|Nickelodeon|WWE|Magellan|Court|NewsWorld|Global Trekker|Love Nature|Dmax|HGTV|LUXE|Thrill|TRACE|wedotv|OUTtv|PopC|Docsville|News|Sport"),
]

_LOGOS = {
 "630 Sports 精选": "https://vpic.sohu01.com/media_asset/20220422/16506169586940.jpg",
 "641 Sports NBA": "https://vpic.sohu01.com/channellogo/20211103/c50130.png",
 "ABC Australia 澳洲公廣頻道": "https://vpic.sohu01.com/channellogo/20211103/c21071.png",
 "AEC": "https://res.sohu01.com/ui/20260713/1783925315641.png",
 "AOD": "https://res.sohu01.com/ui/20260713/1783925477160.png",
 "ARIRANG阿里郎頻道": "https://vpic.sohu01.com/media_asset/20250522/174790621107401.png",
 "Animal Planet (Eng)": "https://res.sohu01.com/ui/20260710/1783673246430.png",
 "Arena": "https://i.imgur.com/hfNl2XS.png",
 "Arena 2": "https://vpic.sohu01.com/media_asset/20250522/174790680278101.jpg",
 "Arirang TV": "https://res.sohu01.com/ui/20260615/1781513219861.png",
 "Asia Food Network": "https://i.imgur.com/pux6WN8.png",
 "Astro Badminton": "https://vpic.sohu01.com/media_asset/20250522/174790680258001.png",
 "Astro Badminton 1": "https://vpic.sohu01.com/media_asset/20250522/174790680258001.png",
 "Astro Badminton 2": "https://vpic.sohu01.com/media_asset/20241019/17293464290410100.png",
 "Astro Beinsports 1": "https://vpic.sohu01.com/channellogo/20211012/c10008.png",
 "Astro Beinsports 3": "https://vpic.sohu01.com/channellogo/20211012/c10010.png",
 "Astro Cricket": "https://i.imgur.com/miyMp5p.png",
 "Astro Football": "https://vpic.sohu01.com/media_asset/20241017/17291513527280100.png",
 "Astro Golf": "https://i.postimg.cc/wTQ0nC4r/Astro-AEC.png",
 "Astro Grandstand": "https://vpic.sohu01.com/media_asset/20241021/17295064082300100.png",
 "Astro LOL": "https://i.postimg.cc/wTQ0nC4r/Astro-AEC.png",
 "Astro MTV": "https://vpic.sohu01.com/channellogo/20211103/c21080.png",
 "Astro PL 1": "https://i.postimg.cc/wTQ0nC4r/Astro-AEC.png",
 "Astro Sunmusic": "https://i.postimg.cc/wTQ0nC4r/Astro-AEC.png",
 "Awani": "https://res.sohu01.com/ui/20260713/1783911638436.png",
 "Awesome TV": "https://vpic.sohu01.com/media_asset/20220422/16506169763640.jpg",
 "BBC World News": "https://res.sohu01.com/ui/20260616/1781577308471.png",
 "Bernama": "https://i.imgur.com/skJjF4m.png",
 "Boo": "https://i.imgur.com/otNIlhu.png",
 "CCTV-5 體育": "https://i.imgur.com/nbmnGwE.png",
 "CCTV-5+ 體育": "https://i.imgur.com/OK8mdJV.png",
 "CGTN 英語頻道": "https://vpic.sohu01.com/channellogo/20211022/c20428.png",
 "CGTN 記錄頻道": "https://live.fanmingming.cn/tv/CGTN%E7%BA%AA%E5%BD%95.png",
 "Celestial Classic": "https://i.imgur.com/1VhXilw.png",
 "Ceria": "https://res.sohu01.com/ui/20260706/1783306288368.png",
 "Channel 8 HD": "https://res.sohu01.com/ui/20260618/1781750428976.png",
 "Channel U HD": "https://res.sohu01.com/ui/20260618/1781750987789.png",
 "Citra": "https://res.sohu01.com/ui/20260706/1783321715112.png",
 "Citra backup": "https://i.imgur.com/oBfVSEA.png",
 "DW": "https://i.imgur.com/2CMfAlD.png",
 "Discovery Asia": "https://res.sohu01.com/ui/20260625/1782385252095.png",
 "Dmax": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/98/DMAX_BLACK.svg/960px-DMAX_BLACK.svg.png",
 "ELTV生活英語台": "https://live.fanmingming.cn/tv/ELTV%E7%94%9F%E6%B4%BB%E8%8B%B1%E8%AF%AD%E5%8F%B0.png",
 "EUROSPORT 1": "https://i.imgur.com/olQJgm7.png",
 "EUROSPORT 2": "https://i.imgur.com/f56dHgR.png",
 "Elta体育1台": "https://res.sohu01.com/ui/20260518/1779097941440.png",
 "Elta体育4台": "https://res.sohu01.com/ui/20260518/1779097941440.png",
 "Elta體育2台": "https://res.sohu01.com/ui/20260518/1779097941440.png",
 "Elta體育3台": "https://res.sohu01.com/ui/20260518/1779097941440.png",
 "FRANCE24 英文台": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/22/Estrella_TV_Logo_2020.png/500px-Estrella_TV_Logo_2020.png",
 "France 24": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/22/Estrella_TV_Logo_2020.png/500px-Estrella_TV_Logo_2020.png",
 "Global Trekker": "https://i.imgur.com/5nlmJIw.png",
 "HBO_HITS": "https://thumb.wikimedia.org/wikipedia/commons/thumb/f/f0/HBO_Hits_Logo.svg/960px-HBO_Hits_Logo.svg.png",
 "HGTV": "https://i.ibb.co/JjVvkMsf/cantho2-2025.png",
 "HOY TV": "https://res.sohu01.com/ui/20260521/1779331752522.png",
 "INULTRA": "https://imagedelivery.net/y_spc3duIzCKuqRC3dyVzw/9b119226-48d0-4470-b513-7fa1a9427e5b-inultrapng/itvlarge",
 "KIX": "https://vpic.sohu01.com/media_asset/20250522/174790741946901.png",
 "KLT-靖天國際台": "https://vpic.sohu01.com/channellogo/202110121/c20225.png",
 "LUXE TV Channel": "https://jiotvimages.cdn.jio.com/dare_images/images/Luxe_TV.png",
 "LiveABC互動英語頻道": "https://vpic.sohu01.com/channellogo/202110121/c20236.png",
 "Love Nature": "https://vpic.sohu01.com/channellogo/20211103/c50108.png",
 "MBSニュース": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e9/Mainichi_Broadcasting_System_logo.svg/960px-Mainichi_Broadcasting_System_logo.svg.png?20110904042013",
 "MOMO親子台": "https://vpic.sohu01.com/media_asset/20250522/174790741239301.png",
 "MagellanTV頻道 (麥哲倫頻道)": "https://i.imgur.com/Ijivmw7.png",
 "My Cinema Europe HD 我的歐洲電影": "https://i.imgur.com/jz0d8tH.png",
 "NBA TV": "https://vpic.sohu01.com/channellogo/20211103/c50130.png",
 "NHK G": "https://i.imgur.com/fAZ2BEZ.png",
 "NHK Premium": "https://i.imgur.com/S47zgPe.png",
 "NHK WORLD-JAPAN": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRBOS3oZsG3YZoxF4qvBSiwVII1KbfdMrMHMg&s",
 "NHK World-Japan": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRBOS3oZsG3YZoxF4qvBSiwVII1KbfdMrMHMg&s",
 "NOW 70s": "https://i.imgur.com/qiCCX5X.png",
 "NOW 90s00s": "https://images.pluto.tv/channels/660c209e19ca71000846cf38/colorLogoPNG.png",
 "NewsWorld": "https://provider-static.plex.tv/epg/cms/production/2e3bf0d9-3ca6-4f65-b1d4-f180ef725d96/NewsWorld_logo_dark_-_Angela_Chan.png",
 "Nice TV 靖天歡樂台": "https://res.sohu01.com/ui/20260616/1781603901341.png",
 "Nickelodeon": "https://res.sohu01.com/ui/20260617/1781667239240.png",
 "OUTtv": "https://i.imgur.com/kee5fPT.png",
 "One": "https://i.imgur.com/2xglh33.png",
 "Pet Club TV": "https://i.imgur.com/ykPNNwQ.png",
 "Prima": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/2c/Prima_2013.png/960px-Prima_2013.png",
 "Prima backup": "https://res.sohu01.com/ui/20260708/1783494943177.png",
 "ROCK Action": "https://res.sohu01.com/ui/20260615/1781518535613.png",
 "ROCK Xstream搖滾極限頻道": "https://i.ibb.co/TM8d2yp8/Rock-X-Stream.webp",
 "ROCK 綜藝娛樂": "https://res.sohu01.com/ui/20260713/1783926637694.png",
 "RTHK32": "https://live.fanmingming.cn/tv/RTHK32.png",
 "Rock Entertainment": "https://res.sohu01.com/ui/20260713/1783926637694.png",
 "SBN全球財經台": "https://www.mongolsat.mn/assets/img/channel/14.png",
 "SPO TV 2": "https://res.sohu01.com/ui/20260616/1781593770911.png",
 "SUPER EYT": "https://antenna123.ru/upload/resize_cache/iblock/3f1/550_500_1/m2tudatppruavdafzy4km71kmx3sw20m.png",
 "SUPER FREE": "https://antenna123.ru/upload/resize_cache/iblock/3f1/550_500_1/m2tudatppruavdafzy4km71kmx3sw20m.png",
 "SUPER Kids Channel": "https://antenna123.ru/upload/resize_cache/iblock/3f1/550_500_1/m2tudatppruavdafzy4km71kmx3sw20m.png",
 "SUPER Music": "https://antenna123.ru/upload/resize_cache/iblock/3f1/550_500_1/m2tudatppruavdafzy4km71kmx3sw20m.png",
 "SUPER Sports": "https://antenna123.ru/upload/resize_cache/iblock/3f1/550_500_1/m2tudatppruavdafzy4km71kmx3sw20m.png",
 "SUPER 單元劇": "https://antenna123.ru/upload/resize_cache/iblock/3f1/550_500_1/m2tudatppruavdafzy4km71kmx3sw20m.png",
 "SUPER 獎門人": "https://antenna123.ru/upload/resize_cache/iblock/3f1/550_500_1/m2tudatppruavdafzy4km71kmx3sw20m.png",
 "Skysports Arena": "https://d2n0069hmnqmmx.cloudfront.net/epgdata/1.0/newchanlogos/512/512/skychb3839.png",
 "Skysports EPL": "https://i.imgur.com/9onSfMi.png",
 "Skysports News": "https://d2n0069hmnqmmx.cloudfront.net/epgdata/1.0/newchanlogos/512/512/skychb1314.png",
 "Sport (Slovakia)": "https://i.imgur.com/ORCu0w0.png",
 "Supersports 2": "https://i.imgur.com/ZX3ycOV.png",
 "TRACE Sport Stars": "https://vpic.sohu01.com/media_asset/20220422/16506169595670.jpg",
 "TRACE Urban": "https://vpic.sohu01.com/media_asset/20220422/16506169605630.jpg",
 "TV3": "https://vpic.sohu01.com/channellogo/20211022/c20404.png",
 "TV5": "https://res.sohu01.com/ui/20260612/1781233751304.png",
 "TV5MONDE STYLE HD 生活時尚": "https://i.imgur.com/cwC7Q2V.png",
 "TVBS": "https://i.imgur.com/4RvCHWP.png",
 "TVBS新聞": "https://res.sohu01.com/ui/20260616/1781613776058.png",
 "TVBS歡樂台": "https://res.sohu01.com/ui/20260518/1779093002112.png",
 "TVBS精采台": "https://res.sohu01.com/ui/20260518/1779093002112.png",
 "Thrill": "https://vpic.sohu01.com/media_asset/20250522/174790800054201.png",
 "ViuTV": "https://res.sohu01.com/ui/20260625/1782382589565.png",
 "ViuTVsix": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a1/ViuTVsix-logo.svg/960px-ViuTVsix-logo.svg.png",
 "WWE": "https://res.sohu01.com/ui/20260707/1783399139605.png",
 "Weather News": "https://i.imgur.com/A8uRSTS.png",
 "court-tv": "https://d2n0069hmnqmmx.cloudfront.net/epgdata/1.0/newchanlogos/400/160/skychb1207.png",
 "court-tv-legendary-trials": "https://www.courttv.com/wp-content/uploads/2024/10/ea49a1d7-legendary-trials_network-id-1.jpg",
 "game-show-central": "https://i.imgur.com/Uuc5h1s.png",
 "getwin sport運動台": "https://vpic.sohu01.com/media_asset/20220422/16506169586940.jpg",
 "movie-sphere-by-lionsgate": "https://i.imgur.com/PHBgi3h.png",
 "myTV SUPER 18台": "https://i.imgur.com/pD2a0rM.png",
 "myTV SUPER 直播足球2台": "https://i.imgur.com/ZlMfO3R.png",
 "myTV SUPER 直播足球3台": "https://i.imgur.com/IBYQt6K.png",
 "myTV SUPER 直播足球5台": "https://i.imgur.com/IBYQt6K.png",
 "myTV SUPER 直播足球6台": "https://i.imgur.com/IBYQt6K.png",
 "myTV SUPER 直播足球7台": "https://i.imgur.com/IBYQt6K.png",
 "myTV SUPER直播足球4台": "https://i.imgur.com/IBYQt6K.png",
 "nbc-lx-home": "https://upload.wikimedia.org/wikipedia/commons/7/70/NBC_LX_Home_2023.svg",
 "nbc-sports-now": "https://i.imgur.com/EzNf2Yx.png",
 "news-12-new-york": "https://i.imgur.com/Ez7qAZP.png",
 "nfl-channel": "https://upload.wikimedia.org/wikipedia/en/thumb/8/8f/NFL_Network_logo.svg/960px-NFL_Network_logo.svg.png",
 "nosey": "https://images.crunchbase.com/image/upload/ekrujg3jauqksps6clsq",
 "sky-news": "https://d2n0069hmnqmmx.cloudfront.net/epgdata/1.0/newchanlogos/512/512/skychb1404.png",
 "telemundo-al-dia": "https://images.fubo.tv/channel-config-ui/station-logos/on-white/telemundo_al_dia_1000x1500_2x3_logo_300dpi_vertical_full_color_logo_xumo-3-copy.png",
 "tennis-channel-2": "https://vpic.sohu01.com/media_asset/20260312/17732998006220100.png",
 "today-all-day": "https://i.imgur.com/LhbQ8Mr.png",
 "top-gear": "https://i.imgur.com/S6Su6QH.png",
 "tvN": "https://res.sohu01.com/ui/20260713/1783926112753.png",
 "wedotv Movies": "https://i.imgur.com/GYw6dpI.png",
 "ウェザーニュースLiVE": "https://i.imgur.com/A8uRSTS.png",
 "ショップチャンネル": "https://www.shopch.jp/com/images/common/logo_2021.png",
 "三立綜合台": "https://res.sohu01.com/ui/20260616/1781614548785.png",
 "中國電影頻道": "https://i.imgur.com/rFiaef7.png",
 "中天亚洲台": "https://res.sohu01.com/ui/20260519/1779192663711.png",
 "中天娱乐 CTI Entertaiment": "https://res.sohu01.com/ui/20260519/1779179091948.png",
 "中天新聞 CTI News": "https://res.sohu01.com/ui/20260519/1779179091948.png",
 "中天综合 CTI Metro": "https://res.sohu01.com/ui/20260519/1779179091948.png",
 "中央電視台 中文國際頻道": "https://live.fanmingming.cn/tv/CCTV4.png",
 "中央電視台 娛樂頻道": "https://i.imgur.com/iFlkIuw.png",
 "中央電視台 戲曲頻道": "https://i.imgur.com/CjOWx7L.png",
 "中央電視台 綜合頻道": "https://i.imgur.com/TpA3cUl.png",
 "中視": "https://live.fanmingming.cn/tv/%E4%B8%AD%E8%A7%86.png",
 "中視新聞": "https://live.fanmingming.cn/tv/%E4%B8%AD%E8%A7%86%E6%96%B0%E9%97%BB.png",
 "五星体育": "https://res.sohu01.com/ui/20260713/1783909875170.png",
 "亞洲新聞台": "https://live.fanmingming.cn/tv/%E4%BA%9A%E6%B4%B2%E6%96%B0%E9%97%BB.png",
 "亞洲旅遊台": "https://i.imgur.com/ryNIvRQ.png",
 "人間衛視": "https://res.sohu01.com/ui/20260519/1779192248668.png",
 "公視戲劇": "https://live.fanmingming.cn/tv/%E5%85%AC%E8%A7%86.png",
 "凤凰中文": "https://vpic.sohu01.com/channellogo/202110121/c20108.png",
 "凤凰资讯": "https://res.sohu01.com/ui/20260615/1781515896931.png",
 "北京電視台國際頻道": "https://vpic.sohu01.com/channellogo/20211012/c20001.png",
 "千禧經典台": "https://live.fanmingming.cn/tv/%E9%87%8D%E6%B8%A9%E7%BB%8F%E5%85%B8.png",
 "半島國際新聞台": "https://live.fanmingming.cn/tv/%E5%8D%8A%E5%B2%9B%E6%96%B0%E9%97%BB.png",
 "半島電視台英語頻道": "https://res.sohu01.com/ui/20260710/1783673496497.png",
 "博斯無限二台": "https://i.imgur.com/AAS6FS3.png",
 "博斯無限台": "https://i.imgur.com/AAS6FS3.png",
 "博斯網球台": "https://i.imgur.com/AAS6FS3.png",
 "博斯運動一台": "https://i.imgur.com/AAS6FS3.png",
 "博斯運動二台": "https://i.imgur.com/AAS6FS3.png",
 "博斯高球二台": "https://i.imgur.com/AAS6FS3.png",
 "博斯高球台": "https://i.imgur.com/AAS6FS3.png",
 "博斯魅力台": "https://i.imgur.com/AAS6FS3.png",
 "原住民族電視台": "https://i.imgur.com/vmk4F9u.png",
 "咪咕直播 2": "https://live.fanmingming.cn/tv/%E5%92%AA%E5%92%95%E4%BD%93%E8%82%B2.png",
 "咪咕直播 21": "https://live.fanmingming.cn/tv/%E5%92%AA%E5%92%95%E4%BD%93%E8%82%B2.png",
 "咪咕直播 3": "https://live.fanmingming.cn/tv/%E5%92%AA%E5%92%95%E4%BD%93%E8%82%B2.png",
 "咪咕直播 35": "https://live.fanmingming.cn/tv/%E5%92%AA%E5%92%95%E4%BD%93%E8%82%B2.png",
 "咪咕直播 36": "https://live.fanmingming.cn/tv/%E5%92%AA%E5%92%95%E4%BD%93%E8%82%B2.png",
 "咪咕直播 4K-1": "https://live.fanmingming.cn/tv/%E5%92%AA%E5%92%95%E4%BD%93%E8%82%B2.png",
 "咪咕直播 4K-2": "https://live.fanmingming.cn/tv/%E5%92%AA%E5%92%95%E4%BD%93%E8%82%B2.png",
 "咪咕直播 5": "https://live.fanmingming.cn/tv/%E5%92%AA%E5%92%95%E4%BD%93%E8%82%B2.png",
 "咪咕直播 6": "https://live.fanmingming.cn/tv/%E5%92%AA%E5%92%95%E4%BD%93%E8%82%B2.png",
 "咪咕直播 7": "https://live.fanmingming.cn/tv/%E5%92%AA%E5%92%95%E4%BD%93%E8%82%B2.png",
 "咪咕直播 8": "https://live.fanmingming.cn/tv/%E5%92%AA%E5%92%95%E4%BD%93%E8%82%B2.png",
 "咪咕直播 9": "https://live.fanmingming.cn/tv/%E5%92%AA%E5%92%95%E4%BD%93%E8%82%B2.png",
 "國會頻道1": "https://res.sohu01.com/ui/20260519/1779194061963.png",
 "國會頻道2": "https://res.sohu01.com/ui/20260519/1779194148275.png",
 "大愛電視": "https://i.imgur.com/KdJi9af.png",
 "天映經典頻道": "https://i.imgur.com/1VhXilw.png",
 "好消息2台": "https://res.sohu01.com/ui/20260617/1781669658125.png",
 "娛樂新聞台": "https://i.imgur.com/I29EZnc.png",
 "客家電視台": "https://i.imgur.com/1CdGSbU.png",
 "寰宇新聞台": "https://res.sohu01.com/ui/20260616/1781612159497.png",
 "寰宇新聞台灣台": "https://res.sohu01.com/ui/20260616/1781612159497.png",
 "寰宇財經台": "https://res.sohu01.com/ui/20260616/1781612323252.png",
 "少儿动漫": "https://live.fanmingming.cn/tv/IPTV%E5%B0%91%E5%84%BF%E5%8A%A8%E7%94%BB.png",
 "年代新闻": "https://live.fanmingming.cn/tv/%E5%B9%B4%E4%BB%A3ERANewsHD.png",
 "广东体育": "https://vpic.sohu01.com/media_asset/20220222/1645589530401221574.jpg",
 "廣東廣播電視台大灣區衛視頻道": "https://vpic.sohu01.com/media_asset/20220223/1645596923257877301.jpg",
 "愛爾達生活旅遊台": "https://live.fanmingming.cn/tv/%E7%88%B1%E5%B0%94%E8%BE%BE%E5%A8%B1%E4%B9%90%E5%8F%B0.png",
 "戲曲台": "https://i.imgur.com/S9rAq4T.png",
 "探索纪录": "https://live.fanmingming.cn/tv/IHOT%E7%88%B1%E6%8E%A2%E7%B4%A2.png",
 "新唐人亞太台": "https://res.sohu01.com/ui/20260707/1783417549517.png",
 "日テレNEWS": "https://i.imgur.com/IxD8V5X.png",
 "明珠台": "https://live.fanmingming.cn/tv/%E6%98%8E%E7%8F%A0%E5%8F%B0.png",
 "時尚運動X": "https://res.sohu01.com/ui/20260617/1781670465100.png",
 "智林體育台": "https://vpic.sohu01.com/media_asset/20220422/16506169586940.jpg",
 "東方衛視國際頻道": "https://res.sohu01.com/ui/20260520/1779269891629.png",
 "東森新聞台": "https://res.sohu01.com/ui/20260518/1779099649232.png",
 "東森財經新聞台": "https://res.sohu01.com/ui/20260518/1779105662678.png",
 "東森購物一台": "https://i.imgur.com/a94QCNg.png",
 "東森購物三台": "https://i.imgur.com/a94QCNg.png",
 "東森購物二台": "https://i.imgur.com/a94QCNg.png",
 "東森購物四台": "https://i.imgur.com/a94QCNg.png",
 "民視": "https://i.imgur.com/q8ahtbT.png",
 "民視台灣台": "https://vpic.sohu01.com/channellogo/20211022/c20335.png",
 "民視影劇台": "https://vpic.sohu01.com/channellogo/202110121/c20315.png",
 "民視新聞台": "https://res.sohu01.com/ui/20260519/1779192888928.png",
 "民視旅遊台": "https://vpic.sohu01.com/media_asset/20211201/1638354672930428717.jpg",
 "民視第一台": "https://vpic.sohu01.com/channellogo/20211022/c20365.png",
 "民視綜藝台": "https://live.fanmingming.cn/tv/%E6%B0%91%E8%A7%86%E7%BB%BC%E8%89%BA%E5%8F%B0.png",
 "求索纪录": "https://live.fanmingming.cn/tv/%E6%B1%82%E7%B4%A2%E7%BA%AA%E5%BD%95.png",
 "江蘇電視台國際頻道": "https://res.sohu01.com/ui/20260615/1781524483164.png",
 "浙江電視台國際頻道": "https://res.sohu01.com/ui/20260520/1779272164600.png",
 "深圳卫视4K": "https://res.sohu01.com/ui/20260710/1783678138697.png",
 "湖南卫视4K": "https://vpic.sohu01.com/channellogo/202110121/c20031.png",
 "湖南国际": "https://live.fanmingming.cn/tv/%E6%B9%96%E5%8D%97%E5%9B%BD%E9%99%85.png",
 "湖南娱乐": "https://live.fanmingming.cn/tv/%E6%B9%96%E5%8D%97%E5%A8%B1%E4%B9%90.png",
 "湖南电影": "https://live.fanmingming.cn/tv/%E6%B9%96%E5%8D%97%E7%94%B5%E5%BD%B1.png",
 "湖南电视剧": "https://live.fanmingming.cn/tv/%E6%B9%96%E5%8D%97%E7%94%B5%E8%A7%86%E5%89%A7.png",
 "湖南经视": "https://www.tvchinese.net/uploads/tv/hnjs.jpg",
 "湖南都市": "https://live.fanmingming.cn/tv/%E6%B9%96%E5%8D%97%E9%83%BD%E5%B8%82.png",
 "湖南電視台國際頻道": "https://vpic.sohu01.com/channellogo/202110121/c20031.png",
 "無綫新聞台": "https://live.fanmingming.cn/tv/%E6%97%A0%E7%BA%BF%E6%96%B0%E9%97%BB%E5%8F%B0.png",
 "無線衛星亞洲台": "https://live.fanmingming.cn/tv/TVB%E6%98%9F%E6%B2%B3.png",
 "無線衛星新聞台": "https://live.fanmingming.cn/tv/%E6%97%A0%E7%BA%BF%E6%96%B0%E9%97%BB%E5%8F%B0.png",
 "爱奇艺 iQiyi": "https://i.imgur.com/LA3gBcn.png",
 "真情SUPER煲": "https://antenna123.ru/upload/resize_cache/iblock/3f1/550_500_1/m2tudatppruavdafzy4km71kmx3sw20m.png",
 "睛彩广场舞": "https://live.fanmingming.cn/tv/%E7%9D%9B%E5%BD%A9%E5%B9%BF%E5%9C%BA%E8%88%9E.png",
 "睛彩竞技": "https://live.fanmingming.cn/tv/%E7%9D%9B%E5%BD%A9%E7%AB%9E%E6%8A%80.png",
 "睛彩篮球": "https://live.fanmingming.cn/tv/%E7%9D%9B%E5%BD%A9%E7%AF%AE%E7%90%83.png",
 "睛彩青少": "https://live.fanmingming.cn/tv/%E7%9D%9B%E5%BD%A9%E9%9D%92%E5%B0%91.png",
 "福建海峽衛視國際頻道": "https://res.sohu01.com/ui/20260520/1779274278421.png",
 "精品剧场": "https://live.fanmingming.cn/tv/NEWTV%E7%B2%BE%E5%93%81%E5%A4%A7%E5%89%A7.png",
 "經典電影台": "https://live.fanmingming.cn/tv/IPTV%E7%BB%8F%E5%85%B8%E7%94%B5%E5%BD%B1.png",
 "緯來體育 HD訊號 (CH02)": "https://i.imgur.com/9FCjq5E.png",
 "緯來體育台 同步訊號 (CH06)": "https://i.imgur.com/9FCjq5E.png",
 "纬来体育台": "https://res.sohu01.com/ui/20260519/1779178795247.png",
 "纬来日本台": "https://res.sohu01.com/ui/20260519/1779178795247.png",
 "纬来电影台": "https://res.sohu01.com/ui/20260519/1779178795247.png",
 "纬来精彩": "https://i.imgur.com/YGOpkiy.png",
 "纬来综合台": "https://res.sohu01.com/ui/20260519/1779178795247.png",
 "纬来育乐": "https://i.imgur.com/P1w4LLr.png",
 "美亚电影": "https://res.sohu01.com/ui/20260519/1779191765844.png",
 "美亞電影台": "https://i.imgur.com/laGiFM1.png",
 "翡翠台": "https://res.sohu01.com/ui/20260713/1783910700831.png",
 "華視": "https://live.fanmingming.cn/tv/%E5%8D%8E%E8%A7%86.png",
 "華視新聞": "https://live.fanmingming.cn/tv/%E5%8D%8E%E8%A7%86%E6%96%B0%E9%97%BB.png",
 "豬哥亮歌廳秀": "https://vpic.sohu01.com/media_asset/20250422/17453069785560100.png",
 "賽事訊號 CH03": "https://vpic.sohu01.com/media_asset/20220422/16506169586940.jpg",
 "賽事訊號 CH04 (記者會)": "https://vpic.sohu01.com/media_asset/20220422/16506169586940.jpg",
 "賽事訊號 CH05": "https://vpic.sohu01.com/media_asset/20220422/16506169586940.jpg",
 "賽事訊號 CH07 (MotoGP)": "https://vpic.sohu01.com/media_asset/20220422/16506169586940.jpg",
 "賽事訊號 CH08 (NFL)": "https://vpic.sohu01.com/media_asset/20220422/16506169586940.jpg",
 "賽事訊號 CH09": "https://vpic.sohu01.com/media_asset/20220422/16506169586940.jpg",
 "賽事訊號 CH10 (TPBL台籃)": "https://vpic.sohu01.com/media_asset/20220422/16506169586940.jpg",
 "賽事訊號 CH11": "https://vpic.sohu01.com/media_asset/20220422/16506169586940.jpg",
 "賽事訊號 CH12 (中職)": "https://vpic.sohu01.com/media_asset/20220422/16506169586940.jpg",
 "賽事訊號 CH13 (中職)": "https://vpic.sohu01.com/media_asset/20220422/16506169586940.jpg",
 "賽事訊號 CH14": "https://vpic.sohu01.com/media_asset/20220422/16506169586940.jpg",
 "車迷TV": "https://live.fanmingming.cn/tv/%E8%BD%A6%E8%BF%B7.png",
 "金光布袋戲": "https://vpic.sohu01.com/channellogo/202110121/c20237.png",
 "金鹰纪实": "https://live.fanmingming.cn/tv/%E9%87%91%E9%B9%B0%E7%BA%AA%E5%AE%9E.png",
 "雲南瀾湄國際衛視": "https://vpic.sohu01.com/boss_manage/20221222/1671696359159.png",
 "靖天卡通台": "https://res.sohu01.com/ui/20260616/1781603797104.png",
 "靖天戲劇台": "https://res.sohu01.com/ui/20260616/1781604064800.png",
 "靖天日本台": "https://live.fanmingming.cn/tv/%E9%9D%96%E5%A4%A9%E6%97%A5%E6%9C%AC%E5%8F%B0.png",
 "靖天映畫": "https://res.sohu01.com/ui/20260519/1779194601625.png",
 "靖天綜合台": "https://res.sohu01.com/ui/20260617/1781665517046.png",
 "靖天育樂台": "https://res.sohu01.com/ui/20260617/1781665724799.png",
 "靖天資訊台": "https://vpic.sohu01.com/channellogo/202110121/c20229.png",
 "靖天電影台": "https://res.sohu01.com/ui/20260616/1781604237409.png",
 "靖洋卡通Nice Bingo": "https://res.sohu01.com/ui/20260616/1781603797104.png",
 "靖洋戲劇台": "https://res.sohu01.com/ui/20260703/1783071955919.jpg",
 "韓國娛樂台 KMTV": "https://i.imgur.com/eysZDoU.png",
 "风尚音乐": "https://live.fanmingming.cn/tv/%E9%A3%8E%E5%B0%9A%E7%94%9F%E6%B4%BB.png",
 "龍華偶像台": "https://vpic.sohu01.com/media_asset/20220422/16506169683190.jpg",
 "龍華卡通台": "https://res.sohu01.com/ui/20260521/1779336721322.png",
 "龍華戲劇台": "https://res.sohu01.com/ui/20260521/1779335726782.png",
 "龍華日韓台": "https://live.fanmingming.cn/tv/%E9%BE%99%E5%8D%8E%E6%97%A5%E9%9F%A9%E5%8F%B0.png",
 "龍華洋片台": "https://res.sohu01.com/ui/20260521/1779336089821.png",
 "龍華經典台": "https://res.sohu01.com/ui/20260521/1779336623569.png",
 "龍華電影台": "https://res.sohu01.com/ui/20260521/1779336840996.png",
 "緯來體育台": "https://res.sohu01.com/ui/20260519/1779178795247.png",
 "緯來電影台": "https://res.sohu01.com/ui/20260519/1779178795247.png",
 "緯來精彩": "https://i.imgur.com/YGOpkiy.png",
 "緯來日本台": "https://res.sohu01.com/ui/20260519/1779178795247.png",
 "緯來育樂": "https://i.imgur.com/P1w4LLr.png",
 "緯來綜合台": "https://res.sohu01.com/ui/20260519/1779178795247.png",
 "三立新聞iNEWS": "https://res.sohu01.com/ui/20260616/1781614548785.png",
 "鏡電視新聞台": "https://res.sohu01.com/ui/20260616/1781613776058.png"
}

class Spider(BaseSpider):
    def __init__(self):
        self._ready = False

    def getName(self):
        return "HDRip"

    def getDependence(self):
        return []

    def init(self, extend=""):
        self.host = _HOST
        if extend:
            try:
                cfg = json.loads(extend) if isinstance(extend, str) else (extend or {})
                if cfg.get("host"):
                    self.host = str(cfg["host"]).rstrip("/")
            except Exception:
                pass
        self._cj = CookieJar()
        self._opener = build_opener(HTTPCookieProcessor(self._cj))
        self._channels = None
        self._channels_at = 0
        self._play_cache = {}
        self._last_play_at = 0
        self._cool_until = 0
        self._ready = True

    def destroy(self):
        self._channels = None
        self._play_cache = {}
        try:
            self._cj.clear()
        except Exception:
            pass

    def homeContent(self, filter):
        classes = [{"type_id": "all", "type_name": "全部"}]
        for tid, name, _ in _REGIONS:
            classes.append({"type_id": tid, "type_name": name})
        classes.append({"type_id": "other", "type_name": "其他"})
        return {"class": classes, "filters": {}}

    def homeVideoContent(self):
        return self.categoryContent("all", 1, False, {})

    def categoryContent(self, tid, pg, filter, extend):
        try:
            pg = max(1, int(pg or 1))
        except Exception:
            pg = 1
        tid = str(tid or "all")
        groups = self._get_groups()
        if tid != "all":
            groups = [g for g in groups if self._region_of(g["name"]) == tid]
        limit = 50
        start = (pg - 1) * limit
        chunk = groups[start:start + limit]
        pagecount = max(1, (len(groups) + limit - 1) // limit)
        return {
            "list": [self._item(g) for g in chunk],
            "page": pg,
            "pagecount": pagecount,
            "limit": limit,
            "total": len(groups),
        }

    def searchContent(self, key, quick, pg="1"):
        key = str(key or "").strip().lower()
        groups = self._get_groups()
        if key:
            groups = [g for g in groups if key in g["name"].lower()]
        return {
            "list": [self._item(g) for g in groups[:100]],
            "page": 1,
            "pagecount": 1,
            "limit": 100,
            "total": len(groups),
        }

    def detailContent(self, ids):
        if not ids:
            return {"list": []}
        vid = str(ids[0]).strip()
        group = self._find(vid)
        if not group:
            return {"list": []}
        eps = []
        for i, cid in enumerate(group["ids"]):
            label = "直播" if len(group["ids"]) == 1 else "线路%d" % (i + 1)
            eps.append("%s$%s" % (label, cid))
        return {
            "list": [{
                "vod_id": str(group["ids"][0]),
                "vod_name": group["name"],
                "vod_pic": group.get("logo") or _LOGOS.get(group["name"], ""),
                "vod_content": group.get("intro") or group["name"],
                "vod_remarks": self._region_name(group["name"]),
                "vod_play_from": "HD.Rip",
                "vod_play_url": "#".join(eps),
            }]
        }

    def playerContent(self, flag, id, vipFlags):
        self._ensure()
        cid = str(id or "").strip()
        url = self._play_url(cid)
        headers = {
            "User-Agent": _UA,
            "Referer": self.host + "/",
            "Origin": self.host,
        }
        cookie = self._cookie_header()
        if cookie:
            headers["Cookie"] = cookie
        result = {
            "parse": 0,
            "jx": 0,
            "url": url or "",
            "header": headers,
        }
        if not url:
            result["error"] = "取播放地址失败，请稍后重试"
        return result

    def localProxy(self, param):
        return None

    def isVideoFormat(self, url):
        return bool(url) and bool(re.search(r"\.(m3u8|mp4)(\?|$)", str(url), re.I))

    def manualVideoCheck(self):
        return False

    def action(self, action):
        return {}

    # ------------------------------------------------------------------
    def _ensure(self):
        if not getattr(self, "_ready", False):
            self.init("")

    def _item(self, g):
        pic = g.get("logo") or _LOGOS.get(g["name"], "")
        if pic.startswith("/"):
            pic = self.host + pic
        remarks = self._region_name(g["name"])
        if len(g["ids"]) > 1:
            remarks = remarks + " " + str(len(g["ids"])) + "线路"
        return {
            "vod_id": str(g["ids"][0]),
            "vod_name": g["name"],
            "vod_pic": pic,
            "vod_remarks": remarks,
        }

    def _region_of(self, name):
        for tid, _n, pat in _REGIONS:
            if re.search(pat, name or "", re.I):
                return tid
        return "other"

    def _region_name(self, name):
        tid = self._region_of(name)
        for t, n, _ in _REGIONS:
            if t == tid:
                return n
        return "其他"

    def _find(self, vid):
        for g in self._get_groups():
            if vid in [str(x) for x in g["ids"]] or vid == g["name"]:
                return g
        return None

    def _cookie_header(self):
        try:
            pairs = ["%s=%s" % (c.name, c.value) for c in self._cj]
            return "; ".join(pairs)
        except Exception:
            return ""

    def _has_session(self):
        try:
            return any(c.name == "hdrip_s" for c in self._cj)
        except Exception:
            return False

    def _ensure_session(self, force=False):
        self._ensure()
        if self._has_session() and not force:
            return True
        if force:
            try:
                self._cj.clear()
            except Exception:
                pass
        try:
            self._get("/")
        except Exception:
            pass
        return self._has_session()

    def _get_groups(self):
        self._ensure()
        now = time.time()
        if self._channels is not None and now - self._channels_at < 600:
            return self._channels
        self._ensure_session()
        try:
            raw = self._get("/api/config.php")
            cfg = json.loads(raw)
            offline = set(str(x) for x in (cfg.get("offline_ids") or []))
            groups = []
            by_name = {}
            for c in (cfg.get("channels") or []):
                if not isinstance(c, dict) or c.get("id") is None:
                    continue
                if str(c.get("id")) in offline:
                    continue
                name = str(c.get("name") or c.get("id")).strip()
                if name in by_name:
                    if c.get("id") not in by_name[name]["ids"]:
                        by_name[name]["ids"].append(c.get("id"))
                    continue
                logo = c.get("logo") or ""
                if logo.startswith("/"):
                    logo = self.host + logo
                g = {"name": name, "ids": [c.get("id")], "logo": logo,
                     "intro": c.get("intro") or ""}
                by_name[name] = g
                groups.append(g)
            if groups:
                self._channels = groups
                self._channels_at = now
                return groups
        except Exception:
            pass
        return self._channels or []

    def _play_url(self, cid):
        if not cid:
            return ""
        now = time.time()
        cached = self._play_cache.get(cid)
        if cached and cached[1] > now + 60:
            return cached[0]
        if now < self._cool_until:
            return ""
        gap = now - self._last_play_at
        if 0 <= gap < 2.5:
            time.sleep(2.5 - gap)
        url = self._fetch_play(cid)
        if not url:
            # Session may have expired: renew once and retry.
            self._ensure_session(force=True)
            url = self._fetch_play(cid)
        if url:
            m = re.search(r"[?&]e=(\d{6,})", url)
            expiry = int(m.group(1)) if m else int(now) + 1800
            self._play_cache[cid] = (url, expiry)
        return url

    def _fetch_play(self, cid):
        self._ensure_session()
        self._last_play_at = time.time()
        for path in ("/api/play.php?id=", "/api/keepalive.php?id="):
            try:
                raw = self._get(path + quote(str(cid)))
                data = json.loads(raw)
                url = (data.get("url") or "").strip()
                if url:
                    return url
                if data.get("error") == "no_session":
                    return ""
            except HTTPError as e:
                if e.code == 429:
                    self._cool_until = time.time() + 120
                    return ""
                if e.code in (403, 404):
                    continue
            except Exception:
                continue
        return ""

    def _get(self, path):
        url = path if str(path).startswith("http") else (self.host + path)
        headers = {
            "User-Agent": _UA,
            "Accept": "application/json, text/html, */*",
            "Accept-Language": "zh-CN,zh;q=0.9",
            "Accept-Encoding": "gzip, deflate",
            "Referer": self.host + "/",
            "Origin": self.host,
        }
        last_err = None
        for _ in range(2):
            try:
                req = Request(url, headers=headers)
                with self._opener.open(req, timeout=15) as r:
                    raw = r.read()
                    if len(raw) >= 2 and raw[0] == 0x1F and raw[1] == 0x8B:
                        raw = gzip.decompress(raw)
                    return raw.decode("utf-8", "ignore")
            except HTTPError:
                raise
            except Exception as e:
                last_err = e
                time.sleep(1)
        raise last_err
