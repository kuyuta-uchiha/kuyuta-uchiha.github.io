# -*- coding: utf-8 -*-
"""「この町の味」にそえる、丸い絵（img/kei/a-種類.svg）。品名と説明から形が分かるものだけ。分からない町には付けない。
AJI に「町: 種類」を書く。絵は shirushi_aji.py の A に描く。yz.py の build から kaku() を呼ぶ。"""
import os

import shirushi_aji

# 町: 絵の種類。形が分からない品（修善寺の十三夜焼き、宇奈月の越路の旅まくら など）は書かない
AJI = dict(x.split(":") for x in """kusatsu:chamanju noboribetsu:yakisoba yufuin:dorayaki hakone:amazake arima:senbei beppu:mushi nyuto:imonabe zao:touka nagayu:sakana ikaho:manju_yu atami:manju_kami gero:soft manza:niku shirahone:kayu
nozawa:tsukemono totsukawa:yubeshi toyako:imo jozankei:manju_wari sounkyo:ramen hanamaki:usagimanju iizaka:gyoza nasu:midorisoba kinugawa:manju_kuro yugawara:kibimochi okuhida:hobapan matsunoyama:tamago_cha misasa:tochimochi kinosaki:nodoguro
shirahama:sakananabe dogo:dango kurokawa:shiratama ibusuki:tamagodon kirishima:tamago ureshino:yudofu unzen:senbei jigoku:onigiri masutomi:hoto asahidake:korokke tokachidake:niku niseko:choux shikotsu:yakizakana sukayu:soba yachi:sakana
furofushi:magurodon amihara:yakko namari:nikunabe natsuse:kuri tamagawa:kiritanpo hijiori:sasamaki ginzan:ageoroshi namerikawa:daifuku semi:tamago naruko:kuridango aone:zaru nakanosawa:sasamaki hinoemata:zaru takayu:zaru shima:yakimanju hoshi:iwanazake
oigami:tsukemono shiriaki:soft okukinu:tempura nakabusa:medama shibu:uzumaki bessho:shiromanju seki:sasazushi sakihana:bento yamashiro:softtama yamanaka:mankoban wakura:tamago awara:kinoko yunomi:tamago kawayu:mehari ryujin:burger
yunotsu:mushi nagato-yumoto:kawara yuda:pafe iya:dengaku okudogo:taimeshi hirayama:kuri yamaga:monaka yuhira:ice sujiyu:tamago hitoyoshi:kurimeshi myoken:bento obama:mushi takeo:nikunabe akiu:ohagi asamushi:kurumimochi kakeyu:manju_wari2
sakunami:agemanju shimobe:hoto tsukioka:usagiyaki yudanaka:ringojiru dokusawa:yokan""".split())


def img(slug):
    """町のページの「この町の味」に入れる絵。無い町は空"""
    k = AJI.get(slug)
    return f'<img src="img/kei/a-{k}.svg" alt="" width="208" height="208" loading="lazy" decoding="async">' if k else ""


def kaku(yz):
    for k in sorted(set(AJI.values())):
        p, t = os.path.join(yz.ROOT, f"img/kei/a-{k}.svg"), shirushi_aji.svg(k)
        if not os.path.exists(p) or open(p, encoding="utf-8").read() != t:
            open(p, "w", encoding="utf-8").write(t)
