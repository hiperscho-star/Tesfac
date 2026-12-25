from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import re, math, json

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / 'dist'
OUT = D / 'images/composite'
FONT = Path(r'C:\Windows\Fonts')
DATA = {
'ko': {
'head':'Type III 복합재 용기 · 자긴압력별 반복수명 연구',
'sub':'실제 반복시험 18개 자료점과 구조해석 결과의 재보정 비교',
'section':'01 | 용기 축방향 단면 (개념도)',
'center':'내부 공간',
'residual':'라이너와 복합재의 하중분담 및 잔류응력',
'liner':'금속 라이너','composite':'복합재',
'chart':'02 | 실측 보정식의 오차 지표',
'metrics':['평균 절대 백분율 오차 (MAPE)','한 점 제외 교차검증 (LOO)','개별 최대 적합 오차'],
'result':'03 | 보정 결과와 적용 범위',
'lines':['18개 실측 자료점의 사후 보정 결과','평균 오차이며 개별 오차 범위가 아님','독립 검증 및 제품별 수명 보증 아님'],
'foot':'자료점별 편차가 있으며, 최종 제품 성능은 해당 제품 실물 시험 및 인증 절차로 확인합니다.',
'heading':'자긴압력별 용기 반복 압력 수명예측 : 실제 반복데이터 비교분석',
'caption':'실측 18개 자료점의 사후 재보정 결과: MAPE 10.98%, 한 점 제외 교차검증 평균 오차 12.95%, 개별 최대 적합 오차 45.4%. 평균 오차는 모든 시험점의 오차 범위를 뜻하지 않으며, 독립 검증 또는 제품별 수명 보증이 아닙니다.',
'alt':'Type III 용기 단면 개념도 및 18개 실측 자료점의 재보정 오차 비교'},
'en': {
'head':'Type III composite vessels · cyclic fatigue study',
'sub':'Retrospective recalibration of structural analysis against 18 cyclic-test data points',
'section':'01 | Axial vessel section (schematic)',
'center':'Internal volume',
'residual':'Load sharing and residual stress in liner and composite',
'liner':'Metal liner','composite':'Composite',
'chart':'02 | Recalibration error metrics',
'metrics':['Mean absolute percentage error (MAPE)','Leave-one-out cross-validation (LOO)','Largest individual fitting error'],
'result':'03 | Model scope and results',
'lines':['Retrospective fit to 18 actual test data points','Mean errors, not limits on individual errors','No independent validation or service-life guarantee'],
'foot':'Individual deviations remain; final vessel performance must be confirmed by product-specific physical tests and certification.',
'heading':'Cyclic-pressure life prediction by autofrettage pressure: comparison with actual test data',
'caption':'Retrospective recalibration against 18 measured test points: MAPE 10.98%, mean leave-one-out cross-validation error 12.95%, largest individual fitting error 45.4%. Mean errors do not bound individual errors. This is not independent validation or a service-life guarantee for any product.',
'alt':'Type III vessel schematic and error metrics for retrospective calibration against 18 actual cyclic-test points'},
'pl': {
'head':'Zbiorniki kompozytowe typu III · badanie trwałości',
'sub':'Ponowna kalibracja analizy konstrukcji na podstawie 18 rzeczywistych punktów pomiarowych',
'section':'01 | Przekrój osiowy zbiornika (schemat)',
'center':'Przestrzeń wewnętrzna',
'residual':'Podział obciążeń i naprężenia własne linera oraz kompozytu',
'liner':'Liner metalowy','composite':'Kompozyt',
'chart':'02 | Wskaźniki błędu kalibracji',
'metrics':['Średni bezwzględny błąd procentowy (MAPE)','Walidacja z pominięciem jednej próby (LOO)','Największy błąd pojedynczego dopasowania'],
'result':'03 | Wyniki i zakres modelu',
'lines':['Kalibracja retrospektywna na 18 punktach','Średnia nie wyznacza granic błędów jednostkowych','Brak niezależnej walidacji i gwarancji trwałości'],
'foot':'Występują odchylenia poszczególnych wyników; ostateczne właściwości wymagają badań i certyfikacji konkretnego wyrobu.',
'heading':'Prognoza trwałości zmęczeniowej zależnie od ciśnienia autofretażu: porównanie z rzeczywistymi próbami',
'caption':'Ponowna kalibracja retrospektywna na podstawie 18 punktów pomiarowych: MAPE 10,98%, średni błąd walidacji z pominięciem jednej próby 12,95%, największy błąd pojedynczego dopasowania 45,4%. Średnia nie wyznacza granic błędów jednostkowych. Nie jest to niezależna walidacja ani gwarancja trwałości produktu.',
'alt':'Schemat przekroju zbiornika typu III i wskaźniki błędów ponownej kalibracji na 18 punktach rzeczywistych prób'},
'ja': {
'head':'Type III 複合材容器・自緊圧力別の繰返し寿命研究',
'sub':'実際の繰返し試験18データ点と構造解析結果による再校正の比較',
'section':'01 | 容器の軸方向断面（概念図）',
'center':'内部空間',
'residual':'ライナーと複合材の荷重分担および残留応力',
'liner':'金属ライナー','composite':'複合材',
'chart':'02 | 再校正モデルの誤差指標',
'metrics':['平均絶対パーセント誤差（MAPE）','1点除外交差検証（LOO）','個別の最大適合誤差'],
'result':'03 | 校正結果と適用範囲',
'lines':['実測18データ点を用いた事後校正','平均誤差であり個別誤差の上限ではない','独立検証や製品寿命の保証ではない'],
'foot':'個々の誤差は残るため、最終性能は対象製品の実物試験と認証手順によって確認する必要があります。',
'heading':'自緊圧力別の容器繰返し圧力寿命予測：実際の繰返し試験データとの比較分析',
'caption':'実測18データ点による事後再校正の結果：MAPE 10.98%、1点除外交差検証の平均誤差12.95%、個別の最大適合誤差45.4%。平均誤差は個別誤差の上限を意味せず、独立検証や製品寿命の保証ではありません。',
'alt':'Type III容器断面の概念図と実測18データ点に基づく再校正の誤差指標'}
}
W,H=1600,940
ink='#1d3931'; orange='#e17b49'; pale='#f3f3ee'; steel='#9eb3bd'; teal='#2c7881'
def image(locale, a):
    fpaths={'ko':('malgun.ttf','malgunbd.ttf'),'ja':('YuGothM.ttc','YuGothB.ttc'),'en':('arial.ttf','arialbd.ttf'),'pl':('arial.ttf','arialbd.ttf')}
    regular,bold=fpaths[locale]
    def font(size,strong=False): return ImageFont.truetype(str(FONT/(bold if strong else regular)),size)
    im=Image.new('RGB',(W,H),pale); d=ImageDraw.Draw(im)
    def txt(x,y,s,size=24,c=ink,strong=False,anchor='la',maxw=None):
        while maxw and d.textlength(s,font=font(size,strong))>maxw and size>15:size-=1
        d.text((x,y),s,font=font(size,strong),fill=c,anchor=anchor)
    d.rectangle((0,0,W,10),fill=orange)
    txt(60,40,'TESFAC | COMPOSITE VESSEL ENGINEERING',26,'#ac592e',True)
    txt(60,78,a['head'],46,maxw=1480,strong=True)
    txt(60,140,a['sub'],25,c='#51675e',maxw=1480)
    d.rounded_rectangle((60,187,1540,500),16,fill='#ffffff',outline='#d2dfd8',width=2)
    txt(94,207,a['section'],27,strong=True)
    # Original, deliberately non-dimensional schematic: smooth conceptual liner and composite shell.
    # The detailed model and manufacturing geometry are not represented by this public illustration.
    # Bezier-based outline with one central cavity, one neck on each side, and nested material layers.
    def bez(a,b,c,e,n=24):
        return [((1-t)**3*a[0]+3*(1-t)**2*t*b[0]+3*(1-t)*t*t*c[0]+t**3*e[0],(1-t)**3*a[1]+3*(1-t)**2*t*b[1]+3*(1-t)*t*t*c[1]+t**3*e[1]) for t in [j/n for j in range(n+1)]]
    def shape(delta):
        x0=450+delta;x1=1150-delta; ytop=256+delta; ybot=458-delta;ycent=357;n=23-delta*.12
        upper=[(x0,ycent-n)] + bez((x0,ycent-n),(x0+45,ycent-n),(x0+36,ytop),(x0+112,ytop)) + [(x1-112,ytop)] + bez((x1-112,ytop),(x1-36,ytop),(x1-45,ycent-n),(x1,ycent-n))
        return upper+[(x1,ycent+n)]+[(xx,2*ycent-yy) for xx,yy in reversed(upper)]
    for delta,col in [(0,orange),(3,teal),(7,'#3c8e6d'),(11,steel),(20,'#eaf1f3')]: d.polygon(shape(delta),fill=col)
    for x in range(430,1170,26): d.line((x,357,x+13,357),fill='#91a9b5',width=2)
    txt(800,335,a['center'],25,c='#425b68',strong=True,anchor='mm')
    txt(800,385,a['residual'],22,c='#425b68',anchor='mm',maxw=610)
    d.rectangle((94,468,110,484),fill=steel);txt(120,464,a['liner'],20)
    d.rectangle((280,468,296,484),fill=teal);txt(306,464,a['composite'],20)
    d.rounded_rectangle((60,520,995,870),16,fill='white',outline='#d2dfd8',width=2)
    txt(94,542,a['chart'],27,strong=True)
    for idx,(metric,value,color) in enumerate(zip(a['metrics'],[10.98,12.95,45.4],[teal,'#4a897d',orange])):
        y=596+82*idx
        txt(95,y,metric,23,maxw=650)
        d.rounded_rectangle((95,y+30,880,y+53),11,fill='#ecefea')
        d.rounded_rectangle((95,y+30,95+785*value/50,y+53),11,fill=color)
        v=(f'{value:.1f}%' if idx==2 else f'{value:.2f}%')
        if locale=='pl': v=v.replace('.',',')
        txt(963,y+30,v,29,c=color,strong=True,anchor='ra')
    d.rounded_rectangle((1015,520,1540,870),16,fill=ink)
    txt(1048,542,a['result'],27,c='#d5e4db',strong=True,maxw=459)
    m='10,98%' if locale=='pl' else '10.98%'
    txt(1048,597,m,67,c='#ffb681',strong=True,maxw=457)
    txt(1048,681,'MAPE · LOO '+('12,95%' if locale=='pl' else '12.95%'),25,c='white',strong=True,maxw=455)
    d.line((1049,725,1505,725),fill='#48695b',width=2)
    for i,line in enumerate(a['lines']):
        txt(1048,743+i*37,line,20,c='white',maxw=458)
    txt(60,903,a['foot'],21,c='#51675e',maxw=1480)
    im.save(OUT/f'fatigue_life_{locale}.png',optimize=True)
for loc,a in DATA.items():
    image(loc,a)
    suffix='' if loc=='ko' else '-'+loc
    for stem in ('composite','composite-analysis'):
        fp=D/f'{stem}{suffix}.html'
        s=fp.read_text(encoding='utf-8')
        token=f'images/composite/fatigue_life_{loc}.png'
        # Only the targeted figure is revised; all other visuals and text stay intact.
        pattern=r'(<figure class="cv-photo-frame"><h3>)[^<]*(</h3><div class="cv-analysis-media"><a href=")'+re.escape(token)+r'(?:\?[^"]*)?(" target="_blank" rel="noopener"><img src=")'+re.escape(token)+r'(?:\?[^"]*)?(" alt=")[^"]*("></a></div><figcaption>)[^<]*(</figcaption></figure>)'
        def sub(m):return m[1]+a['heading']+m[2]+token+'?v=20261226-calibration'+m[3]+token+'?v=20261226-calibration'+m[4]+a['alt']+m[5]+a['caption']+m[6]
        new,n=re.subn(pattern,sub,s)
        assert n==1, str(fp)+': '+str(n)
        fp.write_text(new,encoding='utf-8',newline='')
print('Updated four translated data graphics and eight localized HTML pages.')
